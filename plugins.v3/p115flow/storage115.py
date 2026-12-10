"""115 存储驱动（精简实现）。

把 115 网盘接入 MoviePilot 的存储体系：目录列举、存在性判断、改名/移动/复制/删除。
上传暂未实现（返回 False 并记日志），避免半成品写入影响整理流程。

所有方法失败都返回 None/False，不向宿主抛异常。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, List, Optional

from .client115 import P115, P115Error

_MISSING = ("missing",)


def _ext(name: str) -> Optional[str]:
    suffix = Path(str(name or "")).suffix
    return suffix.lstrip(".").lower() if suffix else None


class Storage115:
    """面向 MoviePilot 的 115 存储操作对象。"""

    def __init__(self, api: P115, disk_name: str, logger: Any, readonly: bool = False) -> None:
        self._api = api
        self._disk_name = disk_name
        self._logger = logger
        self._readonly = readonly

    @property
    def storage(self) -> str:
        return self._disk_name

    # ---------- 能力 ----------

    def support_transtype(self) -> dict:
        return {"move": "移动", "copy": "复制"}

    def is_support_transtype(self, transtype: str) -> bool:
        base = str(transtype or "").lower().split(":")[0]
        return base in self.support_transtype()

    # ---------- 工具 ----------

    def _to_items(self, parent_path: str, raw: Iterable[dict]) -> List[Any]:
        from app.schemas import FileItem  # 延迟导入，便于独立测试

        items: List[Any] = []
        base = parent_path.rstrip("/")
        for entry in raw:
            name = entry.get("name") or ""
            path = f"{base}/{name}"
            items.append(
                FileItem(
                    storage=self._disk_name,
                    path=Path(path),
                    type="dir" if entry.get("is_dir") else "file",
                    name=name,
                    basename=Path(name).stem,
                    extension=_ext(name),
                    size=int(entry.get("size") or 0),
                    fileid=str(entry.get("id") or ""),
                    pickcode=entry.get("pickcode") or None,
                    children=[],
                )
            )
        return items

    def _path_of(self, fileitem: Any) -> str:
        path = getattr(fileitem, "path", None)
        return str(path) if path is not None else "/"

    # ---------- 读 ----------

    def list(self, fileitem: Any) -> Optional[List[Any]]:
        path = self._path_of(fileitem)
        try:
            return self._to_items(path, self._api.list_dir(path))
        except P115Error as exc:
            self._logger.warning(f"p115flow 存储列举失败 {path}: {exc}")
            return None

    list_files = list

    def iter_files(self, fileitem: Any) -> Optional[List[Any]]:
        """递归列出全部后代（深度上限 6，避免异常目录结构）。"""
        result: List[Any] = []
        queue: List[tuple] = [(self._path_of(fileitem), 0)]
        while queue:
            path, depth = queue.pop(0)
            try:
                items = self._to_items(path, self._api.list_dir(path))
            except P115Error:
                continue
            for item in items:
                result.append(item)
                if item.type == "dir" and depth < 6:
                    queue.append((str(item.path), depth + 1))
        return result

    def any_files(self, fileitem: Any, extensions: Optional[Iterable[str]] = None) -> Optional[bool]:
        names = {str(e).lower().lstrip(".") for e in (extensions or [])}
        for item in self.iter_files(fileitem) or []:
            if item.type != "file":
                continue
            if not names:
                return True
            if (item.extension or "").lower() in names:
                return True
        return False

    def exists(self, fileitem: Any) -> bool:
        path = self._path_of(fileitem)
        try:
            parent = str(Path(path).parent)
            name = Path(path).name
            return any(i["name"] == name for i in self._api.list_dir(parent))
        except P115Error:
            return False

    def get_item(self, path: Path) -> Optional[Any]:
        path_str = str(path)
        try:
            parent = str(Path(path_str).parent)
            name = Path(path_str).name
            for item in self._to_items(parent, self._api.list_dir(parent)):
                if item.name == name:
                    return item
        except P115Error:
            return None
        return None

    # ---------- 写 ----------

    def _fileid(self, fileitem: Any) -> Optional[str]:
        fid = str(getattr(fileitem, "fileid", "") or "")
        if fid:
            return fid
        item = self.get_item(Path(self._path_of(fileitem)))
        return str(getattr(item, "fileid", "") or "") if item else None

    def delete(self, fileitem: Any) -> bool:
        if self._readonly:
            return False
        fid = self._fileid(fileitem)
        if not fid:
            return False
        try:
            resp = self._api._call(self._api.client.fs_delete, fid)  # noqa: SLF001
            return bool((resp or {}).get("state", False))
        except P115Error as exc:
            self._logger.warning(f"p115flow 存储删除失败: {exc}")
            return False

    def rename(self, fileitem: Any, name: str) -> bool:
        if self._readonly:
            return False
        fid = self._fileid(fileitem)
        if not fid or not name:
            return False
        try:
            resp = self._api._call(
                self._api.client.fs_rename, {f"files_new_name[{fid}]": name}  # noqa: SLF001
            )
            return bool((resp or {}).get("state", False))
        except P115Error as exc:
            self._logger.warning(f"p115flow 存储改名失败: {exc}")
            return False

    def _move_or_copy(self, fileitem: Any, path: Path, new_name: Optional[str], copy: bool) -> bool:
        if self._readonly:
            return False
        fid = self._fileid(fileitem)
        if not fid:
            return False
        try:
            target_cid = self._api.resolve_cid(str(path), create=True)
        except P115Error:
            return False
        method = self._api.client.fs_copy if copy else self._api.client.fs_move
        try:
            resp = self._api._call(method, {"fid": fid, "pid": target_cid})  # noqa: SLF001
            ok = bool((resp or {}).get("state", False))
        except P115Error as exc:
            self._logger.warning(f"p115flow 存储{'复制' if copy else '移动'}失败: {exc}")
            return False
        if ok and new_name:
            item = fileitem
            return self.rename(item, new_name)
        return ok

    def move(self, fileitem: Any, path: Path, new_name: Optional[str] = None) -> bool:
        return self._move_or_copy(fileitem, path, new_name, copy=False)

    def copy(self, fileitem: Any, path: Path, new_name: Optional[str] = None) -> bool:
        return self._move_or_copy(fileitem, path, new_name, copy=True)

    def upload(self, fileitem: Any, path: Optional[Path] = None) -> bool:
        """上传未实现：明确返回 False，避免宿主误以为写入成功。"""
        self._logger.warning("p115flow 存储上传尚未实现，已跳过")
        return False

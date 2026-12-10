"""缺集计算：TMDB 已播集 × 网盘已有集。

本模块只做纯计算，宿主相关能力（TMDB）在函数内延迟导入，便于独立测试。
"""

from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Set

#: 集号解析：SxxExx / Exx / 第x集 / 第x-y集
_EPISODE_PATTERNS = (
    re.compile(r"[Ss](\d{1,2})[\s._-]*[Ee](\d{1,4})"),
    re.compile(r"(?:^|[^A-Za-z0-9])[Ee][Pp]?(\d{1,4})(?:[^0-9]|$)"),
    re.compile(r"第\s*(\d{1,4})\s*[集话話]"),
)

_CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


@dataclass
class AiredEpisode:
    """一集的播出信息。"""

    number: int
    air_date: Optional[str] = None
    title: str = ""

    @property
    def aired(self) -> bool:
        """是否已播出（无播出日期视为未知，按未播处理）。"""
        if not self.air_date:
            return False
        try:
            day = _dt.date.fromisoformat(self.air_date)
        except ValueError:
            return False
        return day <= _dt.date.today()

    def as_dict(self) -> Dict[str, object]:
        return {"number": self.number, "air_date": self.air_date, "title": self.title, "aired": self.aired}


@dataclass
class PlanResult:
    """一次缺集计算的结果。"""

    season: int
    aired: List[AiredEpisode] = field(default_factory=list)
    have: Set[int] = field(default_factory=set)
    missing: List[int] = field(default_factory=list)

    def as_dict(self) -> Dict[str, object]:
        return {
            "season": self.season,
            "aired_total": len(self.aired),
            "aired_episodes": [e.number for e in self.aired],
            "have_episodes": sorted(self.have),
            "missing_episodes": list(self.missing),
        }


_RANGE_RE = re.compile(r"[Ee]?(\d{1,4})\s*[-~至]\s*[Ee]?(\d{1,4})")


def parse_episode_numbers(names: Iterable[str]) -> Set[int]:
    """从文件名列表里解析集号（忽略季号，展开 ``E01-E06`` 这类区间）。"""
    found: Set[int] = set()
    for name in names:
        text = str(name or "")
        for pattern in _EPISODE_PATTERNS:
            for match in pattern.finditer(text):
                groups = match.groups()
                raw = groups[-1] if groups else None
                if raw is None:
                    continue
                try:
                    found.add(int(raw))
                except ValueError:
                    continue
        for match in _RANGE_RE.finditer(text):
            try:
                start, end = int(match.group(1)), int(match.group(2))
            except ValueError:
                continue
            if 0 < start <= end <= 2000:
                found.update(range(start, end + 1))
    return found


def parse_season_number(text: str) -> Optional[int]:
    """从标题里解析季号：S04 / 第4季 / 第四季。"""
    text = str(text or "")
    match = re.search(r"[Ss](\d{1,2})(?![0-9])", text)
    if match:
        return int(match.group(1))
    match = re.search(r"第\s*([0-9]{1,2}|[一二三四五六七八九十]{1,3})\s*季", text)
    if match:
        raw = match.group(1)
        if raw.isdigit():
            return int(raw)
        if raw == "十":
            return 10
        if raw.startswith("十"):
            return 10 + _CN_NUM.get(raw[1:], 0)
        if "十" in raw:
            head, _, tail = raw.partition("十")
            return _CN_NUM.get(head, 0) * 10 + (_CN_NUM.get(tail, 0) if tail else 0)
        return _CN_NUM.get(raw)
    return None


def season_episodes(tmdb_id: int, season: int) -> List[AiredEpisode]:
    """从 TMDB 拉取某季的集列表。"""
    from app.modules.themoviedb.tmdbapi import TmdbApi  # 延迟导入，避免测试环境依赖

    api = TmdbApi()
    detail = api.season_obj.details(int(tmdb_id), int(season))
    raw_episodes = getattr(detail, "episodes", None)
    if raw_episodes is None and isinstance(detail, dict):
        raw_episodes = detail.get("episodes")
    episodes: List[AiredEpisode] = []
    for item in raw_episodes or []:
        try:
            number = int(item.get("episode_number") or 0)
        except (TypeError, ValueError):
            continue
        if number <= 0:
            continue
        episodes.append(
            AiredEpisode(
                number=number,
                air_date=item.get("air_date") or None,
                title=str(item.get("name") or ""),
            )
        )
    episodes.sort(key=lambda e: e.number)
    return episodes


def build_plan(
    tmdb_id: int,
    season: int,
    local_names: Iterable[str] = (),
    start_episode: Optional[int] = None,
    total_episode: Optional[int] = None,
) -> PlanResult:
    """计算某季的缺集。

    :param tmdb_id: TMDB 剧集 ID
    :param season: 季号
    :param local_names: 网盘目录内已有文件名
    :param start_episode: 订阅起始集（含）
    :param total_episode: 订阅总集数（含）
    """
    aired_all = season_episodes(tmdb_id, season)
    aired = [e for e in aired_all if e.aired]

    lower = int(start_episode) if start_episode else 1
    upper = int(total_episode) if total_episode else None
    wanted = [
        e for e in aired
        if e.number >= lower and (upper is None or e.number <= upper)
    ]

    have = parse_episode_numbers(local_names)
    missing = [e.number for e in wanted if e.number not in have]
    return PlanResult(season=season, aired=wanted, have=have, missing=missing)

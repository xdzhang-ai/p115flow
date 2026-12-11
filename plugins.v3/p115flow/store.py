"""插件本地存储：同步历史与转存幂等。

使用独立 SQLite 文件（位于插件数据目录），不触碰宿主数据库。
"""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCHEMA = """
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts INTEGER NOT NULL,
    subscribe_id INTEGER,
    title TEXT,
    season INTEGER,
    episodes TEXT,
    action TEXT,
    status TEXT,
    message TEXT
);
CREATE TABLE IF NOT EXISTS seen_share (
    share_code TEXT PRIMARY KEY,
    ts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_history_ts ON history(ts DESC);
"""


class Store:
    """轻量 SQLite 封装。"""

    def __init__(self, db_path: Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.executescript(_SCHEMA)

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    # ---------- 幂等 ----------

    def seen(self, share_code: str) -> bool:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT 1 FROM seen_share WHERE share_code = ?", (share_code,)
            ).fetchone()
        return row is not None

    def mark_seen(self, share_code: str) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO seen_share(share_code, ts) VALUES (?, ?)",
                (share_code, int(time.time())),
            )

    # ---------- 历史 ----------

    def add_history(
        self,
        title: str,
        action: str,
        status: str,
        message: str = "",
        subscribe_id: Optional[int] = None,
        season: Optional[int] = None,
        episodes: str = "",
    ) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO history(ts, subscribe_id, title, season, episodes, action, status, message)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (int(time.time()), subscribe_id, title, season, episodes, action, status, message[:500]),
            )

    def history(self, limit: int = 50, subscribe_id: Optional[int] = None) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            if subscribe_id is not None:
                rows = conn.execute(
                    "SELECT * FROM history WHERE subscribe_id = ? ORDER BY ts DESC, id DESC LIMIT ?",
                    (int(subscribe_id), int(limit)),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM history ORDER BY ts DESC, id DESC LIMIT ?", (int(limit),)
                ).fetchall()
        return [dict(row) for row in rows]

    def summary(self) -> Dict[str, int]:
        with self._conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]
            today_start = int(time.time()) // 86400 * 86400
            today = conn.execute(
                "SELECT COUNT(*) FROM history WHERE ts >= ?", (today_start,)
            ).fetchone()[0]
            ok = conn.execute(
                "SELECT COUNT(*) FROM history WHERE status = 'success'"
            ).fetchone()[0]
            failed = conn.execute(
                "SELECT COUNT(*) FROM history WHERE status = 'failed'"
            ).fetchone()[0]
        return {"total": int(total), "today": int(today), "success": int(ok), "failed": int(failed)}

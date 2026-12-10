"""候选匹配与择优。

输入是搜索到的分享链接，输出是按可信度排序的候选；**纯函数，不做任何 IO**。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Sequence, Set, Tuple

from .planner import parse_episode_numbers, parse_season_number

#: 明显不是正片的条目
EXCLUDE_KEYWORDS = (
    "预告", "花絮", "样片", "拍摄花絮", "专访", "发布会",
    "ost", "原声带", "片头", "片尾", "混剪",
)

#: 画质关键词 → 档位（数字越小越优先）
QUALITY_TIERS: Sequence[Tuple[str, Tuple[str, ...]]] = (
    ("2160p", ("2160p", "4k", "uhd")),
    ("1080p", ("1080p", "1080i")),
    ("720p", ("720p",)),
)

SOURCE_BONUS = {
    "remux": 6,
    "bluray": 5,
    "webdl": 3,
    "webrip": 2,
    "hdtv": 1,
}

#: 标题里出现这些词说明是「整季/合集」
SEASON_PACK_HINTS = ("complete", "全集", "全季", "合集", "pack")

_YEAR_RE = re.compile(r"(19|20)\d{2}")
_RANGE_RE = re.compile(r"[Ee](\d{1,4})\s*[-~至]\s*[Ee]?(\d{1,4})")
_UP_TO_RE = re.compile(r"更新(?:至|到)\s*(\d{1,4})\s*[集话話]")


@dataclass
class Candidate:
    """一条待评估的分享。"""

    title: str
    url: str
    password: str = ""
    channel: str = ""
    published_at: str = ""
    kind: str = "115"

    def as_dict(self) -> dict:
        return {
            "title": self.title,
            "url": self.url,
            "password": self.password,
            "channel": self.channel,
            "published_at": self.published_at,
            "kind": self.kind,
        }


@dataclass
class Scored:
    """评估结果。"""

    candidate: Candidate
    score: int
    reasons: List[str] = field(default_factory=list)
    episodes: Set[int] = field(default_factory=set)

    def as_dict(self) -> dict:
        data = self.candidate.as_dict()
        data.update({"score": self.score, "reasons": list(self.reasons), "episodes": sorted(self.episodes)})
        return data


_SEP_RE = re.compile(r"[._\-\[\](){}]+")


def normalize_title(text: str) -> str:
    """把点分/下划线等命名分隔符归一化为空格，便于标题匹配。"""
    cleaned = _SEP_RE.sub(" ", str(text or ""))
    return " ".join(cleaned.split()).lower()


def _quality_rank(title: str, prefer: Sequence[str]) -> Tuple[int, str]:
    """返回 (档位, 命中词)；档位越小越优先，未命中返回 (99, "")。"""
    lower = normalize_title(title)
    preferred = [normalize_title(p) for p in prefer]
    for index, (label, words) in enumerate(QUALITY_TIERS):
        if not any(word in lower for word in words):
            continue
        # 偏好词既可能写成档位名（2160p），也可能写成别名（4k），两者都认
        if preferred and not any(
            item in lower or item in label.lower() or item in {w.lower() for w in words}
            for item in preferred
        ):
            return index + 10, label  # 不在偏好列表里，降权但不丢弃
        return index, label
    return 99, ""


def _source_bonus(title: str) -> int:
    compact = normalize_title(title).replace(" ", "")
    return max((bonus for word, bonus in SOURCE_BONUS.items() if word in compact), default=0)


def _covered_episodes(title: str) -> Set[int]:
    """解析标题里声明的集号（含区间与「更新至」）。"""
    covered = parse_episode_numbers([title])
    match = _RANGE_RE.search(title)
    if match:
        try:
            start, end = int(match.group(1)), int(match.group(2))
        except ValueError:
            start = end = 0
        if 0 < start <= end <= 2000:
            covered.update(range(start, end + 1))
    match = _UP_TO_RE.search(title)
    if match:
        try:
            upto = int(match.group(1))
        except ValueError:
            upto = 0
        if 0 < upto <= 2000:
            covered.update(range(1, upto + 1))
    return covered


def evaluate(
    candidate: Candidate,
    names: Iterable[str],
    season: Optional[int],
    missing: Iterable[int],
    prefer: Sequence[str] = ("4K", "1080P"),
    year: Optional[str] = None,
    max_tier: Optional[int] = None,
) -> Optional[Scored]:
    """给单个候选打分；不匹配返回 None。"""
    title = candidate.title or ""
    lower = normalize_title(title)
    missing_set = {int(e) for e in missing}

    for word in EXCLUDE_KEYWORDS:
        if normalize_title(word) in lower:
            return None

    matched_name = next(
        (n for n in names if n and normalize_title(n) in lower),
        None,
    )
    if not matched_name:
        return None

    if year:
        years = {int(m.group(0)) for m in _YEAR_RE.finditer(title)}
        if years and not any(abs(y - int(year)) <= 1 for y in years):
            return None

    reasons: List[str] = [f"标题命中:{matched_name}"]

    parsed_season = parse_season_number(title)
    if season is not None and parsed_season is not None and parsed_season != int(season):
        return None
    if season is not None and parsed_season == int(season):
        reasons.append(f"季号匹配:S{season}")
    elif season is not None and parsed_season is None:
        reasons.append("季号未知")

    covered = _covered_episodes(title)
    is_pack = any(normalize_title(h) in lower for h in SEASON_PACK_HINTS)
    if not covered and is_pack and missing_set:
        # 整季包未标注集号时，视为覆盖本季全部缺集
        covered = set(missing_set)
    score = 100

    if missing_set and covered:
        hit = len(missing_set & covered)
        if hit == 0:
            return None
        score += int(30 * hit / len(missing_set))
        reasons.append(f"覆盖缺失集:{hit}/{len(missing_set)}")
    elif missing_set and not covered and not any(normalize_title(h) in lower for h in SEASON_PACK_HINTS):
        reasons.append("未标注集号")
        score -= 5

    tier, quality = _quality_rank(title, prefer)
    # 已有集是 4K 时，1080p 源不再用来补集，避免同一部剧画质混杂
    if max_tier is not None and tier < 50 and tier > max_tier:
        return None
    if tier < 50:
        score += max(0, 30 - 10 * tier)
        reasons.append(f"画质:{quality}")

    bonus = _source_bonus(title)
    if bonus:
        score += bonus
        reasons.append("源质量加分")

    if is_pack:
        score += 5
        reasons.append("整季/合集")

    if candidate.published_at:
        score += 1

    return Scored(candidate=candidate, score=score, reasons=reasons, episodes=covered)


def pick(
    candidates: Iterable[Candidate],
    names: Iterable[str],
    season: Optional[int],
    missing: Iterable[int],
    prefer: Sequence[str] = ("4K", "1080P"),
    year: Optional[str] = None,
    limit: int = 5,
    max_tier: Optional[int] = None,
) -> List[Scored]:
    """评估并按分数排序，按 URL 去重，返回前 ``limit`` 个。"""
    scored: List[Scored] = []
    seen: Set[str] = set()
    for candidate in candidates:
        if not candidate.url or candidate.url in seen:
            continue
        result = evaluate(candidate, names, season, missing, prefer, year, max_tier=max_tier)
        if result is None:
            continue
        seen.add(candidate.url)
        scored.append(result)
    scored.sort(key=lambda item: (-item.score, _neg_date(item.candidate.published_at)))
    return scored[: max(1, int(limit))]


def _neg_date(value: str) -> str:
    """把日期字符串转成「越大越靠前」的排序键。"""
    return "".join(chr(0x10FFFF - ord(ch)) if ord(ch) < 0x10FFFF else ch for ch in (value or ""))

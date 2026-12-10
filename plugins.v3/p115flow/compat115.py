"""p115client 依赖兼容垫片。

``p115client`` 0.0.9.6.5.1 依赖 python-concurrenttools 的旧函数名
``threadpool_map`` / ``taskgroup_map``，而 concurrenttools 0.1.8 已将二者
改名为 ``thread_conmap`` / ``async_conmap``，导致 ``import p115client`` 直接
抛 ImportError。

本模块必须在**任何** ``import p115client`` 之前执行：插件入口（init_plugin、
定时任务、API、事件回调）统一先 ``import compat115``。
"""

from __future__ import annotations

import importlib
from typing import List

_ALIASES = {
    "threadpool_map": "thread_conmap",
    "taskgroup_map": "async_conmap",
}

_patched: List[str] = []


def ensure() -> List[str]:
    """补齐 concurrenttools 缺失的旧函数别名。

    :return: 本次实际补上的别名列表（已存在则为空）
    """
    try:
        ct = importlib.import_module("concurrenttools")
    except ImportError:
        return []

    patched: List[str] = []
    for old, new in _ALIASES.items():
        if hasattr(ct, old):
            continue
        if not hasattr(ct, new):
            continue
        setattr(ct, old, getattr(ct, new))
        patched.append(old)

    if patched:
        for name in patched:
            if name not in _patched:
                _patched.append(name)
    return patched


def patched_names() -> List[str]:
    """返回累计补上的别名，供启动自检日志使用。"""
    return list(_patched)


ensure()

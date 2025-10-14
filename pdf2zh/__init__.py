from __future__ import annotations

import logging


def _install_runtime_patches() -> None:
    """Apply compatibility shims required at import time."""
    try:
        import numpy as _np
    except Exception:  # pragma: no cover - numpy is a hard dependency
        return

    if getattr(_np, "_pdf2zh_fromstring_patched", False):
        return

    original_fromstring = _np.fromstring

    def safe_fromstring(  # type: ignore[override]
        data,
        dtype=float,
        count=-1,
        *,
        sep="",
    ):
        """Fallback to ``numpy.frombuffer`` for byte inputs."""

        if isinstance(data, (bytes, bytearray, memoryview)) and (sep == "" or sep is None):
            return _np.frombuffer(data, dtype=dtype, count=count)
        return original_fromstring(data, dtype=dtype, count=count, sep=sep)

    _np.fromstring = safe_fromstring  # type: ignore[assignment]
    _np._pdf2zh_fromstring_patched = True  # type: ignore[attr-defined]


_install_runtime_patches()

from pdf2zh.high_level import translate, translate_stream  # noqa: E402

log = logging.getLogger(__name__)

__version__ = "1.9.11"
__author__ = "Byaidu"
__all__ = ["translate", "translate_stream"]


del _install_runtime_patches

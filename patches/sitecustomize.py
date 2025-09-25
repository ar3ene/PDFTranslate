"""Runtime patches for pdf2zh/BabelDOC compatibility."""
from __future__ import annotations

import logging

try:
    import numpy as _np
except Exception:  # pragma: no cover - numpy should always be available
    _np = None

logger = logging.getLogger(__name__)


def _install_numpy_fromstring_patch() -> None:
    """Patch ``numpy.fromstring`` to fall back to ``frombuffer`` for binary data."""
    if _np is None:
        return

    # Avoid double patching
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
        """Compatibility wrapper for removed binary mode in numpy.fromstring.

        numpy>=2.0 removed the implicit binary mode when ``sep`` is ``""``. BabelDOC
        still calls ``np.fromstring`` with raw bytes, so we detect that scenario and
        delegate to ``numpy.frombuffer`` instead. For text inputs we fall back to the
        original behaviour.
        """

        if isinstance(data, (bytes, bytearray, memoryview)) and (sep == "" or sep is None):
            return _np.frombuffer(data, dtype=dtype, count=count)
        return original_fromstring(data, dtype=dtype, count=count, sep=sep)

    _np.fromstring = safe_fromstring  # type: ignore[assignment]
    _np._pdf2zh_fromstring_patched = True  # type: ignore[attr-defined]
    logger.debug("Applied numpy.fromstring compatibility patch for pdf2zh")


def _main() -> None:
    try:
        _install_numpy_fromstring_patch()
    except Exception:  # pragma: no cover - keep sitecustomize robust
        logger.exception("Failed to apply pdf2zh runtime patches")


_main()

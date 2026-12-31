"""Validate numeric scalar and one-dimensional array inputs for credit risk models."""

import numpy as np
from numpy.typing import NDArray

type _NumericArray = NDArray[np.integer | np.floating]
type _Input = int | float | np.integer | np.floating | _NumericArray


def _as_finite_array(name: str, value: _Input) -> _NumericArray:
    """Represent a scalar as a 0-D array and preserve a 1-D facility array."""
    if type(value) in (int, float):
        try:
            data = np.asarray(value, dtype=np.float64)
        except OverflowError as exc:
            raise ValueError(f"{name} exceeds the float64 range.") from exc
    elif type(value) is np.ndarray or isinstance(value, np.generic):
        if value.dtype.kind not in "iuf":
            raise TypeError(f"{name} must contain integers or floating-point values.")
        if type(value) is np.ndarray and (value.ndim != 1 or value.size == 0):
            raise ValueError(f"{name} must be a nonempty 1-D array. Got {value.shape}.")
        data = np.asarray(value)
    else:
        raise TypeError(f"{name} must be a real scalar or a NumPy array.")

    if not np.all(np.isfinite(data)):
        raise ValueError(f"{name} must contain only finite values.")
    return data

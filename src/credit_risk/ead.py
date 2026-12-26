"""Calculate facility exposure at default using a credit conversion factor."""

import numpy as np
from numpy.typing import NDArray

type _Input = float | np.integer | np.floating | np.ndarray


def calculate_ead(
    *,
    drawn_amount: _Input,
    undrawn_amount: _Input,
    ccf: _Input,
) -> float | NDArray[np.float64]:
    """Return EAD in USD for one facility or a batch in facility order.

    Supply both balances as scalars or as matching nonempty 1-D arrays.
    Use a decimal CCF per facility or one scalar CCF for the entire batch.
    """
    drawn = _as_finite_array("drawn_amount", drawn_amount)
    undrawn = _as_finite_array("undrawn_amount", undrawn_amount)
    factor = _as_finite_array("ccf", ccf)

    if drawn.shape != undrawn.shape:
        raise ValueError(
            "drawn_amount and undrawn_amount must have the same shape. "
            f"Got {drawn.shape} and {undrawn.shape}."
        )
    if factor.ndim != 0 and factor.shape != drawn.shape:
        raise ValueError(
            f"ccf must be scalar or match the balance shape {drawn.shape}. "
            f"Got {factor.shape}."
        )

    if np.any(drawn < 0):
        raise ValueError("drawn_amount must be non-negative.")
    if np.any(undrawn < 0):
        raise ValueError("undrawn_amount must be non-negative.")
    if np.any((factor < 0) | (factor > 1)):
        raise ValueError("ccf must be between 0 and 1, inclusive.")

    # Check the original values before rounding to float64 for arithmetic.
    try:
        with np.errstate(over="raise"):
            drawn = drawn.astype(np.float64, copy=False)
            undrawn = undrawn.astype(np.float64, copy=False)
            factor = factor.astype(np.float64, copy=False)
            ead = drawn + factor * undrawn
    except FloatingPointError as exc:
        raise ValueError("An input or EAD exceeds the float64 range.") from exc

    if not np.all(np.isfinite(ead)):
        raise ValueError("EAD must be finite.")
    return float(ead) if drawn.ndim == 0 else ead


def _as_finite_array(name: str, value: _Input) -> np.ndarray:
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
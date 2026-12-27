"""Calculate facility exposure at default using a credit conversion factor."""

import numpy as np
from numpy.typing import NDArray

type _NumericArray = NDArray[np.integer | np.floating]
type _Input = int | float | np.integer | np.floating | _NumericArray


def calculate_ead(
    *,
    drawn_amount: _Input,
    undrawn_amount: _Input,
    ccf: _Input,
) -> float | NDArray[np.float64]:
    """Calculate exposure at default (EAD) in USD for each facility.

    Parameters
    ----------
    drawn_amount : int, float or ndarray of shape (n,)
        Outstanding balance in USD. Each amount must be finite and nonnegative.
    undrawn_amount : int, float or ndarray of shape (n,)
        Available undrawn balance in USD, finite and nonnegative.
        Match the shape and facility order of `drawn_amount`.
    ccf : int, float or ndarray of shape (n,)
        Credit conversion factor in [0, 1]. Use a scalar for a common CCF
        or one value per facility in the same order as the balances.

    Returns
    -------
    float or ndarray of shape (n,)
        Scalar balances give a Python float. Array balances give a float64
        array in facility order, even for a single row.

    Raises
    ------
    TypeError
        For unsupported input types, including booleans, ndarray subclasses
        and arrays without an integer or floating-point dtype.
    ValueError
        If an input is nonfinite, out of range or has an invalid shape,
        if NumPy raises a floating-point error during conversion or
        arithmetic, or if the result is nonfinite.

    Notes
    -----
    EAD = drawn_amount + ccf * undrawn_amount.

    Supply both balances as Python or NumPy scalars, or both as nonempty
    1-D arrays. The function pairs entries by position without checking
    facility IDs. Only a scalar CCF broadcasts. A one-element CCF array
    applies to a one-row batch. Zero-dimensional input arrays are rejected.

    Examples
    --------
    >>> calculate_ead(drawn_amount=80_000, undrawn_amount=40_000, ccf=0.50)
    100000.0
    >>> import numpy as np
    >>> amounts = calculate_ead(
    ...     drawn_amount=np.array([80_000, 50_000]),
    ...     undrawn_amount=np.array([40_000, 20_000]),
    ...     ccf=np.array([0.50, 0.25]),
    ... )
    >>> amounts.tolist()
    [100000.0, 55000.0]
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
        raise ValueError(f"EAD calculation failed: {exc}") from exc

    if not np.all(np.isfinite(ead)):
        raise ValueError("EAD must be finite.")
    return float(ead) if drawn.ndim == 0 else ead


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

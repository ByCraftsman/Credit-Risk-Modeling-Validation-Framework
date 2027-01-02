"""Assign fixed loss given default rates to loan facilities."""

import numpy as np
from numpy.typing import NDArray

from credit_risk._validation import _Input, _as_finite_array


def assign_fixed_lgd(
    *,
    fixed_lgd: _Input,
    n_facilities: int | np.integer,
) -> NDArray[np.float64]:
    """Assign one fixed LGD rate to each facility in input order.

    Parameters
    ----------
    fixed_lgd : int, float or ndarray of shape (n_facilities,)
        Finite decimal rates in [0, 1]. Supply a Python or NumPy scalar
        for a common rate or a numeric array with one rate per facility.
    n_facilities : int or numpy.integer
        Positive count of target facility records, determined independently
        of the number of supplied rates.

    Returns
    -------
    ndarray of shape (n_facilities,)
        A new float64 array, even when assigning a single facility.

    Raises
    ------
    TypeError
        For unsupported input types, including booleans.
    ValueError
        For a nonpositive count, a shape or length mismatch, or a rate
        that is nonfinite or outside [0, 1].

    Notes
    -----
    Only a scalar broadcasts. A one-element array describes one facility.
    Portfolio assembly aligns facility IDs and calculates monetary losses.
    """
    # Accept signed and unsigned NumPy integers, excluding time intervals.
    if isinstance(n_facilities, np.generic) and n_facilities.dtype.kind in "iu":
        n_facilities = int(n_facilities)
    if type(n_facilities) is not int:
        raise TypeError("n_facilities must be an integer scalar.")
    if n_facilities <= 0:
        raise ValueError("n_facilities must be positive.")

    rates = _as_finite_array("fixed_lgd", fixed_lgd)
    if rates.ndim == 1 and rates.size != n_facilities:
        raise ValueError(
            f"Expected {n_facilities} fixed_lgd values. Got {rates.size}."
        )
    if np.any((rates < 0) | (rates > 1)):
        raise ValueError("fixed_lgd must be between 0 and 1, inclusive.")

    if rates.ndim == 0:
        return np.full(n_facilities, rates, dtype=np.float64)
    return rates.astype(np.float64, copy=True)

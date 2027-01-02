"""Verify fixed LGD assignment against the independent cases in M05 §4."""

from typing import Any

import numpy as np
import pytest

from credit_risk.lgd import assign_fixed_lgd


@pytest.mark.parametrize(
    "fixed_lgd, n_facilities, expected",
    [
        pytest.param(0.25, 4, [0.25, 0.25, 0.25, 0.25], id="common-rate"),
        pytest.param(0.25, 1, [0.25], id="one-facility-scalar"),
        pytest.param(np.array([0.25]), 1, [0.25], id="one-facility-vector"),
        pytest.param(
            np.float32(0.375), np.int64(2), [0.375, 0.375], id="numpy-scalars"
        ),
        pytest.param(np.array([1, 0]), np.uint32(2), [1.0, 0.0], id="integer-rates"),
        pytest.param(
            np.array([0.0, 0.2567, 1.0]),
            3,
            [0.0, 0.2567, 1.0],
            id="bounds-and-precision",
        ),
    ],
)
def test_fixed_lgd_assignment(
    fixed_lgd: float | np.floating | np.ndarray,
    n_facilities: int | np.integer,
    expected: list[float],
) -> None:
    """Broadcast only scalars and return a float64 vector even for one facility."""
    assigned = assign_fixed_lgd(fixed_lgd=fixed_lgd, n_facilities=n_facilities)

    assert type(assigned) is np.ndarray
    np.testing.assert_array_equal(assigned, np.array(expected), strict=True)


def test_facility_order_and_input_independence() -> None:
    """Keep F01 and F02 in Data Dictionary §4 order and protect the input."""
    rates = np.array([0.40, 0.60], dtype=np.float64)
    expected = np.array([0.40, 0.60])

    assigned = assign_fixed_lgd(fixed_lgd=rates, n_facilities=2)

    np.testing.assert_array_equal(assigned, expected, strict=True)
    np.testing.assert_array_equal(rates, expected, strict=True)
    assigned[0] = 0.10
    np.testing.assert_array_equal(rates, expected, strict=True)


def test_requires_keyword_arguments() -> None:
    """Require named arguments even when both values are valid."""
    with pytest.raises(TypeError):
        assign_fixed_lgd(0.25, 2)


@pytest.mark.parametrize(
    "fixed_lgd, n_facilities, expected_error",
    [
        pytest.param([0.25], 1, TypeError, id="list"),
        pytest.param(True, 1, TypeError, id="boolean-rate"),
        pytest.param(0.25, True, TypeError, id="boolean-count"),
        pytest.param(0.25, 2.0, TypeError, id="float-count"),
        pytest.param(0.25, np.timedelta64(2, "D"), TypeError, id="time-interval"),
        pytest.param(0.25, 0, ValueError, id="zero-count"),
        pytest.param(0.25, -1, ValueError, id="negative-count"),
        pytest.param(np.array(0.25), 1, ValueError, id="zero-dimensional"),
        pytest.param(np.array([[0.25]]), 1, ValueError, id="two-dimensional"),
        pytest.param(np.array([]), 1, ValueError, id="empty-vector"),
        pytest.param(np.array([0.25]), 2, ValueError, id="no-vector-broadcast"),
        pytest.param(np.array([0.40, 0.60]), 1, ValueError, id="too-many-rates"),
        pytest.param(np.array([0.25, np.nan]), 2, ValueError, id="nan-in-batch"),
        pytest.param(np.array([np.inf, 0.25]), 2, ValueError, id="inf-in-batch"),
        pytest.param(np.array([0.25, -0.01]), 2, ValueError, id="negative-rate"),
        pytest.param(25, 1, ValueError, id="rate-as-percent"),
        pytest.param(np.nextafter(1.0, np.inf), 1, ValueError, id="just-above-one"),
    ],
)
def test_rejects_invalid_inputs(
    fixed_lgd: Any, n_facilities: Any, expected_error: type[Exception]
) -> None:
    """Reject the entire assignment when any input violates the contract."""
    with pytest.raises(expected_error):
        assign_fixed_lgd(fixed_lgd=fixed_lgd, n_facilities=n_facilities)


def test_checks_bounds_before_float64_conversion() -> None:
    """The next longdouble above one can round back to one in float64."""
    above_one = np.nextafter(np.longdouble(1), np.longdouble(2))

    with pytest.raises(ValueError):
        assign_fixed_lgd(fixed_lgd=np.array([above_one]), n_facilities=1)

"""Verify facility EAD against reference values from the project documents."""

from typing import Any

import numpy as np
import pytest

from credit_risk.ead import calculate_ead


def test_scalar_ead_for_large_corporate_revolver() -> None:
    """Apply the 62.5% EAD ratio in Synthetic Portfolio Design §2.5 to USD 10M."""
    ead = calculate_ead(
        drawn_amount=2_500_000,
        undrawn_amount=7_500_000,
        ccf=0.50,
    )

    assert type(ead) is float
    assert ead == 6_250_000.0


def test_ead_for_data_dictionary_facilities() -> None:
    """Check Data Dictionary §4 exposures and the Validation Framework §3 total."""
    ead = calculate_ead(
        drawn_amount=np.array([80_000, 50_000]),
        undrawn_amount=np.array([40_000, 20_000]),
        ccf=np.array([0.50, 0.25]),
    )

    expected = np.array([100_000.0, 55_000.0])
    np.testing.assert_array_equal(ead, expected, strict=True)
    assert ead.sum() == 155_000.0


@pytest.mark.parametrize(
    "drawn, undrawn, ccf, expected",
    [
        pytest.param(60_000, 40_000, 0.00, 60_000.0, id="zero-ccf"),
        pytest.param(60_000, 40_000, 1.00, 100_000.0, id="full-ccf"),
        pytest.param(100_000, 0, 0.50, 100_000.0, id="fully-drawn"),
        pytest.param(0, 100_000, 0.50, 50_000.0, id="fully-undrawn"),
        pytest.param(0, 0, 0.50, 0.0, id="zero-balances"),
    ],
)
def test_ead_boundaries(
    drawn: int, undrawn: int, ccf: float, expected: float
) -> None:
    """Check CCF endpoints and zero balances for a single facility."""
    ead = calculate_ead(
        drawn_amount=drawn,
        undrawn_amount=undrawn,
        ccf=ccf,
    )

    assert type(ead) is float
    assert ead == expected


@pytest.mark.parametrize(
    "field, value, expected_error",
    [
        pytest.param("drawn_amount", -1, ValueError, id="negative-drawn"),
        pytest.param("undrawn_amount", -1, ValueError, id="negative-undrawn"),
        pytest.param("ccf", -0.01, ValueError, id="ccf-below-zero"),
        pytest.param("ccf", 1.01, ValueError, id="ccf-above-one"),
        pytest.param("ccf", 50, ValueError, id="ccf-as-percent"),
        pytest.param("drawn_amount", np.nan, ValueError, id="nan-drawn"),
        pytest.param("undrawn_amount", np.nan, ValueError, id="nan-undrawn"),
        pytest.param("ccf", np.nan, ValueError, id="nan-ccf"),
        pytest.param("drawn_amount", np.inf, ValueError, id="positive-infinity"),
        pytest.param("undrawn_amount", -np.inf, ValueError, id="negative-infinity"),
        pytest.param("ccf", None, TypeError, id="missing-ccf"),
        pytest.param("ccf", "0.50", TypeError, id="string-ccf"),
        pytest.param("ccf", True, TypeError, id="boolean-ccf"),
        pytest.param("drawn_amount", np.bool_(True), TypeError, id="numpy-boolean"),
        pytest.param("undrawn_amount", 1 + 0j, TypeError, id="complex-undrawn"),
    ],
)
def test_rejects_invalid_inputs(
    field: str, value: Any, expected_error: type[Exception]
) -> None:
    """Reject one invalid input and identify it in the error message."""
    inputs = {"drawn_amount": 60_000, "undrawn_amount": 40_000, "ccf": 0.50}
    inputs[field] = value

    with pytest.raises(expected_error, match=rf"\b{field}\b"):
        calculate_ead(**inputs)


def test_single_facility_return_types() -> None:
    """Preserve sub-cent EAD for NumPy scalars and a one-row batch."""
    drawn = np.array([80_000])
    undrawn = np.array([40_000.25])
    ccf = np.array([0.50])

    scalar = calculate_ead(
        drawn_amount=drawn[0], undrawn_amount=undrawn[0], ccf=ccf[0]
    )
    batch = calculate_ead(drawn_amount=drawn, undrawn_amount=undrawn, ccf=ccf)

    expected = 100_000.125
    assert type(scalar) is float
    assert scalar == expected
    assert type(batch) is np.ndarray
    np.testing.assert_array_equal(batch, np.array([expected]), strict=True)


def test_batch_with_shared_ccf() -> None:
    """Apply one scalar CCF to all facilities and return float64 EAD."""
    ead = calculate_ead(
        drawn_amount=np.array([80_000, 50_000], dtype=np.float32),
        undrawn_amount=np.array([40_000, 20_000], dtype=np.float32),
        ccf=0.50,
    )

    expected = np.array([100_000.0, 60_000.0], dtype=np.float64)
    np.testing.assert_array_equal(ead, expected, strict=True)


def test_batch_preserves_input_arrays() -> None:
    """Allow the same balances and CCFs to be reused in later calculations."""
    inputs = {
        "drawn_amount": np.array([80_000.0, 50_000.0]),
        "undrawn_amount": np.array([40_000.0, 20_000.0]),
        "ccf": np.array([0.50, 0.25]),
    }
    before = {name: values.copy() for name, values in inputs.items()}

    calculate_ead(**inputs)

    for name, values in inputs.items():
        np.testing.assert_array_equal(values, before[name], strict=True)


@pytest.mark.parametrize(
    "drawn, undrawn, ccf",
    [
        pytest.param(np.array([]), np.array([]), 0.50, id="empty-batch"),
        pytest.param(np.ones((2, 1)), np.ones(2), 0.50, id="column-balance"),
        pytest.param(np.ones(2), np.ones(1), 0.50, id="unequal-balances"),
        pytest.param(1, np.ones(2), 0.50, id="scalar-drawn"),
        pytest.param(np.ones(2), 1, 0.50, id="scalar-undrawn"),
        pytest.param(np.ones(2), np.ones(2), np.array(0.50), id="zero-dim-ccf"),
        pytest.param(np.ones(2), np.ones(2), np.array([0.50]), id="short-ccf"),
        pytest.param(1, 1, np.array([0.50]), id="array-ccf-for-scalars"),
    ],
)
def test_rejects_invalid_shapes(drawn: Any, undrawn: Any, ccf: Any) -> None:
    """Reject shapes that NumPy could silently broadcast or accept."""
    with pytest.raises(ValueError):
        calculate_ead(drawn_amount=drawn, undrawn_amount=undrawn, ccf=ccf)


@pytest.mark.parametrize(
    "field, value, expected_error",
    [
        pytest.param("drawn_amount", [80, 50], TypeError, id="list"),
        pytest.param("ccf", np.array([True, False]), TypeError, id="bool-array"),
        pytest.param("ccf", np.array(["0.5", "0.25"]), TypeError, id="string-array"),
        pytest.param("ccf", np.ma.array([0.5, 0.25]), TypeError, id="masked-array"),
        pytest.param(
            "drawn_amount", np.array([80, -1]), ValueError, id="negative-drawn-row"
        ),
        pytest.param(
            "undrawn_amount", np.array([40, -1]), ValueError, id="negative-undrawn-row"
        ),
        pytest.param("ccf", np.array([0.50, np.nan]), ValueError, id="nan-row"),
        pytest.param("ccf", np.array([0.50, 1.01]), ValueError, id="invalid-ccf-row"),
    ],
)
def test_rejects_invalid_batch_inputs(
    field: str, value: Any, expected_error: type[Exception]
) -> None:
    """Reject the entire batch if one field or one facility is invalid."""
    inputs = {
        "drawn_amount": np.array([80, 50]),
        "undrawn_amount": np.array([40, 20]),
        "ccf": np.array([0.50, 0.25]),
    }
    inputs[field] = value

    with pytest.raises(expected_error, match=rf"\b{field}\b"):
        calculate_ead(**inputs)


def test_requires_keyword_arguments() -> None:
    """Require callers to name the two balances and the CCF."""
    with pytest.raises(TypeError):
        calculate_ead(80_000, 40_000, 0.50)


@pytest.mark.parametrize(
    "drawn, undrawn",
    [
        pytest.param(6_000_000, 4_000_000, id="partly-drawn"),
        pytest.param(0, 10_000_000, id="fully-undrawn"),
        pytest.param(10_000_000, 0, id="fully-drawn"),
    ],
)
def test_ead_bounds_and_ccf_sensitivity(drawn: int, undrawn: int) -> None:
    """Vary the CCF at fixed balances, as in Synthetic Portfolio Design G.4."""
    ccf = np.array([0.00, 0.25, 0.50, 0.75, 1.00])
    ead = calculate_ead(
        drawn_amount=np.full(ccf.shape, drawn),
        undrawn_amount=np.full(ccf.shape, undrawn),
        ccf=ccf,
    )

    assert np.all(drawn <= ead)
    assert np.all(ead <= drawn + undrawn)
    changes = np.diff(ead)
    assert np.all(changes >= 0)
    np.testing.assert_array_equal(changes, undrawn * np.diff(ccf))


@pytest.mark.parametrize("ccf", [0.00, 0.25, 0.50, 0.75, 1.00])
def test_balance_sensitivities(ccf: float) -> None:
    """Compare separate balance increases with a draw under a fixed commitment."""
    base = calculate_ead(drawn_amount=60_000, undrawn_amount=40_000, ccf=ccf)
    more_drawn = calculate_ead(drawn_amount=70_000, undrawn_amount=40_000, ccf=ccf)
    more_undrawn = calculate_ead(drawn_amount=60_000, undrawn_amount=50_000, ccf=ccf)
    drawdown = calculate_ead(drawn_amount=70_000, undrawn_amount=30_000, ccf=ccf)

    assert more_drawn - base == 10_000
    assert more_undrawn - base == ccf * 10_000
    assert drawdown - base == (1 - ccf) * 10_000


def test_ead_scales_with_balances() -> None:
    """Reproduce the uncapped scaling example in Synthetic Portfolio Design E.1."""
    drawn = np.array([6_000_000, 1_000_000])
    undrawn = np.array([0, 3_000_000])
    ccf = np.array([0.00, 0.50])
    scale = 1.25

    base = calculate_ead(drawn_amount=drawn, undrawn_amount=undrawn, ccf=ccf)
    scaled = calculate_ead(
        drawn_amount=scale * drawn, undrawn_amount=scale * undrawn, ccf=ccf
    )

    assert base.sum() == 8_500_000
    np.testing.assert_array_equal(scaled, scale * base)
    assert scaled.sum() == 10_625_000


@pytest.mark.parametrize(
    "ccfs, equivalent_ccf, expected",
    [
        pytest.param([0.50, 0.50], 0.50, 8_000_000, id="common-ccf"),
        pytest.param([0.25, 0.75], 0.625, 8_500_000, id="undrawn-weighted-ccf"),
    ],
)
def test_aggregation_preserves_ead(
    ccfs: list[float], equivalent_ccf: float, expected: int
) -> None:
    """Use the undrawn weights in Synthetic Portfolio Design G.1."""
    separate = calculate_ead(
        drawn_amount=np.array([4_000_000, 2_000_000]),
        undrawn_amount=np.array([1_000_000, 3_000_000]),
        ccf=np.array(ccfs),
    )
    combined = calculate_ead(
        drawn_amount=6_000_000, undrawn_amount=4_000_000, ccf=equivalent_ccf
    )

    assert separate.sum() == expected
    assert combined == expected


def test_decimal_ead_precision() -> None:
    """Allow float64 rounding while preserving fractions of a cent."""
    ead = calculate_ead(
        drawn_amount=np.array([0.10, 60_000_000.01]),
        undrawn_amount=np.array([2.00, 14_999_999.99]),
        ccf=np.array([0.10, 0.37]),
    )

    expected = np.array([0.30, 65_550_000.0063])
    np.testing.assert_allclose(ead, expected, rtol=1e-15, atol=0.0)


def test_float32_inputs_preserve_small_ead_increment() -> None:
    """A float32 sum would lose the extra 50 cents at this balance."""
    ead = calculate_ead(
        drawn_amount=np.float32(60_000_000),
        undrawn_amount=np.float32(1),
        ccf=np.float32(0.50),
    )

    assert ead == 60_000_000.50


def test_rejects_ccf_just_above_one() -> None:
    """Keep the input bound strict even for the next float64 above one."""
    ccf = np.nextafter(1.0, np.inf)
    with pytest.raises(ValueError, match="ccf"):
        calculate_ead(drawn_amount=60_000, undrawn_amount=40_000, ccf=ccf)


def test_rejects_input_conversion_overflow() -> None:
    """Reject a Python integer too large for float64."""
    with pytest.raises(ValueError, match="drawn_amount"):
        calculate_ead(drawn_amount=10**400, undrawn_amount=0, ccf=0.0)


def test_rejects_ead_overflow() -> None:
    """Reject an overflowing sum even when each balance is finite."""
    limit = np.finfo(np.float64).max
    with pytest.raises(ValueError, match="overflow"):
        calculate_ead(drawn_amount=limit, undrawn_amount=limit, ccf=1.0)

import pytest

from ukcivic import InvalidPostcode, is_valid, normalise
from ukcivic.postcode import nation, outward


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("sw1a1aa", "SW1A 1AA"),
        ("SW1A 1AA", "SW1A 1AA"),
        ("  br8   7re ", "BR8 7RE"),
        ("M1 1AE", "M1 1AE"),
        ("B33 8TH", "B33 8TH"),
        ("CR2 6XH", "CR2 6XH"),
        ("DN55 1PT", "DN55 1PT"),
        ("EC1A 1BB", "EC1A 1BB"),
        ("W1A 0AX", "W1A 0AX"),
        ("GIR 0AA", "GIR 0AA"),
        ("BT1 5GS", "BT1 5GS"),
    ],
)
def test_normalise_valid(raw, expected):
    assert normalise(raw) == expected
    assert is_valid(raw)


@pytest.mark.parametrize("raw", ["", "SW1A", "12345", "SW1A 1AAA", "QQ1 1QQ1", "SW1A 1CI", None, 123])
def test_normalise_rejects(raw):
    with pytest.raises(InvalidPostcode):
        normalise(raw)
    assert not is_valid(raw)


def test_invalid_postcode_is_a_value_error():
    with pytest.raises(ValueError):
        normalise("nope")


def test_outward():
    assert outward("sw1a1aa") == "SW1A"


@pytest.mark.parametrize(
    "code, country",
    [
        ("E14001465", "England"),
        ("W07000091", "Wales"),
        ("S16000104", "Scotland"),
        ("N06000001", "Northern Ireland"),
        (None, None),
        ("X1", None),
    ],
)
def test_nation(code, country):
    assert nation(code) == country

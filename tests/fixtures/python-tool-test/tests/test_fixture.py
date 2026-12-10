from fixture_ok import add, checksum


def test_add() -> None:
    assert add(2, 3) == 5


def test_checksum_is_stable() -> None:
    assert checksum([1, 2, 3]) == 14


def test_fails_on_purpose() -> None:
    assert add(2, 2) == 5

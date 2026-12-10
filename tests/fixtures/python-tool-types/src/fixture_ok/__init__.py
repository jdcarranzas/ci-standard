"""Fixture package: a couple of pure functions."""


def add(a: int, b: int) -> int:
    return a + b


def checksum(values: list[int]) -> int:
    """Deterministic output used by the regression recipe."""
    return sum((i + 1) * v for i, v in enumerate(values)) % 9973


def broken() -> int:
    return "not an int"

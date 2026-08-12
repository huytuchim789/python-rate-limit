import pytest


class FakeClock:
    def __init__(self, start_ms: int = 0) -> None:
        self._t = start_ms

    def now(self) -> int:
        return self._t

    def advance(self, ms: int):
        self._t += ms


@pytest.fixture
def clock():
    return FakeClock(0)

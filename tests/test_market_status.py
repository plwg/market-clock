from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from market_clock import get_market_status
from market_clock.get_market_info import ALL_MARKET_INFO

NY = ZoneInfo("America/New_York")
NASDAQ_23_5 = ALL_MARKET_INFO["NASDAQ-23/5"]


def ny(*args: int) -> datetime:
    return datetime(*args, tzinfo=NY)


@pytest.mark.parametrize(
    ("now", "expected_open", "expected_event"),
    [
        # Before launch: closed until the first session on Sun 2026-12-06 21:00.
        (ny(2026, 11, 30, 10, 0), False, ny(2026, 12, 6, 21, 0)),
        (ny(2026, 12, 6, 20, 59), False, ny(2026, 12, 6, 21, 0)),
        # Sunday night opens the Monday trade date.
        (ny(2026, 12, 6, 21, 0), True, ny(2026, 12, 7, 20, 0)),
        (ny(2026, 12, 7, 3, 0), True, ny(2026, 12, 7, 20, 0)),
        (ny(2026, 12, 7, 12, 0), True, ny(2026, 12, 7, 20, 0)),
        # Nightly 20:00-21:00 pause.
        (ny(2026, 12, 7, 20, 0), False, ny(2026, 12, 7, 21, 0)),
        (ny(2026, 12, 7, 20, 30), False, ny(2026, 12, 7, 21, 0)),
        (ny(2026, 12, 7, 21, 0), True, ny(2026, 12, 8, 20, 0)),
        # Friday close to Sunday reopen.
        (ny(2026, 12, 11, 20, 0), False, ny(2026, 12, 13, 21, 0)),
        (ny(2026, 12, 12, 12, 0), False, ny(2026, 12, 13, 21, 0)),
        # Half day Thu 2026-12-24 closes at 17:00; Fri 12-25 is a holiday,
        # so the next session opens Sun 12-27 21:00.
        (ny(2026, 12, 24, 16, 59), True, ny(2026, 12, 24, 17, 0)),
        (ny(2026, 12, 24, 17, 0), False, ny(2026, 12, 27, 21, 0)),
        (ny(2026, 12, 24, 21, 30), False, ny(2026, 12, 27, 21, 0)),
        # Holiday Mon 2027-01-18: no Sunday-night session, reopens Mon 21:00.
        (ny(2027, 1, 15, 20, 0), False, ny(2027, 1, 18, 21, 0)),
        (ny(2027, 1, 17, 21, 30), False, ny(2027, 1, 18, 21, 0)),
        (ny(2027, 1, 18, 21, 0), True, ny(2027, 1, 19, 20, 0)),
    ],
)
def test_nasdaq_23_5_status(
    now: datetime, expected_open: bool, expected_event: datetime
) -> None:
    is_open, event = get_market_status(NASDAQ_23_5, now)
    assert is_open == expected_open
    assert event == expected_event


def test_regular_nasdaq_unchanged() -> None:
    nasdaq = ALL_MARKET_INFO["NASDAQ"]
    assert get_market_status(nasdaq, ny(2026, 12, 7, 21, 0)) == (
        False,
        ny(2026, 12, 8, 9, 30),
    )
    assert get_market_status(nasdaq, ny(2026, 12, 7, 12, 0)) == (
        True,
        ny(2026, 12, 7, 16, 0),
    )

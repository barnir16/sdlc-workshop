"""Poll logic as plain functions over plain data.

Nothing here touches files or Streamlit. That's what makes it easy to test: every
function takes a poll and returns a value or a new poll.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TypedDict


class Poll(TypedDict):
    question: str
    options: list[str]
    votes: dict[str, int]


def create_poll(question: str, options: list[str]) -> Poll:
    """Return a new poll with zero votes. Surrounding whitespace and blank options are dropped."""
    question = question.strip()
    cleaned = [option.strip() for option in options if option.strip()]
    if not question:
        raise ValueError("A poll needs a question.")
    if len(cleaned) < 2:
        raise ValueError("A poll needs at least two options.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Options must be unique.")
    return {"question": question, "options": cleaned, "votes": {option: 0 for option in cleaned}}


def vote(poll: Poll, option: str) -> Poll:
    """Return a copy of the poll with one more vote for `option`."""
    if option not in poll["votes"]:
        raise ValueError(f"Unknown option: {option!r}")
    votes = {**poll["votes"], option: poll["votes"][option] + 1}
    return {**poll, "votes": votes}


def tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, in the order the options were created."""
    return [(option, poll["votes"][option]) for option in poll["options"]]


def total_votes(poll: Poll) -> int:
    return sum(poll["votes"].values())


def format_share(count: int, total: int) -> str:
    """`count` as a share of `total`: one decimal, rounded half-up, `~` when rounded.

    2 of 4 is "50%", 1 of 8 is "12.5%", 1 of 3 is "~33.3%". No votes at all is "0%".
    """
    if total == 0:
        return "0%"
    exact = Decimal(count) * 100 / Decimal(total)
    rounded = exact.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    text = f"{rounded.normalize():f}%"
    return text if rounded == exact else f"~{text}"


def results(poll: Poll) -> list[tuple[str, str, str]]:
    """(option, share, emoji) for each option, in the order the options were created."""
    total = total_votes(poll)
    return [(option, format_share(count, total), "") for option, count in tally(poll)]

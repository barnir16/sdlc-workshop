import pytest

from poll.core import create_poll, format_share, results, tally, total_votes, vote


def make_poll():
    return create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])


def test_create_poll_starts_with_zero_votes():
    poll = make_poll()

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi", "Salad"]
    assert poll["votes"] == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_create_poll_trims_whitespace_and_drops_blank_options():
    poll = create_poll("  Lunch?  ", [" Pizza ", "", "   ", "Sushi"])

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi"]


def test_create_poll_needs_a_question():
    with pytest.raises(ValueError, match="question"):
        create_poll("   ", ["Pizza", "Sushi"])


def test_create_poll_needs_two_options():
    with pytest.raises(ValueError, match="two options"):
        create_poll("Lunch?", ["Pizza", ""])


def test_create_poll_rejects_duplicate_options():
    with pytest.raises(ValueError, match="unique"):
        create_poll("Lunch?", ["Pizza", "Pizza"])


def test_vote_adds_one_vote_to_the_option():
    poll = vote(make_poll(), "Sushi")

    assert poll["votes"]["Sushi"] == 1
    assert poll["votes"]["Pizza"] == 0


def test_vote_leaves_the_original_poll_unchanged():
    original = make_poll()

    vote(original, "Pizza")

    assert original["votes"]["Pizza"] == 0


def test_vote_for_an_unknown_option_raises():
    with pytest.raises(ValueError, match="Unknown option"):
        vote(make_poll(), "Burgers")


def test_tally_keeps_the_order_options_were_created_in():
    poll = vote(vote(make_poll(), "Salad"), "Salad")

    assert tally(poll) == [("Pizza", 0), ("Sushi", 0), ("Salad", 2)]


def test_total_votes_counts_every_vote():
    poll = vote(vote(vote(make_poll(), "Pizza"), "Sushi"), "Pizza")

    assert total_votes(poll) == 3


def test_total_votes_is_zero_for_a_new_poll():
    assert total_votes(make_poll()) == 0


def poll_with_votes(counts):
    """A poll whose options are the keys of `counts`, in order, with those vote counts."""
    poll = create_poll("Lunch?", list(counts))
    return {**poll, "votes": dict(counts)}


@pytest.mark.parametrize(
    ("count", "total", "expected"),
    [
        (2, 4, "50%"),
        (0, 4, "0%"),
        (4, 4, "100%"),
        (1, 8, "12.5%"),
        (1, 3, "~33.3%"),
        (2, 3, "~66.7%"),
        (1, 14, "~7.1%"),
        (1, 3000, "~0%"),
        (0, 0, "0%"),
    ],
)
def test_format_share(count, total, expected):
    assert format_share(count, total) == expected


def test_format_share_rounds_half_up():
    # 1 of 16 is exactly 6.25%; half-to-even rounding would give 6.2.
    assert format_share(1, 16) == "~6.3%"


def test_results_keep_creation_order_whatever_the_votes():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 3, "Salad": 0})

    assert [option for option, _, _ in results(poll)] == ["Pizza", "Sushi", "Salad"]


def test_results_show_each_share():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 3, "Salad": 0})

    assert [share for _, share, _ in results(poll)] == ["25%", "75%", "0%"]


def test_shares_are_not_adjusted_to_add_up_to_100():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 1, "Salad": 1})

    assert [share for _, share, _ in results(poll)] == ["~33.3%"] * 3


def test_results_with_zero_votes_show_zero_percent_without_raising():
    assert [share for _, share, _ in results(make_poll())] == ["0%", "0%", "0%"]

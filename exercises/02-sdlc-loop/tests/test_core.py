import pytest

from poll.core import (
    EMPTY_POLL_MESSAGE,
    create_poll,
    escape_markdown,
    format_share,
    join_names,
    results,
    tally,
    tie_comments,
    total_votes,
    vote,
)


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


def test_results_for_the_a_to_f_example():
    poll = poll_with_votes({"A": 40, "B": 40, "C": 7, "D": 7, "E": 6, "F": 0})

    assert results(poll) == [
        ("A", "40%", "🥇"),
        ("B", "40%", "🥇"),
        ("C", "7%", "🥈"),
        ("D", "7%", "🥈"),
        ("E", "6%", "🥉"),
        ("F", "0%", "💀"),
    ]


def test_ranks_below_bronze_get_applause():
    poll = poll_with_votes({"Pizza": 5, "Sushi": 3, "Salad": 2, "Tacos": 1})

    assert [emoji for _, _, emoji in results(poll)] == ["🥇", "🥈", "🥉", "👏"]


def test_everyone_tied_with_votes_all_get_gold():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 1, "Salad": 1})

    assert [emoji for _, _, emoji in results(poll)] == ["🥇", "🥇", "🥇"]


def test_options_without_votes_get_a_skull_next_to_options_with_votes():
    poll = poll_with_votes({"Pizza": 0, "Sushi": 2, "Salad": 0})

    assert [emoji for _, _, emoji in results(poll)] == ["💀", "🥇", "💀"]


def test_a_tiny_share_that_rounds_to_zero_still_earns_its_medal():
    poll = poll_with_votes({"Pizza": 2999, "Sushi": 1})

    assert results(poll)[1] == ("Sushi", "~0%", "🥈")


def test_a_poll_with_no_votes_is_all_skulls():
    assert [emoji for _, _, emoji in results(make_poll())] == ["💀", "💀", "💀"]


def test_tie_comments_for_the_a_to_f_example():
    poll = poll_with_votes({"A": 40, "B": 40, "C": 7, "D": 7, "E": 6, "F": 0})

    assert tie_comments(poll) == [
        "🥇 A & B: gold! go tell your moms how proud they should be right now!",
        "🥈 C & D: silver, shared custody.",
    ]


def test_a_three_way_tie_lists_names_with_commas_and_an_ampersand():
    poll = poll_with_votes({"Pizza": 2, "Sushi": 2, "Salad": 2})

    assert tie_comments(poll) == [
        "🥇 Pizza, Sushi & Salad: gold! go tell your moms how proud they should be right now!"
    ]


def test_a_bronze_tie_gets_the_bronze_comment():
    poll = poll_with_votes({"Pizza": 5, "Sushi": 3, "Salad": 2, "Tacos": 2})

    assert tie_comments(poll) == ["🥉 Salad & Tacos: bronze, buy one get one free."]


def test_no_ties_means_no_comments():
    poll = poll_with_votes({"Pizza": 3, "Sushi": 2, "Salad": 1})

    assert tie_comments(poll) == []


def test_ties_among_applause_or_skulls_get_no_comment():
    poll = poll_with_votes({"A": 5, "B": 4, "C": 3, "D": 1, "E": 1, "F": 0, "G": 0})

    assert tie_comments(poll) == []


def test_the_empty_poll_message():
    assert EMPTY_POLL_MESSAGE == "🦗 Crickets… this poll is lonelier than a gym in February."


def test_a_poll_with_no_votes_has_no_tie_comments():
    assert tie_comments(make_poll()) == []


def test_format_share_drops_point_zero_after_rounding():
    # 50.01% rounds to 50.0, shown without the ".0" but still marked as rounded.
    assert format_share(5001, 10000) == "~50%"


def test_fifth_rank_and_below_get_applause():
    poll = poll_with_votes({"A": 5, "B": 4, "C": 3, "D": 2, "E": 1})

    assert [emoji for _, _, emoji in results(poll)] == ["🥇", "🥈", "🥉", "👏", "👏"]


def test_tie_comments_in_gold_silver_bronze_order():
    poll = poll_with_votes({"A": 3, "B": 3, "C": 2, "D": 2, "E": 1, "F": 1})

    assert tie_comments(poll) == [
        "🥇 A & B: gold! go tell your moms how proud they should be right now!",
        "🥈 C & D: silver, shared custody.",
        "🥉 E & F: bronze, buy one get one free.",
    ]


def test_tied_names_follow_creation_order_when_not_adjacent():
    poll = poll_with_votes({"A": 2, "B": 5, "C": 2})

    assert tie_comments(poll) == ["🥈 A & C: silver, shared custody."]


def test_four_way_tie_joins_names_with_commas_and_one_ampersand():
    poll = poll_with_votes({"A": 1, "B": 1, "C": 1, "D": 1})

    assert tie_comments(poll) == [
        "🥇 A, B, C & D: gold! go tell your moms how proud they should be right now!"
    ]


def test_medals_ignore_vote_keys_that_are_not_options():
    # Review R2: a stray key in a hand-edited poll.json must not steal the gold.
    poll = {
        **make_poll(),
        "options": ["Pizza", "Sushi"],
        "votes": {"Pizza": 1, "Sushi": 1, "Salad": 5},
    }

    assert [emoji for _, _, emoji in results(poll)] == ["🥇", "🥇"]


@pytest.mark.parametrize(
    ("names", "expected"),
    [(["A"], "A"), (["A", "B"], "A & B"), (["A", "B", "C"], "A, B & C")],
)
def test_join_names(names, expected):
    # Review R3: a single name stands alone instead of " & A".
    assert join_names(names) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Pizza", "Pizza"),
        ("a_b", r"a\_b"),
        ("*x*", r"\*x\*"),
        ("[x](http://e.com)", r"\[x\](http://e.com)"),
        ("~tilde~ `code` <b> | pipe \\", r"\~tilde\~ \`code\` \<b\> \| pipe \\"),
        ("Fish & Chips!", "Fish & Chips!"),
    ],
)
def test_escape_markdown(text, expected):
    # Review R1: option names must show literally, not as formatting or links.
    assert escape_markdown(text) == expected

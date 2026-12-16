# Spec: Percentages and medals

Status: Approved (2026-12-16)

## Objective

People watching a live poll see, for every option, its share of the vote and one emoji
for its rank: 🥇🥈🥉 for the top three vote counts, 👏 for the rest that got votes, 💀 for
options nobody picked. Ties and an empty poll get short, playful messages. This goes
deliberately beyond menu feature #1 (a single 🏆 for the leader): the engineer chose a
podium instead.

## Scope

In scope:
- A results list under the existing bar chart: one row per option, in creation order,
  showing the option, its share and its emoji.
- Approximate shares shown with `~` and one decimal.
- Medal ranking with shared medals on ties ("no gaps" ranking).
- One fixed comment per tied medal, and one fixed message when the poll has no votes.
- New pure functions in `poll/core.py`, tested first in `tests/test_core.py`; `app.py`
  only renders what they return.

Out of scope:
- Changing how voting, creating or resetting a poll works.
- Removing or changing the existing bar chart and "N votes so far" caption.
- Sorting results by votes.
- Random or rotating jokes.
- Saving anything new to disk (`poll/store.py` and the JSON format are unchanged).
- Any other menu feature (close/reopen, multi-select, editing options, one vote per person).

## Success criteria

1. Given an option whose share is a whole number, when results are shown, then the share
   has no decimal and no `~` (2 votes of 4 → `50%`; 0 votes → `0%`; all votes → `100%`).
2. Given an option whose share has one exact decimal, then it is shown with that decimal
   and no `~` (1 vote of 8 → `12.5%`).
3. Given an option whose share needs rounding, then it is rounded half-up to one decimal
   and prefixed with `~` (1 of 3 → `~33.3%`; 2 of 3 → `~66.7%`; 1 of 14 → `~7.1%`). A
   rounded value ending in `.0` drops it (`~0%`, `~50%`).
4. Shares are not adjusted to add up to 100%: 1-1-1 shows `~33.3%` three times.
5. Results are listed in the order the options were created, whatever the votes.
6. Given at least one vote, the options with the highest vote count get 🥇, the next
   distinct count gets 🥈, the next gets 🥉 (ties share a medal and never skip one).
7. Options with at least one vote whose count ranks below bronze get 👏.
8. Options with 0 votes get 💀, never a medal or 👏.
9. Given votes A 40, B 40, C 7, D 7, E 6, F 0, then the results are exactly:
   A `40%` 🥇, B `40%` 🥇, C `7%` 🥈, D `7%` 🥈, E `6%` 🥉, F `0%` 💀,
   with a gold-tie comment for "A & B" and a silver-tie comment for "C & D", and no
   bronze-tie comment.
10. Given two or more options sharing a medal, then one comment per tied medal is shown
    under the list, in gold → silver → bronze order, naming the tied options in creation
    order joined as `A & B` or `A, B & C`:
    - 🥇 `{names}: gold! go tell your moms how proud they should be right now!`
    - 🥈 `{names}: silver, shared custody.`
    - 🥉 `{names}: bronze, buy one get one free.`
11. Given a poll with zero votes, then the message
    `🦗 Crickets… this poll is lonelier than a gym in February.` is shown above the list,
    every option shows `0%` 💀, there are no tie comments, and nothing raises (no division
    by zero).
12. `uv run python -m pytest -q` and `uv run python -m ruff check .` both pass, and every
    criterion above has a test in `tests/test_core.py` written before the code.

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Share needs rounding | `~` + one decimal, half-up (`~33.3%`) | Engineer's choice: honest estimate mark |
| Exact share | No `~`; whole numbers without `.0` (`50%`), one exact decimal kept (`12.5%`) | `~` only when we actually rounded |
| Shares don't add up to 100% | Leave them (99.9% is fine) | Each value is already marked approximate |
| Order of rows | Creation order, never re-sorted | Matches the vote buttons and the chart; emoji marks the rank |
| Ties | All tied options share the medal; next count gets the next medal ("no gaps") | Engineer's A–F example |
| Ranked 4th or lower with votes | 👏 | Engineer's choice: a vote still deserves applause |
| Option with 0 votes | `0%` 💀, even when other options have votes | Skull = nobody picked it |
| Zero votes in the whole poll | 🦗 message above the list; all rows `0%` 💀 | Engineer: show percentages; crickets for an empty room |
| Every option tied with votes (1-1-1) | All 🥇, one gold-tie comment | Follows the tie rule |
| Ties among 👏 or 💀 options | No comment | Nothing is being shared |
| Tiny share that rounds to zero (1 of 3000) | `~0%`, emoji still from the vote count | Follows the rounding rule; rank comes from votes, not the rounded share |
| Comment wording | Fixed text per medal, not random | Short and funny, and testable word for word |
| Where it shows | New list under the existing bar chart | Chart stays; out of scope to change it |

## Open questions

- None.

## Decisions

- No ADR: no decision here has a real architectural trade-off.

## Working agreement (from `CLAUDE.md`)

- Commands: `uv run python -m pytest -q`, `uv run python -m ruff check .`, app:
  `uv run python -m streamlit run app.py` (on this machine add
  `--python C:\Python314\python.exe` after `uv run`).
- Logic in `poll/core.py` as pure functions over plain data: no I/O, no Streamlit, no
  mutation. `app.py` stays thin. `poll/store.py` untouched.
- Tests first in `tests/test_core.py`; `tests/test_app.py` only if the wiring needs it.
- Always: both checks green before each commit. Ask first: new dependencies. Never: real
  data or secrets, work on `main`.

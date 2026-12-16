"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from poll import store
from poll.core import EMPTY_POLL_MESSAGE

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def poll_file(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DEFAULT_PATH", tmp_path / "poll.json")


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_create_a_poll_then_vote():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert app.subheader[0].value == "Lunch?"

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert store.load()["votes"] == {"Pizza": 0, "Sushi": 1}
    assert "1 votes so far" in app.caption[0].value


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None


def test_a_fresh_poll_shows_crickets_until_someone_votes():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert not app.exception
    assert EMPTY_POLL_MESSAGE in [m.value for m in app.markdown]
    assert "**Pizza**: 0% 💀" in [m.value for m in app.markdown]

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert not app.exception
    assert EMPTY_POLL_MESSAGE not in [m.value for m in app.markdown]
    assert "**Sushi**: 100% 🥇" in [m.value for m in app.markdown]


def create_pizza_sushi_poll():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()
    return app


def vote_for(app, option):
    app.radio[0].set_value(option)
    app.button[0].click().run()


def markdown_values(app):
    return [m.value for m in app.markdown]


def test_crickets_render_before_the_results_rows():
    lines = markdown_values(create_pizza_sushi_poll())

    assert lines.index(EMPTY_POLL_MESSAGE) < lines.index("**Pizza**: 0% 💀")


def test_tie_comment_renders_after_the_results_rows():
    app = create_pizza_sushi_poll()
    vote_for(app, "Pizza")
    vote_for(app, "Sushi")
    lines = markdown_values(app)

    comment = "_🥇 Pizza & Sushi: gold! go tell your moms how proud they should be right now!_"
    assert not app.exception
    assert lines.index(comment) > lines.index("**Sushi**: 50% 🥇")


def test_results_rows_keep_creation_order():
    app = create_pizza_sushi_poll()
    vote_for(app, "Sushi")
    lines = markdown_values(app)

    assert lines.index("**Pizza**: 0% 💀") < lines.index("**Sushi**: 100% 🥇")


def test_option_names_with_markdown_characters_show_literally():
    # Review R1.
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("a_b*\n[x](y)")
    app.button[0].click().run()
    vote_for(app, "a_b*")
    vote_for(app, "[x](y)")
    lines = markdown_values(app)

    assert not app.exception
    assert r"**a\_b\***: 50% 🥇" in lines
    comment = r"_🥇 a\_b\* & \[x\](y): gold! go tell your moms how proud they should be right now!_"
    assert comment in lines

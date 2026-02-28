from io import StringIO
from typing import Any

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from rich.console import Console, Group
from rich.syntax import Syntax
from rich.text import Text
from textual.app import App, ComposeResult
from textual.widgets import Static

from swe_arena.widgets.chat_history import TimelineEvent


def _make_app(renderable: Any, is_markdown: bool = False) -> App:
    class TestApp(App):
        def compose(self) -> ComposeResult:
            yield TimelineEvent(
                event_type="agent_message",
                renderable=renderable,
                is_markdown=is_markdown,
            )

    return TestApp()


@pytest.mark.parametrize(
    "is_markdown",
    [True, False],
)
@pytest.mark.parametrize(
    "text",
    [
        "flux_low_[K=-δ] = flux_high_{K-δ} = flux at between K-δ and K",
        'git [switch=--", "current_save"], ... ) if git 2.23+',
    ],
    ids=["regression_flux_delta", "regression_git_switch"],
)
async def test_edge_case_brackets(text: str, is_markdown: bool):
    app = _make_app(text, is_markdown=is_markdown)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert len(app.query(".timeline-content")) == 1


@pytest.mark.parametrize(
    "text",
    [
        "[green]✓ completed[/green]",
        "[red]✗ failed[/red]",
        "[yellow]• pending[/yellow]",
        "[bold red]Connection refused[/bold red]",
        "[dim italic]no output[/]",
    ],
    ids=["green_status", "red_status", "yellow_status", "bold_red_error", "dim_italic"],
)
async def test_valid_markup_renders_styled(text: str):
    app = _make_app(text, is_markdown=False)
    async with app.run_test() as pilot:
        await pilot.pause()
        results = app.query(".timeline-content")
        assert len(results) == 1
        rendered = results.first().render().plain
        # The color tags should be interpreted, not shown literally
        assert "[green]" not in rendered
        assert "[red]" not in rendered
        assert "[yellow]" not in rendered
        assert "[bold red]" not in rendered
        assert "[dim italic]" not in rendered


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("[bold]hello[/italic]", "[bold]hello[/italic]"),
        ("[/]stray closing tag", "[/]stray closing tag"),
        ("[red]open[/blue]mismatch", "[red]open[/blue]mismatch"),
        ("text[/green]orphan close", "text[/green]orphan close"),
        ("[bold][/italic]cross", "[bold][/italic]cross"),
        ("[link=http://x]click[/bold]", "[link=http://x]click[/bold]"),
        ("[dim][/]ok[/dim]extra close", "[dim][/]ok[/dim]extra close"),
        ("[/red]leading orphan close", "[/red]leading orphan close"),
        ("[bold]x[/]y[/bold]", "[bold]x[/]y[/bold]"),
        ("a[/underline]b", "a[/underline]b"),
    ],
    ids=[
        "mismatched_close",
        "stray_auto_close",
        "wrong_color_close",
        "orphan_close",
        "cross_tag_close",
        "link_with_wrong_close",
        "double_close",
        "leading_orphan_close",
        "reopen_after_auto_close",
        "close_without_open",
    ],
)
async def test_invalid_markdown_renders_plain(text: str, expected: str):
    """Invalid markup with is_markdown=True should fall back to plain Static."""
    app = _make_app(text, is_markdown=True)
    async with app.run_test() as pilot:
        await pilot.pause()
        results = app.query(".timeline-content")
        assert len(results) == 1
        rendered = results.first().render().plain
        assert rendered.strip() == expected


def _get_plain(widget: Static) -> str:
    """Extract plain text from a Static widget regardless of renderable type."""
    visual = widget.visual
    if hasattr(visual, "plain"):
        return visual.plain.strip()
    console = Console(file=StringIO(), force_terminal=False, no_color=True, width=200)
    console.print(visual._renderable, end="")
    return console.file.getvalue().strip()


@pytest.mark.parametrize(
    ("renderable", "expected"),
    [
        (
            Text("bold cyan file", style="bold cyan"),
            "bold cyan file",
        ),
        (
            Text("dim italic desc", style="dim italic"),
            "dim italic desc",
        ),
        (
            Syntax("print('hi')", "python", theme="github-dark", line_numbers=False),
            "print('hi')",
        ),
        (
            Syntax(
                "echo hello",
                "bash",
                theme="github-dark",
                line_numbers=False,
                word_wrap=True,
            ),
            "echo hello",
        ),
        (
            Group(
                Text("header\n", style="bold"),
                Syntax("x = 1", "python", theme="github-dark", line_numbers=False),
            ),
            "header\n\nx = 1",
        ),
        (
            Group(
                Text("── Remove ──", style="red dim"),
                Text("\n── Add ──", style="green dim"),
            ),
            "── Remove ──\n\n── Add ──",
        ),
    ],
    ids=[
        "text_bold_cyan",
        "text_dim_italic",
        "syntax_python",
        "syntax_bash",
        "group_text_and_syntax",
        "group_two_texts",
    ],
)
async def test_non_string_renderable(renderable: Any, expected: str):
    """Non-string renderables (Text, Syntax, Group) should render their content."""
    app = _make_app(renderable, is_markdown=False)
    async with app.run_test() as pilot:
        await pilot.pause()
        results = app.query(".timeline-content")
        assert len(results) == 1
        assert _get_plain(results.first()) == expected


_fragments = st.sampled_from(
    list("abcdefghijABCDEF0123456789 \t\n")
    + list("[]=/\\-_.,;:!?\"'(){}@#$%^&*+<>~`")
    + [
        "[bold]",
        "[/bold]",
        "[red]",
        "[/red]",
        "[green]",
        "[/green]",
        "[dim]",
        "[/]",
        "[italic]",
        "[/italic]",
        "[link=http://x]",
        "[/link]",
        "[K=-δ]",
        "[switch=--]",
        "[foo=bar]",
        "[/foo]",
    ]
)
_markup_text = st.lists(_fragments, min_size=0, max_size=60).map("".join)


@settings(
    max_examples=100,
    suppress_health_check=[HealthCheck.too_slow],
    deadline=None,
)
@given(text=_markup_text, is_markdown=st.booleans())
async def test_never_crashes(text: str, is_markdown: bool):
    app = _make_app(text, is_markdown=is_markdown)
    async with app.run_test() as pilot:
        await pilot.pause()

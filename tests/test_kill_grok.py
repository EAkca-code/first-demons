from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from textual.app import App, ComposeResult

from swe_arena.screens.main import MainScreen
from swe_arena.widgets.confirm_modal import ConfirmModal

CSS_PATH = Path(__file__).parent.parent / "src" / "swe_arena" / "styles.tcss"


def _make_app() -> App:
    class TestApp(App):
        CSS_PATH = None

        def __init__(self):
            super().__init__()
            self.docker_container_helpers: dict[str, Any] = {}
            self.session = None

        def compose(self) -> ComposeResult:
            yield from ()

        def on_mount(self) -> None:
            self.push_screen(MainScreen())

    app = TestApp()
    app.CSS_PATH = CSS_PATH
    return app


@patch("swe_arena.widgets.container_sidebar.list_containers", return_value=[])
async def test_kill_grok_no_process(mock_lc):
    """action_kill_grok with no running process shows error, doesn't crash."""
    app = _make_app()
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, MainScreen)
        assert screen._grok_process is None

        screen.action_kill_grok()
        await pilot.pause()

        assert not any(isinstance(s, ConfirmModal) for s in app.screen_stack)
        assert screen._grok_killed is False


@patch("swe_arena.widgets.container_sidebar.list_containers", return_value=[])
async def test_kill_grok_shows_confirm_modal(mock_lc):
    """action_kill_grok shows a confirmation modal before killing."""
    app = _make_app()
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, MainScreen)

        mock_process = MagicMock()
        screen._grok_process = mock_process

        screen.action_kill_grok()
        await pilot.pause()

        assert any(isinstance(s, ConfirmModal) for s in app.screen_stack)
        mock_process.kill.assert_not_called()
        assert screen._grok_killed is False


@patch("swe_arena.widgets.container_sidebar.list_containers", return_value=[])
async def test_kill_grok_confirm_yes(mock_lc):
    """Confirming the modal calls kill() and sets _grok_killed."""
    app = _make_app()
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, MainScreen)

        mock_process = MagicMock()
        screen._grok_process = mock_process

        screen.action_kill_grok()
        await pilot.pause()

        await pilot.press("y")
        await pilot.pause()

        mock_process.kill.assert_called_once()
        assert screen._grok_killed is True


@patch("swe_arena.widgets.container_sidebar.list_containers", return_value=[])
async def test_kill_grok_confirm_no(mock_lc):
    """Declining the modal does not kill the process."""
    app = _make_app()
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, MainScreen)

        mock_process = MagicMock()
        screen._grok_process = mock_process

        screen.action_kill_grok()
        await pilot.pause()

        await pilot.press("n")
        await pilot.pause()

        mock_process.kill.assert_not_called()
        assert screen._grok_killed is False


@patch("swe_arena.widgets.container_sidebar.list_containers", return_value=[])
async def test_kill_grok_confirm_escape(mock_lc):
    """Pressing escape dismisses the modal without killing."""
    app = _make_app()
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, MainScreen)

        mock_process = MagicMock()
        screen._grok_process = mock_process

        screen.action_kill_grok()
        await pilot.pause()

        await pilot.press("escape")
        await pilot.pause()

        mock_process.kill.assert_not_called()
        assert screen._grok_killed is False

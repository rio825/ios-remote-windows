from unittest.mock import patch

from windows.input_sim import press_key, release_key, move_mouse, click_mouse


def test_press_key_calls_pynput():
    with patch("windows.input_sim.keyboard") as kb:
        assert press_key(30) is True
        kb.press.assert_called_once()


def test_release_key_calls_pynput():
    with patch("windows.input_sim.keyboard") as kb:
        assert release_key(30) is True
        kb.release.assert_called_once()


def test_move_mouse_sets_position():
    with patch("windows.input_sim.mouse") as ms:
        assert move_mouse(100, 200) is True
        assert ms.position == (100, 200)


def test_click_mouse_calls_pynput():
    with patch("windows.input_sim.mouse") as ms:
        assert click_mouse("left") is True
        ms.click.assert_called_once()

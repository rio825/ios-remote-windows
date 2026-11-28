"""Simulate Windows keyboard and mouse input via pynput."""

from pynput.keyboard import Controller as KeyboardController, KeyCode
from pynput.mouse import Controller as MouseController, Button

keyboard = KeyboardController()
mouse = MouseController()


def press_key(vk: int) -> bool:
    """Press a virtual key by VK code."""
    keyboard.press(KeyCode(vk=vk))
    return True


def release_key(vk: int) -> bool:
    """Release a virtual key by VK code."""
    keyboard.release(KeyCode(vk=vk))
    return True


def move_mouse(x: int, y: int) -> bool:
    """Move the mouse cursor to absolute screen coordinates."""
    mouse.position = (x, y)
    return True


def click_mouse(button: str) -> bool:
    """Click a mouse button: 'left', 'right', or 'middle'."""
    btn = {"left": Button.left, "right": Button.right, "middle": Button.middle}[button]
    mouse.click(btn)
    return True

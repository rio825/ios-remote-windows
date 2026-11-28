"""Safety layer: tracks pressed keys and provides panic stop."""

__all__ = ["SafetyLayer", "panic"]


class SafetyLayer:
    """Tracks currently-pressed keys so panic can release them all."""

    def __init__(self) -> None:
        self.pressed: set[int] = set()
        self.panic_flag: bool = False

    def track_pressed(self, vk: int) -> None:
        """Record that key ``vk`` is currently pressed."""
        self.pressed.add(vk)

    def track_released(self, vk: int) -> None:
        """Record that key ``vk`` has been released."""
        self.pressed.discard(vk)

    def release_all_keys(self) -> None:
        """Clear the pressed-keys tracker (logical release of all keys)."""
        self.pressed.clear()

    def is_blocked(self) -> bool:
        """Return True when panic flag is set and new commands should be dropped."""
        return self.panic_flag

    def reset(self) -> None:
        """Clear panic flag so new commands are accepted again."""
        self.panic_flag = False


def panic(safety: SafetyLayer) -> None:
    """Release all tracked keys and set the panic flag."""
    safety.release_all_keys()
    safety.panic_flag = True

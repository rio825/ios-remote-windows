"""JSON protocol parser for iOS remote controller commands."""

import json


class ProtocolError(Exception):
    """Raised when a received command cannot be parsed."""


def parse_command(data: bytes) -> dict:
    """Parse raw bytes from TCP into a command dict.

    Expected JSON shapes:
        {"type": "key", "vk": int, "action": "down" | "up"}
        {"type": "mouse", "x": int, "y": int, "action": "move"}
        {"type": "mouse", "button": str, "action": "click"}

    Raises:
        ProtocolError: if payload is not valid JSON or missing required keys.
    """
    try:
        payload = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProtocolError(f"invalid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ProtocolError("command must be a JSON object")

    command_type = payload.get("type")
    if command_type == "key":
        vk = payload.get("vk")
        action = payload.get("action")
        if not isinstance(vk, int) or action not in ("down", "up"):
            raise ProtocolError("key command requires int vk and action 'down' or 'up'")
        return {"type": "key", "vk": vk, "action": action}

    if command_type == "mouse":
        action = payload.get("action")
        if action == "move":
            x = payload.get("x")
            y = payload.get("y")
            if not isinstance(x, int) or not isinstance(y, int):
                raise ProtocolError("mouse move requires int x and int y")
            return {"type": "mouse", "x": x, "y": y, "action": "move"}
        if action == "click":
            button = payload.get("button")
            if button not in ("left", "right", "middle"):
                raise ProtocolError("mouse click requires button 'left', 'right' or 'middle'")
            return {"type": "mouse", "button": button, "action": "click"}
        raise ProtocolError("mouse command requires action 'move' or 'click'")

    raise ProtocolError(f"unknown command type: {command_type!r}")

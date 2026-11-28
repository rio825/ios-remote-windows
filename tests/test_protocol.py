from windows.protocol import parse_command, ProtocolError


def test_key_down_command():
    result = parse_command(b'{"type":"key","vk":30,"action":"down"}')
    assert result == {"type": "key", "vk": 30, "action": "down"}


def test_mouse_move_command():
    result = parse_command(b'{"type":"mouse","x":100,"y":200,"action":"move"}')
    assert result == {"type": "mouse", "x": 100, "y": 200, "action": "move"}


def test_invalid_json_raises():
    try:
        parse_command(b'not json')
        assert False, "should have raised"
    except ProtocolError:
        pass

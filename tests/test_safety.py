from windows.safety import SafetyLayer, panic


def test_release_all_keys_releases_tracked():
    safety = SafetyLayer()
    safety.track_pressed(30)
    safety.track_pressed(40)
    assert safety.pressed == {30, 40}

    safety.release_all_keys()
    assert safety.pressed == set()


def test_panic_stop_clears_and_raises_flag():
    safety = SafetyLayer()
    safety.track_pressed(30)
    safety.track_pressed(40)

    panic(safety)

    assert safety.pressed == set()
    assert safety.panic_flag is True


def test_panic_blocks_new_commands():
    safety = SafetyLayer()
    safety.track_pressed(30)
    panic(safety)

    assert safety.pressed == set()
    safety.track_pressed(50)
    assert safety.pressed == {50}

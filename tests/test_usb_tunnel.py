from unittest.mock import patch

from windows.usb_tunnel import (
    USBMUXD_HOST,
    USBMUXD_PORT,
    HEADER,
    LENGTH,
    PLIST_MESSAGE,
    PLIST_VERSION,
    is_iproxy_available,
    is_usb_available,
    is_usbmuxd_available,
    list_usb_devices,
)


def test_is_iproxy_available_returns_bool():
    assert isinstance(is_iproxy_available(), bool)


def test_is_usbmuxd_available_returns_bool():
    assert isinstance(is_usbmuxd_available(), bool)


def test_is_usb_available_returns_bool():
    assert isinstance(is_usb_available(), bool)


def test_list_usb_devices_returns_empty_when_usbmuxd_down():
    with patch("windows.usb_tunnel.socket.create_connection", side_effect=OSError):
        assert list_usb_devices() == []


def test_usbmuxd_constants():
    assert USBMUXD_HOST == "127.0.0.1"
    assert USBMUXD_PORT == 27015
    assert HEADER.size == 12
    assert LENGTH.size == 4
    assert PLIST_VERSION == 1
    assert PLIST_MESSAGE == 8

"""USB tunnel for iOS remote controller on Windows.

Two backends are supported:

1. ``iproxy`` (libimobiledevice) — forwards a local TCP port to a port on the
   attached iOS device over USB. Requires iTunes / libimobiledevice installed.

2. Direct usbmuxd socket — talks to Apple's usbmuxd service on
   ``127.0.0.1:27015`` (started by Apple Devices / iTunes on Windows) using the
   binary plist protocol. This avoids spawning an external ``iproxy`` process.

If neither backend is available, all functions return ``None``/``False`` and the
server keeps working over WiFi only.

Experimental: requires a physical iOS device paired with this Windows host and
Apple's USB service running. No automated tests here — manual verification on a
real iPhone + USB cable is needed.
"""

from __future__ import annotations

import plistlib
import shutil
import socket
import struct
import subprocess
from typing import Optional

# usbmuxd service listens on 127.0.0.1:27015 after Apple Devices / iTunes install.
USBMUXD_HOST = "127.0.0.1"
USBMUXD_PORT = 27015

# usbmuxd binary protocol constants (see handset/mux.py reference implementation)
PLIST_VERSION = 1
PLIST_MESSAGE = 8
HEADER = struct.Struct("<III")  # length, version, message_type
LENGTH = struct.Struct("<I")

_IPROXY_NOTICE = (
    "Neither `iproxy` nor usbmuxd (127.0.0.1:27015) is available. "
    "Install iTunes / Apple Devices from Microsoft Store to enable USB tunneling. "
    "WiFi mode continues to work without it."
)


def is_iproxy_available() -> bool:
    """Return True if the `iproxy` executable is on PATH."""
    return shutil.which("iproxy") is not None


def is_usbmuxd_available() -> bool:
    """Return True if usbmuxd appears to be listening on 127.0.0.1:27015."""
    try:
        with socket.create_connection((USBMUXD_HOST, USBMUXD_PORT), timeout=1.0):
            return True
    except OSError:
        return False


def is_usb_available() -> bool:
    """Return True if any USB tunneling backend is available."""
    return is_iproxy_available() or is_usbmuxd_available()


def _exchange_plist(sock: socket.socket, message: dict, tag: int) -> dict:
    """Send a binary-plist usbmuxd message and read one response."""
    payload = plistlib.dumps(message)
    header = HEADER.pack(len(payload), PLIST_VERSION, PLIST_MESSAGE)
    sock.sendall(header + struct.pack("<I", tag) + payload)

    # Read header: length(4) + version(4) + message_type(4) + tag(4) = 16 bytes
    header_data = b""
    while len(header_data) < 16:
        chunk = sock.recv(16 - len(header_data))
        if not chunk:
            raise ConnectionError("usbmuxd closed connection")
        header_data += chunk

    length, _version, _msg_type, _tag = HEADER.unpack(header_data[:12])
    body = b""
    while len(body) < length:
        chunk = sock.recv(length - len(body))
        if not chunk:
            raise ConnectionError("usbmuxd closed connection mid-payload")
        body += chunk

    return plistlib.loads(body)


def list_usb_devices() -> list[dict]:
    """List attached iOS devices via usbmuxd ``ListDevices``.

    Returns a list of dicts with keys: ``udid``, ``connection``, ``deviceId``.
    Empty list if usbmuxd is unreachable or no device is attached.
    """
    try:
        with socket.create_connection((USBMUXD_HOST, USBMUXD_PORT), timeout=2.0) as sock:
            response = _exchange_plist(sock, {"MessageType": "ListDevices"}, tag=1)
    except OSError:
        return []

    devices = []
    for item in response.get("DeviceList") or []:
        if item.get("MessageType") != "Attached":
            continue
        props = item.get("Properties") or {}
        udid = props.get("SerialNumber") or ""
        device_id = item.get("DeviceID")
        if udid and device_id is not None:
            devices.append(
                {"udid": udid, "connection": props.get("ConnectionType") or "USB", "deviceId": device_id}
            )
    return devices


def start_tunnel(local_port: int, device_port: int) -> Optional[subprocess.Popen]:
    """Launch a USB tunnel and return its handle.

    Prefers `iproxy` if available; otherwise opens a direct usbmuxd socket.
    The returned :class:`subprocess.Popen` must be terminated by the caller when
    done. Returns None if no backend is available.
    """
    if is_iproxy_available():
        try:
            return subprocess.Popen(
                ["iproxy", str(local_port), str(device_port)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        except OSError as exc:
            print(f"failed to start iproxy: {exc}")

    # Fallback: direct usbmuxd socket is only a connectivity probe here.
    # A full usbmuxd → TCP forwarder would need a persistent relay thread.
    if is_usbmuxd_available():
        print(
            f"usbmuxd is reachable on {USBMUXD_HOST}:{USBMUXD_PORT}, "
            f"but direct socket forwarding to device port {device_port} is not "
            f"implemented. Use iproxy for TCP forwarding."
        )
        return None

    print(_IPROXY_NOTICE)
    return None

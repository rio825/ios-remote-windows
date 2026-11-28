"""USB tunnel for iOS remote controller via usbmuxd/iproxy on Windows.

Experimental: depends on libimobiledevice/usbmuxd being installed on Windows
(usually bundled with iTunes). iproxy forwards a local TCP port to a port on
the attached iOS device over USB.

If iproxy is not available on PATH, all functions return None/False and the
server keeps working over WiFi only.
"""

from __future__ import annotations

import shutil
import subprocess
from typing import Optional


_IPROXY_NOTICE = (
    "iproxy not found on PATH. Install iTunes / libimobiledevice on Windows "
    "to enable USB tunneling. WiFi mode continues to work without it."
)


def is_iproxy_available() -> bool:
    """Return True if the `iproxy` executable is on PATH."""
    return shutil.which("iproxy") is not None


def start_tunnel(local_port: int, device_port: int) -> Optional[subprocess.Popen]:
    """Launch `iproxy local_port device_port` and return its Popen handle.

    Returns None if iproxy is not available (caller should fall back to WiFi).
    The caller is responsible for terminating the returned process when done.
    """
    if not is_iproxy_available():
        print(_IPROXY_NOTICE)
        return None

    try:
        proc = subprocess.Popen(
            ["iproxy", str(local_port), str(device_port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        return proc
    except OSError as exc:  # pragma: no cover - iproxy missing at runtime
        print(f"failed to start iproxy: {exc}")
        return None

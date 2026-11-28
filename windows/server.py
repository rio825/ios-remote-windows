"""TCP server that receives JSON commands from iOS and simulates input on Windows."""

import asyncio
import logging

from windows.config import HOST, PORT
from windows.protocol import parse_command, ProtocolError
from windows import input_sim
from windows.safety import SafetyLayer, panic

logger = logging.getLogger(__name__)

safety = SafetyLayer()


def _dispatch(command: dict) -> None:
    """Map a parsed command to a pynput input call."""
    ctype = command.get("type")
    if ctype == "key":
        vk = command["vk"]
        action = command["action"]
        if action == "down":
            input_sim.press_key(vk)
        else:
            input_sim.release_key(vk)
    elif ctype == "mouse":
        action = command["action"]
        if action == "move":
            input_sim.move_mouse(command["x"], command["y"])
        elif action == "click":
            input_sim.click_mouse(command["button"])


class ClientHandler:
    """Handles one TCP client connection."""

    @staticmethod
    async def handle(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        addr = writer.get_extra_info("peername")
        logger.info("Client connected: %s", addr)
        try:
            while True:
                line = await reader.readline()
                if not line:
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    command = parse_command(line)
                except ProtocolError as exc:
                    writer.write(f"ERR {exc}\n".encode())
                    await writer.drain()
                    continue
                try:
                    if safety.is_blocked():
                        writer.write(b"ERR panic active\n")
                        await writer.drain()
                        continue
                    _dispatch(command)
                    writer.write(b"OK\n")
                except Exception as exc:  # noqa: BLE001 — report error to client
                    logger.exception("command failed")
                    writer.write(f"ERR {exc}\n".encode())
                await writer.drain()
        except (ConnectionResetError, BrokenPipeError):
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:  # noqa: BLE001
                pass
            logger.info("Client disconnected: %s", addr)


async def main() -> None:
    server = await asyncio.start_server(ClientHandler.handle, HOST, PORT)
    addr = server.sockets[0].getsockname()
    logger.info("Serving on %s:%s", addr[0], addr[1])
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    asyncio.run(main())

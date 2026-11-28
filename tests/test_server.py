import asyncio
import json

from windows.server import ClientHandler, main


async def test_server_acks_key_command():
    server = await asyncio.start_server(ClientHandler.handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(b'{"type":"key","vk":30,"action":"down"}\n')
    await writer.drain()

    response = await asyncio.wait_for(reader.readline(), timeout=2)
    assert response == b"OK\n"

    writer.close()
    await writer.wait_closed()
    server.close()
    await server.wait_closed()


async def test_server_blocks_command_when_panic_active():
    from windows.server import safety
    from windows.safety import panic

    server = await asyncio.start_server(ClientHandler.handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    panic(safety)

    writer.write(b'{"type":"key","vk":30,"action":"down"}\n')
    await writer.drain()

    response = await asyncio.wait_for(reader.readline(), timeout=2)
    assert response == b"ERR panic active\n"

    writer.close()
    await writer.wait_closed()
    server.close()
    await server.wait_closed()

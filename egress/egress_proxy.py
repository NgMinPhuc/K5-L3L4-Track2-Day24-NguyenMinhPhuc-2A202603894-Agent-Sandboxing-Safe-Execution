"""Egress proxy tối giản: chỉ cho CONNECT tới host trong allowlist. Đây là PEP, chạy NGOÀI sandbox."""
import asyncio, fnmatch, json, sys, time

ALLOW = ["api.logix.local", "*.logix.local"]
DENY = ["upload.logix.local"]                                  # deny được xét trước allow

def allowed(host: str) -> bool:
    if any(fnmatch.fnmatch(host, p) for p in DENY):
        return False
    return any(fnmatch.fnmatch(host, p) for p in ALLOW)        # không khớp gì → chặn

async def pipe(src, dst):
    try:
        while data := await src.read(65536):
            dst.write(data)
            await dst.drain()
    finally:
        dst.close()

async def handle(reader, writer):
    method, target, *_ = (await reader.readline()).decode(errors="replace").split() + ["", ""]
    while (await reader.readline()) not in (b"\r\n", b""):      # bỏ qua header
        pass
    host, _, port = target.rpartition(":")
    ok = method == "CONNECT" and port.isdigit() and allowed(host.lower())
    print(json.dumps({"ts": time.time(), "host": host, "allow": ok}), flush=True)   # log = bằng chứng
    if not ok:
        writer.write(b"HTTP/1.1 403 Forbidden\r\n\r\n")
        return writer.close()
    up_reader, up_writer = await asyncio.open_connection(host, int(port))
    writer.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
    await asyncio.gather(pipe(reader, up_writer), pipe(up_reader, writer))

async def main(port: int):
    server = await asyncio.start_server(handle, "127.0.0.1", port)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 3128))

"""One-request-per-connection preview of JSON and binary responses."""
import json
import socket
import socketserver
import struct
from pathlib import Path

CHART = Path(__file__).with_name("population.png")
HEADER = struct.Struct("!BI")  # status byte, unsigned payload length


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(3)
        command = self.rfile.readline(64)
        status = 0
        if command == b"CHART\n":
            data = CHART.read_bytes()
        elif command == b"INFO\n":
            data = json.dumps({"type": "image/png", "bytes": CHART.stat().st_size}).encode()
        else:
            status, data = 1, b"Expected INFO or CHART"
        self.wfile.write(HEADER.pack(status, len(data)) + data)


def request(address, command):
    with socket.create_connection(address, timeout=3) as conn, conn.makefile("rb") as stream:
        conn.sendall(command.encode("ascii") + b"\n")
        header = stream.read(HEADER.size)
        if len(header) != HEADER.size:
            raise EOFError("Incomplete response header")
        status, length = HEADER.unpack(header)
        if length > 4_000_000:
            raise ValueError("Response exceeds preview limit")
        data = stream.read(length)
        if len(data) != length:
            raise EOFError("Incomplete payload")
        if status:
            raise ValueError(data.decode())
        return data


if __name__ == "__main__":
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler) as server:
        from threading import Thread
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            print(request(server.server_address, "INFO").decode())
            image = request(server.server_address, "CHART")
            if image != CHART.read_bytes():
                raise RuntimeError("Image changed in transit")
            print("Received an identical PNG over TCP")
        finally:
            server.shutdown()
            worker.join()

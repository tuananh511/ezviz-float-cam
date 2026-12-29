"""Camera giả: chỉ trả lời câu hỏi đầu tiên của RTSP, đủ để thử phần An toàn.

Không phát hình. Ghi lại mọi yêu cầu nhận được để test kiểm tra ứng dụng đã nói gì.
"""

import socketserver
import threading

ANSWERS = {
    "open": "200 OK\r\nContent-Type: application/sdp\r\nContent-Length: 0",
    "digest": '401 Unauthorized\r\nWWW-Authenticate: Digest realm="IPCAM", nonce="0"\r\n'
              'WWW-Authenticate: Basic realm="IPCAM"',
    "basic": '401 Unauthorized\r\nWWW-Authenticate: Basic realm="IPCAM"',
    "missing": "404 Not Found",
}


class FakeCamera:
    def __init__(self, mode: str = "digest"):
        self.mode = mode
        self.requests: list[str] = []
        camera = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                lines = []
                while (line := self.rfile.readline()).strip():
                    lines.append(line.decode("latin-1"))
                camera.requests.append("".join(lines))
                if camera.mode == "garbage":
                    self.wfile.write(b"SSH-2.0-khong-phai-camera\r\n\r\n")
                elif camera.mode != "silent":
                    self.wfile.write(f"RTSP/1.0 {ANSWERS[camera.mode]}\r\n\r\n".encode())

        self._server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
        self.port = self._server.server_address[1]
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()

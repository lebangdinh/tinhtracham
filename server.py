#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Máy chủ cục bộ cho Tính Trả Chậm ICT.

Vì sao cần file này: trình duyệt mở index.html trực tiếp (file://) hoặc
trên GitHub Pages KHÔNG được phép tự chạy sync.py trên máy shop. Chạy
server.py (bấm đúp chay-may-chu.bat) thì tool mở ở http://127.0.0.1:8765
và nút "Đồng bộ dữ liệu" trên trang gọi được sync.py thật, xem tiến độ
ngay trên trang.

Chỉ dùng thư viện chuẩn Python. Máy chủ chỉ nghe ở 127.0.0.1 (máy này),
không mở ra mạng ngoài, không cần đăng nhập.
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from giu_may_thuc import GiuMayThuc

HERE = Path(__file__).resolve().parent
DEFAULT_PORT = 8765
# Chỉ phục vụ đúng các file tool cần; không lộ device-id.txt hay file khác.
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/data.js": ("data.js", "text/javascript; charset=utf-8"),
    "/data.json": ("data.json", "application/json; charset=utf-8"),
    "/data-web.json": ("data-web.json", "application/json; charset=utf-8"),
    "/sw.js": ("sw.js", "text/javascript; charset=utf-8"),
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json; charset=utf-8"),
    "/icon-192.png": ("icon-192.png", "image/png"),
    "/icon-512.png": ("icon-512.png", "image/png"),
    "/thay-doi-gan-nhat.md": ("thay-doi-gan-nhat.md", "text/markdown; charset=utf-8"),
}
SYNC_CMD = [sys.executable, str(HERE / "sync.py")]


class SyncState:
    """Trạng thái lần đồng bộ gần nhất (chạy nền, giữ log để trang xem)."""

    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.started_at = None
        self.finished_at = None
        self.exit_code = None
        self.log = deque(maxlen=300)

    def snapshot(self):
        with self.lock:
            return {
                "ok": True,
                "running": self.running,
                "startedAt": self.started_at,
                "finishedAt": self.finished_at,
                "exitCode": self.exit_code,
                "log": list(self.log),
            }

    def start(self):
        with self.lock:
            if self.running:
                return False
            self.running = True
            self.started_at = time.time()
            self.finished_at = None
            self.exit_code = None
            self.log.clear()
            self.log.append("Đang khởi động đồng bộ…")
        threading.Thread(target=self._run, daemon=True).start()
        return True

    def _append(self, line):
        line = line.rstrip("\r\n")
        if line.strip():
            with self.lock:
                self.log.append(line)

    def _run(self):
        env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
        try:
            # Giữ máy luôn thức trong lúc đồng bộ: không tự ngủ/tắt
            # màn hình làm dừng quét giữa chừng (anh dặn 01/01/2027).
            with GiuMayThuc() as giu:
                if giu.ok:
                    self._append("Đã bật giữ máy thức trong lúc đồng bộ.")
                proc = subprocess.Popen(
                    SYNC_CMD, cwd=str(HERE), env=env,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace", bufsize=1,
                )
                for line in proc.stdout:
                    self._append(line)
                code = proc.wait()
        except Exception as e:  # không khởi động được sync.py
            self._append(f"Lỗi khởi động đồng bộ: {e}")
            code = 1
        with self.lock:
            self.running = False
            self.finished_at = time.time()
            self.exit_code = code
            self.log.append(
                "Đồng bộ xong." if code == 0
                else f"Đồng bộ kết thúc với lỗi (mã {code}). Dữ liệu cũ vẫn được giữ."
            )


STATE = SyncState()


class Handler(BaseHTTPRequestHandler):
    server_version = "ToolTraGop/1.0"

    def log_message(self, *args):  # giữ cửa sổ đen gọn, không in mỗi request
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            self._send_json(STATE.snapshot())
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        entry = STATIC_FILES.get(path)
        if not entry:
            self._send_json({"ok": False, "error": "Không có trang này."}, 404)
            return
        name, ctype = entry
        file_path = HERE / name
        if not file_path.is_file():
            self._send_json(
                {"ok": False, "error": f"Chưa có {name} trong thư mục tool."}, 404)
            return
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        # Luôn lấy bản mới nhất: đồng bộ xong tải lại là thấy dữ liệu mới.
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/sync":
            self._send_json({"ok": False, "error": "Không có thao tác này."}, 404)
            return
        # Chặn trang web lạ gọi trộm: bắt buộc header riêng của tool và
        # Origin (nếu có) phải là chính máy chủ cục bộ này.
        origin = self.headers.get("Origin", "")
        port = self.server.server_address[1]
        allowed = {f"http://127.0.0.1:{port}", f"http://localhost:{port}"}
        if self.headers.get("X-Tool-Sync") != "1" or (origin and origin not in allowed):
            self._send_json(
                {"ok": False, "error": "Yêu cầu đồng bộ không hợp lệ."}, 403)
            return
        if not STATE.start():
            self._send_json(
                {"ok": False, "error": "Đang đồng bộ rồi, anh chờ lần này xong nhé.",
                 **STATE.snapshot()}, 409)
            return
        self._send_json(STATE.snapshot(), 202)


def make_server(port=DEFAULT_PORT):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    ap = argparse.ArgumentParser(description="Máy chủ cục bộ cho Tính Trả Chậm ICT")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--no-open", action="store_true",
                    help="không tự mở trình duyệt")
    args = ap.parse_args()
    try:
        httpd = make_server(args.port)
    except OSError as e:
        print(f"Không mở được cổng {args.port} ({e}).")
        print("Có thể máy chủ tool đang chạy sẵn rồi — anh mở trình duyệt vào "
              f"http://127.0.0.1:{args.port} để dùng, hoặc đóng cửa sổ máy chủ cũ rồi chạy lại.")
        return 1
    url = f"http://127.0.0.1:{args.port}/"
    print("=" * 56)
    print(" Tính Trả Chậm ICT — máy chủ cục bộ đang chạy")
    print(f" Mở tool tại: {url}")
    print(" Bấm nút 'Đồng bộ dữ liệu' trên trang để quét dữ liệu mới.")
    print(" Giữ cửa sổ này mở khi dùng tool. Đóng cửa sổ = tắt máy chủ.")
    print("=" * 56)
    if not args.no_open:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã tắt máy chủ cục bộ.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

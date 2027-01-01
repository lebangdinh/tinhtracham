#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Giữ máy Windows luôn thức trong lúc đồng bộ Tính Trả Chậm ICT.

Anh dặn 01/01/2027 17:08: cho anh cái tool bấm vào cho máy luôn thức,
để máy không dùng thì tự tắt màn hình/ngủ làm dừng đồng bộ.

Cách hoạt động (Windows, không cần quyền admin, không đổi cài đặt
nguồn của máy): gọi SetThreadExecutionState với ES_CONTINUOUS +
ES_SYSTEM_REQUIRED + ES_DISPLAY_REQUIRED — Windows sẽ không tự ngủ
và không tự tắt màn hình chừng nào tiến trình này còn chạy. Đóng
cửa sổ/bấm Enter là trả máy về chế độ ngủ/tắt màn hình như cũ.
Không chặn được việc anh tự bấm Sleep/Lock, gập máy, hết pin hay
chính sách quản trị của máy ép ngủ.

Dùng 3 cách:
- Bấm đúp giu-may-luon-thuc.bat: giữ thức tới khi bấm Enter/đóng
  cửa sổ đó.
- chay-dong-bo.bat và dong-bo-tu-dong.bat tự bật giữ thức kèm theo
  trong lúc đồng bộ, đồng bộ xong tự tắt (file tín hiệu --stop-file,
  tối đa --max-hours giờ để không giữ thức quên tắt).
- server.py dùng GiuMayThuc() quanh lần đồng bộ bấm từ trang web.
"""
import argparse
import ctypes
import sys
import threading
import time
from pathlib import Path

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002
_GIU_THUC = ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED


def _set_execution_state(flags):
    """Gọi SetThreadExecutionState; trả True nếu Windows nhận lệnh."""
    if sys.platform != "win32":
        return False
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.SetThreadExecutionState.argtypes = [ctypes.c_uint32]
        kernel32.SetThreadExecutionState.restype = ctypes.c_uint32
        return kernel32.SetThreadExecutionState(flags) != 0
    except Exception:
        return False


class GiuMayThuc:
    """Context manager giữ máy thức; dùng: with GiuMayThuc(): ...

    SetThreadExecutionState gắn theo luồng gọi, nên một luồng riêng
    giữ trạng thái và nhắc lại mỗi 30 giây cho chắc; thoát context
    là luồng đó tự xóa trạng thái, máy ngủ/tắt màn hình như cũ.
    Trên máy không phải Windows thì không làm gì (ok=False).
    """

    def __init__(self):
        self.ok = False
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._thread = None

    def _run(self):
        self.ok = _set_execution_state(_GIU_THUC)
        self._ready.set()
        try:
            while not self._stop.wait(30):
                _set_execution_state(_GIU_THUC)
        finally:
            if self.ok:
                _set_execution_state(ES_CONTINUOUS)

    def __enter__(self):
        self._thread = threading.Thread(
            target=self._run, name="giu-may-thuc", daemon=True)
        self._thread.start()
        self._ready.wait(5)
        return self

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Giữ máy Windows luôn thức (không tự ngủ/tắt màn hình)")
    ap.add_argument("--stop-file", default="",
                    help="file tín hiệu: file này xuất hiện thì tự tắt giữ thức "
                         "(chay-dong-bo.bat/dong-bo-tu-dong.bat dùng)")
    ap.add_argument("--max-hours", type=float, default=12.0,
                    help="giữ thức tối đa bao nhiêu giờ rồi tự tắt (mặc định 12)")
    ap.add_argument("--quiet", action="store_true",
                    help="không in hướng dẫn (chạy kèm đồng bộ)")
    a = ap.parse_args(argv)
    han = time.monotonic() + max(0.01, a.max_hours) * 3600
    with GiuMayThuc() as giu:
        if not a.quiet:
            if giu.ok:
                print("ĐÃ BẬT GIỮ MÁY LUÔN THỨC: máy sẽ không tự ngủ, "
                      "không tự tắt màn hình.")
                print("Cứ để cửa sổ này mở trong lúc đồng bộ. "
                      "Đồng bộ xong, bấm Enter ở đây (hoặc đóng cửa sổ) "
                      "là máy trở lại bình thường.")
            else:
                print("Máy này không phải Windows (hoặc Windows từ chối) "
                      "nên không bật được giữ thức.")
        if a.stop_file:
            stop = Path(a.stop_file)
            while time.monotonic() < han:
                if stop.exists():
                    break
                time.sleep(2)
            try:
                stop.unlink()
            except OSError:
                pass
        elif giu.ok:
            try:
                input()
            except (EOFError, KeyboardInterrupt):
                pass
    if not a.quiet and giu.ok:
        print("Đã tắt giữ thức: máy lại tự ngủ/tắt màn hình như cũ.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

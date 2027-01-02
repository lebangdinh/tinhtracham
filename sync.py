#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Đồng bộ giá/khuyến mại, tồn kho Đà Nẵng và data trả góp toàn quốc (toàn bộ sản phẩm chính trên web) từ API công khai của
topzone.vn và thegioididong.com cho tool tính trả góp.
Điện Máy Xanh (dienmayxanh.com) tạm bỏ khỏi phạm vi đồng bộ/hiển thị
từ 01/01/2027 theo anh chốt để đồng bộ nhanh hơn; cấu hình DMX vẫn
được giữ trong SITES để sau bật lại được.

Tham khảo cấu trúc endpoint từ repo công khai dohung712/giaweb
(scrape.py) của bạn anh Lê Bàng Dinh; code này viết riêng cho tool trả góp.
Chỉ dùng thư viện chuẩn Python, không cần cài thêm gì.
Chạy trên máy ở Việt Nam (máy chủ nước ngoài/GitHub thường bị web chặn).

Cách dùng:
  python sync.py                 # quét TopZone + TGDD, ghi data.json + bản web rút gọn
  python sync.py --limit 2       # thử nhanh: 2 danh mục đầu mỗi web đang bật
  python sync.py --only tz       # chỉ TopZone (tz|tgdd; DMX đang tạm bỏ)
"""
import argparse, concurrent.futures, gzip, html, http.client, json, os, re, sys, threading, time, unicodedata, urllib.request, urllib.parse, urllib.error, uuid, zlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
VN = timezone(timedelta(hours=7))
PROVINCE = int(os.environ.get("PROVINCE_ID", "1020"))  # 1020 = Đà Nẵng
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# Chỉ quét SẢN PHẨM CHÍNH cho nhanh (anh yêu cầu 31/12/2026):
# GIỮ: TopZone iPhone/iPad/Mac/iMac/Apple Watch; TGDD điện thoại, laptop,
#   máy tính bảng, đồng hồ thông minh.
# TẠM BỎ toàn bộ Điện Máy Xanh từ 01/01/2027 theo anh chốt để đồng bộ
#   nhanh hơn. Cấu hình DMX bên dưới (tivi, tủ lạnh, máy giặt, máy lạnh,
#   máy sấy, máy lọc nước, máy nước nóng, tủ đông, robot hút bụi) chỉ
#   giữ lại để sau bật lại được, không nằm trong ENABLED_SITES.
# BỎ theo anh chốt 31/12/2026: PC máy in, màn hình máy tính, máy lọc
#   không khí, nồi cơm điện, bếp điện. Ngoài ra vẫn bỏ phụ kiện, ốp lưng,
#   sạc/cáp, tai nghe, loa, âm thanh, AirTag, đồng hồ thường,
#   chuột/bàn phím/thẻ nhớ/USB, camera, quạt, gia dụng nhỏ và các danh mục
#   trùng (điện thoại/laptop/đồng hồ trên DMX).
# Data trả góp vẫn lấy cho toàn bộ sản phẩm chính trên web (toàn quốc),
# không chỉ tồn kho Đà Nẵng.
# Apple ưu tiên TopZone nên quét tz trước, trùng mã thì giữ bản TopZone.
SITES = {
    "tz":   {"api": "https://api.topzone.vn/gw/bus-topzone-tmdt/api",
             "web": "https://www.topzone.vn", "source": "topzone.vn",
             "cart": "https://api.topzone.vn/gw/bus-cart-topzone/api", "siteId": "16", "os": "WebTZ",
             "cats": ["iphone", "ipad", "mac", "mac-apple", "imac", "apple-watch" ]},
    "tgdd": {"api": "https://api.thegioididong.com/gw/bus-tgdd-tmdt/api",
             "web": "https://www.thegioididong.com", "source": "thegioididong.com",
             "cart": "https://api.thegioididong.com/gw/bus-cart-tgdd/api", "siteId": "1", "os": "WebTGDD",
             "cats": ["dtdd", "laptop", "may-tinh-bang", "dong-ho-thong-minh" ]},
    "dmx":  {"api": "https://api.dienmayxanh.com/gw/bus-dmx-tmdt/api",
             "web": "https://www.dienmayxanh.com", "source": "dienmayxanh.com",
             "cart": "https://api.dienmayxanh.com/gw/bus-cart-dmx/api", "siteId": "2", "os": "WebDMX",
             "cats": ["tivi", "tu-lanh", "may-giat", "may-lanh", "may-say-quan-ao",
                      "may-loc-nuoc", "may-nuoc-nong", "tu-dong", "robot-hut-bui" ]},
}
# Phạm vi đang chạy thật. Muốn bật lại Điện Máy Xanh sau này: thêm
# "dmx" vào ENABLED_SITES (và bỏ khỏi DISABLED_SITES), đồng thời gỡ
# bộ lọc dienmayxanh.com trong index.html/webdata.py.
ENABLED_SITES = ("tz", "tgdd")
DISABLED_SITES = ("dmx",)
ENABLED_SOURCES = tuple(SITES[s]["source"] for s in ENABLED_SITES)
# Chỉ giữ sản phẩm CÓ ÍT NHẤT 1 GÓI 0% LÃI SUẤT và bỏ mọi gói có lãi
# khỏi dữ liệu ghi ra (anh chốt 01/01/2027 11:13, thay phạm vi 11:09
# chỉ giữ sản phẩm có gói). Cách an toàn: vẫn kiểm tra tươi gói cho
# toàn bộ sản phẩm chính mới biết gói nào thật sự 0% — không lọc
# trước theo nhãn/trường trả chậm 0% ở danh mục vì tín hiệu đó có
# thể sót/thừa so với lưới gói thật. Gói thiếu lãi suất (interest
# rỗng) KHÔNG được coi là 0% (không suy đoán) nên cũng bị bỏ.
# Lợi ích: dữ liệu nhẹ hơn, nhân viên chỉ thấy sản phẩm/gói 0%;
# thời gian kiểm tra gói không giảm nhờ bước lọc này (phần chậm vẫn
# là kiểm tra từng mẫu/mức giá). Báo cáo đầy đủ ghi đối chiếu tín
# hiệu 0% ở danh mục với gói 0% thật để sau này có số liệu thật mới
# xét lọc trước.
ONLY_WITH_PACKAGES = True
ONLY_ZERO_INTEREST_PACKAGES = True
# Chạy song song trên máy shop (anh hỏi 01/01/2027 11:53: nhiều
# "agent" cùng chia việc kiểm tra gói). Đây là các luồng trong cùng
# một tiến trình Python trên máy shop, không phải nhiều máy/agent
# ngoài.
#
# Sửa chống đứng lâu 01/01/2027 16:30 (lần chạy 11:45 đến 16:28 mới
# 254/5.835 sản phẩm): bản 11:53 chạy 10 họ x lưới 3 luồng con, tổng
# 16 lượt gọi giỏ cùng lúc, timeout 20s x 3 lần thử/lượt, và khi web
# báo 429/503 thì nghỉ chung tăng dần 5->60s (Retry-After tới 120s)
# mà luồng đang nghỉ vẫn giữ chỗ semaphore. Mỗi mức giá phải gọi
# init+feature+prepaid+months rồi lưới kỳ hạn x % (3.774 mức giá),
# nên chỉ cần web chậm/báo quá tải là toàn bộ sụp tốc độ, màn hình
# lại chỉ báo mỗi 250 sản phẩm nên trông như đứng im và tắt là mất
# hết phần đã chạy. Bản này:
# - Bộ giới hạn thích ứng (AIMD): bắt đầu 6 lượt gọi giỏ cùng lúc,
#   web khỏe thì tăng dần tới trần 12, gặp 429/503/timeout thì giảm
#   ngay mức song song + nghỉ chung có trần, không giữ chỗ khi nghỉ,
#   không để mỗi lượt 429 dồn thêm thời gian nghỉ.
# - Timeout giỏ 12s, tối đa 2 lần thử/lượt (nhóm lỗi/rỗng còn được
#   thử lại ở cuối bằng biến thể đại diện khác như cũ).
# - Nhớ cách gọi getlistcompanyresult đã thành công theo từng web
#   trong cùng lần đồng bộ, khỏi dò lại "-1/tất cả/từng đối tác"
#   cho từng sản phẩm.
# - Báo tiến độ mỗi 30 giây: đã xong bao nhiêu mức giá/sản phẩm,
#   tốc độ, thời gian dự kiến còn lại, số lượt gọi lỗi/quá tải, mức
#   song song hiện tại và họ sản phẩm chạy lâu nhất.
# - Lưu checkpoint từng họ đã xong vào dong-bo-checkpoint.jsonl:
#   tắt giữa chừng rồi chạy lại trong cùng ngày thì tiếp tục phần
#   còn lại (chỉ dùng lại khi mã+giá+chương trình bán khớp bản quét
#   mới; sang ngày mới tự bỏ checkpoint, lấy gói tươi lại từ đầu).
# Tăng tốc thêm 01/01/2027 17:04 (anh báo từ sáng chưa lần nào
# chạy đủ 100%, lịch đã đổi thứ 2 + thứ 6 07:30 hoặc thủ công):
# - Kết nối HTTPS keep-alive + gzip cho API danh mục/biến thể/giỏ,
#   thay vì bắt tay TCP/TLS mới cho từng lượt trong hơn trăm nghìn
#   lượt gọi; bộ giới hạn thích ứng tách theo từng web.
# - Danh mục các web chạy song song có giới hạn; GetPopup đủ biến
#   thể được cache/single-flight trong cùng lần đồng bộ.
# - Lưới kỳ hạn x % dùng chung/single-flight khi cùng saleProgramId
#   + chữ ký điều khoản feature tươi + giá + %/kỳ hạn; probe khác
#   chương trình thì lấy lưới tiếp trong cùng phiên, không gọi lại
#   init/feature/prepaid/months.
# - Nhóm web xác nhận không có chương trình không thử lại và được
#   checkpoint cùng ngày; nhóm lỗi/rỗng chưa chắc chắn vẫn thử lại.
# Vẫn kiểm tra tươi từng mức giá, chỉ giữ gói 0%, không lách chặn
# của web. Có thể chỉnh bằng biến môi trường, luôn kẹp khoảng an toàn.
# Tăng tốc thêm 01/01/2027 17:41 (anh hỏi bấm vào 1 sản phẩm thì
# nhanh mà đồng bộ lâu; ảnh 17:39: 90 giây vẫn 0/3.770 mức giá,
# timeout/lỗi, song song giảm còn 2): bấm vào web chỉ kiểm tra
# 1 sản phẩm, đồng bộ phải kiểm tra tươi 3.770 mức giá, mỗi mức
# 4 lượt đầu + lưới kỳ hạn x % nên tổng hơn trăm nghìn lượt gọi.
# Ba điểm nghẽn sửa trong bản này, không bỏ kỳ hạn/%/đối tác nào:
# - Họ sản phẩm xếp TopZone trước nên 12 luồng đầu toàn TopZone,
#   bộ giới hạn TopZone sụp xuống 2 trong khi Thế Giới Di Động
#   ngồi không. Nay xen kẽ họ hai web theo tỉ lệ để cả hai cùng
#   chạy ngay từ đầu.
# - Timeout/lỗi làm bộ giới hạn giảm mạnh mà hồi rất chậm (50 lượt
#   ok mới tăng 1) nên kẹt ở mức 2 dù web không báo 429. Nay giảm
#   nhẹ hơn, sàn cao hơn cho TGDD và hồi nhanh hơn; 429/503 vẫn
#   giảm một nửa + nghỉ theo web như cũ.
# - Một tổ hợp kỳ hạn/% timeout là hỏng cả họ, cuối lần phải lấy
#   lại toàn bộ lưới. Nay lỗi được cô lập theo tổ hợp: chỉ thử lại
#   đúng tổ hợp lỗi (timeout lưới ngắn hơn), họ khác không ảnh
#   hưởng. Tiến độ/checkpoint cũng ghi ngay khi từng mức giá xong,
#   không chờ cả họ nhiều mức giá chạy hết mới hiện số.
def _env_int(name, default, lo, hi):
    try:
        return max(lo, min(hi, int(os.environ.get(name, default))))
    except Exception:
        return default
PACKAGE_WORKERS = _env_int("SYNC_PACKAGE_WORKERS", 16, 1, 16)
GRID_WORKERS = _env_int("SYNC_GRID_WORKERS", 2, 1, 3)
# Bộ giới hạn lượt gọi giỏ tách theo từng web (01/01/2027 17:04):
# TopZone và Thế Giới Di Động là hai gateway/host khác nhau, một web
# báo quá tải không còn làm web kia đứng theo. Mỗi web vẫn tự giảm
# tốc/nghỉ khi chính nó trả 429/503, không lách chặn. TGDD chiếm
# phần lớn họ sản phẩm nên trần cao hơn TopZone.
MAX_CART_REQUESTS = _env_int("SYNC_MAX_CART_REQUESTS", 12, 4, 16)
MAX_CART_REQUESTS_TZ = _env_int("SYNC_MAX_CART_REQUESTS_TZ", 6, 2, 12)
CART_START_CONCURRENCY = _env_int("SYNC_CART_START", 6, 2, 12)
CART_START_CONCURRENCY_TZ = _env_int("SYNC_CART_START_TZ", 3, 1, 8)
CART_MIN_INTERVAL = _env_int("SYNC_CART_MIN_INTERVAL_MS", 20, 0, 100) / 1000.0
CART_TIMEOUT = _env_int("SYNC_CART_TIMEOUT", 12, 5, 30)
CART_ATTEMPTS = _env_int("SYNC_CART_ATTEMPTS", 2, 1, 3)
# Lượt gọi lưới kỳ hạn x %: timeout ngắn hơn + 1 lần thử/lượt, tổ
# hợp lỗi được thử lại riêng tối đa GRID_COMBO_ROUNDS vòng trong
# compute_grid thay vì hỏng cả họ rồi lấy lại toàn bộ lưới.
GRID_TIMEOUT = _env_int("SYNC_GRID_TIMEOUT", 8, 4, 20)
GRID_COMBO_ROUNDS = _env_int("SYNC_GRID_COMBO_ROUNDS", 3, 1, 4)
HEARTBEAT_SECONDS = _env_int("SYNC_HEARTBEAT_SECONDS", 30, 5, 300)
VARIANT_WORKERS = _env_int("SYNC_VARIANT_WORKERS", 16, 1, 24)
CATEGORY_WORKERS = _env_int("SYNC_CATEGORY_WORKERS", 6, 1, 10)
PLAIN_START_CONCURRENCY = _env_int("SYNC_PLAIN_START", 8, 2, 16)
PLAIN_MAX_REQUESTS = _env_int("SYNC_PLAIN_MAX_REQUESTS", 12, 4, 20)
PLAIN_TIMEOUT = _env_int("SYNC_PLAIN_TIMEOUT", 25, 5, 60)
PLAIN_ATTEMPTS = _env_int("SYNC_PLAIN_ATTEMPTS", 2, 1, 3)
CHECKPOINT_FILE = HERE / "dong-bo-checkpoint.jsonl"
DISABLED_SOURCES = tuple(SITES[s]["source"] for s in DISABLED_SITES)
SITE_BY_SOURCE = {v["source"]: k for k, v in SITES.items()}
ALIASES = {"iphone": "ip", "pro max": "pm", "samsung": "ss", "galaxy": "glx",
           "macbook": "mac", "apple watch": "aw", "xiaomi": "xm"}

class _AdaptiveLimiter:
    """Giới hạn lượt gọi đang bay, tự thích ứng với từng web.

    - Bắt đầu ở mức start; cứ tích lũy đủ 40 lượt thành công thì
      tăng 1, tối đa maximum. Timeout/lỗi chỉ trừ bớt điểm tích lũy,
      không xóa sạch như bản cũ (lỗi ~4% làm gần như không bao giờ
      có 25 lượt OK liên tiếp, giới hạn bị ghim gần sàn).
    - Gặp 429/503: giảm một nửa mức song song (tối thiểu 2) và nghỉ
      theo Retry-After của web (tôn trọng web, trần 120s) hoặc
      backoff 5->30s. Đang nghỉ thì các lượt 429 tiếp theo KHÔNG
      cộng dồn thêm thời gian nghỉ.
    - Timeout/lỗi mạng: giảm nhẹ mức song song.
    - Luồng chờ nghỉ/chờ chỗ KHÔNG giữ chỗ gọi.
    - Chờ quá deadline thì báo lỗi để nhóm đó vào danh sách thử lại
      cuối lần đồng bộ, thay vì treo vô hạn.
    Giãn nhịp bắt đầu lượt gọi tối thiểu min_interval để tránh dồn
    tải; trần đồng thời + phản ứng 429 mới là chốt an toàn chính.
    """
    def __init__(self, start, maximum, min_interval=0.02, min_limit=2):
        self.cond = threading.Condition()
        self.limit = float(max(1, min(start, maximum)))
        self.maximum = float(maximum)
        # Sàn khi timeout/lỗi (không phải 429): TGDD sàn 4 để không
        # kẹt ở 2 như ảnh 17:39; 429/503 vẫn giảm tới sàn 2 + nghỉ.
        self.min_limit = float(max(1, min(min_limit, maximum)))
        self.in_flight = 0
        self.min_interval = min_interval
        self.next_start = 0.0
        self.cooldown_until = 0.0
        self.overload_streak = 0
        self.success_streak = 0
        self.stats = {"ok": 0, "http_error": 0, "overload": 0,
                      "timeout": 0, "error": 0, "latency_sum": 0.0}
    def acquire(self, deadline_seconds=180):
        deadline = time.monotonic() + deadline_seconds
        with self.cond:
            while True:
                now = time.monotonic()
                if now >= deadline:
                    raise TimeoutError(
                        "chờ lượt gọi quá lâu (web đang quá tải)")
                if (self.in_flight < int(self.limit)
                        and now >= self.cooldown_until
                        and now >= self.next_start):
                    self.in_flight += 1
                    self.next_start = now + self.min_interval
                    return
                wait = min(1.0, max(0.02, min(
                    self.cooldown_until - now if self.cooldown_until > now else 1.0,
                    self.next_start - now if self.next_start > now else 1.0,
                    deadline - now)))
                self.cond.wait(timeout=wait)
    def release(self, outcome="ok", latency=0.0, retry_after=None):
        with self.cond:
            self.in_flight = max(0, self.in_flight - 1)
            self.stats["latency_sum"] += max(0.0, latency)
            if outcome == "ok":
                self.stats["ok"] += 1
                self.success_streak += 1
                self.overload_streak = 0
                if self.success_streak >= 40 and self.limit < self.maximum:
                    self.limit = min(self.maximum, self.limit + 1)
                    self.success_streak = 0
            elif outcome == "overload":
                self.stats["overload"] += 1
                self.success_streak = 0
                self.limit = max(2.0, self.limit / 2)
                now = time.monotonic()
                if retry_after:
                    delay = min(120.0, float(retry_after))
                    self.cooldown_until = max(self.cooldown_until, now + delay)
                elif now >= self.cooldown_until:
                    self.overload_streak += 1
                    delay = min(30.0, 5.0 * (2 ** min(self.overload_streak - 1, 3)))
                    self.cooldown_until = now + delay
            elif outcome == "timeout":
                self.stats["timeout"] += 1
                self.success_streak = max(0, self.success_streak - 5)
                self.limit = max(self.min_limit, self.limit * 0.97)
            elif outcome == "http_error":
                self.stats["http_error"] += 1
            else:
                self.stats["error"] += 1
                self.success_streak = max(0, self.success_streak - 5)
                self.limit = max(self.min_limit, self.limit * 0.98)
            self.cond.notify_all()
    def snapshot(self):
        with self.cond:
            done = (self.stats["ok"] + self.stats["http_error"]
                    + self.stats["overload"] + self.stats["timeout"]
                    + self.stats["error"])
            return {
                "limit": int(self.limit), "in_flight": self.in_flight,
                "cooldown_left": max(0.0, self.cooldown_until - time.monotonic()),
                "requests": done, "ok": self.stats["ok"],
                "http_error": self.stats["http_error"],
                "overload": self.stats["overload"],
                "timeout": self.stats["timeout"],
                "error": self.stats["error"],
                "avg_latency": (self.stats["latency_sum"] / done) if done else 0.0,
            }

_CART_LIMITERS = {
    "tz": _AdaptiveLimiter(CART_START_CONCURRENCY_TZ,
                           MAX_CART_REQUESTS_TZ, CART_MIN_INTERVAL),
    "tgdd": _AdaptiveLimiter(CART_START_CONCURRENCY,
                             MAX_CART_REQUESTS, CART_MIN_INTERVAL,
                             min_limit=4),
    "dmx": _AdaptiveLimiter(CART_START_CONCURRENCY,
                            MAX_CART_REQUESTS, CART_MIN_INTERVAL,
                            min_limit=4),
}
_PLAIN_LIMITERS = {
    site: _AdaptiveLimiter(PLAIN_START_CONCURRENCY, PLAIN_MAX_REQUESTS, 0.02)
    for site in SITES
}
_CACHE_LOCK = threading.Lock()
_ENDPOINT_STATS = {}
_ENDPOINT_STATS_LOCK = threading.Lock()

def _endpoint_name(url):
    path = urllib.parse.urlparse(url).path.rstrip("/")
    return path.rsplit("/", 1)[-1] or "root"

def _record_endpoint(url, outcome, latency):
    name = _endpoint_name(url)
    with _ENDPOINT_STATS_LOCK:
        st = _ENDPOINT_STATS.setdefault(name, {"ok": 0, "overload": 0, "timeout": 0, "error": 0, "http_error": 0, "latency_sum": 0.0})
        st[outcome] = st.get(outcome, 0) + 1
        st["latency_sum"] += max(0.0, latency)

def _endpoint_summary():
    with _ENDPOINT_STATS_LOCK:
        items = [(k, dict(v)) for k, v in _ENDPOINT_STATS.items()]
    parts = []
    for name, st in sorted(items):
        total = sum(st.get(k, 0) for k in ("ok", "overload", "timeout", "error", "http_error"))
        if total:
            parts.append(f"{name}: {total} lượt, TB {st['latency_sum']/total:.1f}s, timeout {st.get('timeout',0)}, lỗi {st.get('error',0)+st.get('http_error',0)}")
    return "; ".join(parts)

def _cart_limiter(site):
    return _CART_LIMITERS.get(site) or _CART_LIMITERS["tgdd"]

def _cart_snapshot():
    """Gộp số liệu giỏ của các web đang bật cho dòng tiến độ."""
    snaps = {site: _CART_LIMITERS[site].snapshot()
             for site in ENABLED_SITES if site in _CART_LIMITERS}
    total = {"limit": 0, "in_flight": 0, "cooldown_left": 0.0,
             "requests": 0, "ok": 0, "http_error": 0, "overload": 0,
             "timeout": 0, "error": 0, "avg_latency": 0.0,
             "by_site": snaps}
    latency_sum = 0.0
    for snap in snaps.values():
        for key in ("limit", "in_flight", "requests", "ok",
                    "http_error", "overload", "timeout", "error"):
            total[key] += snap[key]
        total["cooldown_left"] = max(total["cooldown_left"],
                                     snap["cooldown_left"])
        latency_sum += snap["avg_latency"] * snap["requests"]
    if total["requests"]:
        total["avg_latency"] = latency_sum / total["requests"]
    return total

class _PersistentHTTP:
    """Kết nối HTTP/HTTPS dùng lại (keep-alive) + cookie + gzip.

    Bản cũ dùng urllib.urlopen/opener cho từng lượt gọi: mỗi lượt là
    một kết nối TCP/TLS mới. Khâu gói có thể hơn trăm nghìn lượt gọi
    nên bắt tay TLS lặp lại vừa chậm vừa tốn tài nguyên phía web.
    Lớp này giữ một kết nối cho mỗi phiên giỏ/luồng API thường, tự
    mở lại khi web đóng kết nối, vẫn tôn trọng bộ giới hạn/429 ở
    lớp gọi. Chỉ dùng thư viện chuẩn.
    """
    def __init__(self, cookies=None):
        self.cookies = dict(cookies or {})
        self._conn = None
        self._key = None
        self._lock = threading.Lock()
    def close(self):
        conn, self._conn, self._key = self._conn, None, None
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    def _connection(self, parsed, timeout):
        scheme = (parsed.scheme or "https").lower()
        host = parsed.hostname
        if not host:
            raise ValueError(f"URL không có host: {parsed.geturl()}")
        port = parsed.port or (443 if scheme == "https" else 80)
        key = (scheme, host, port)
        if self._conn is None or self._key != key:
            self.close()
            cls = (http.client.HTTPSConnection if scheme == "https"
                   else http.client.HTTPConnection)
            self._conn = cls(host, port, timeout=timeout)
            self._key = key
        else:
            self._conn.timeout = timeout
            if getattr(self._conn, "sock", None) is not None:
                self._conn.sock.settimeout(timeout)
        return self._conn
    def _store_cookies(self, set_cookie_values):
        for value in set_cookie_values or []:
            first = str(value).split(";", 1)[0].strip()
            if "=" not in first:
                continue
            name, val = first.split("=", 1)
            name, val = name.strip(), val.strip()
            if not name:
                continue
            low = str(value).lower()
            if not val or "max-age=0" in low.replace(" ", ""):
                self.cookies.pop(name, None)
            else:
                self.cookies[name] = val
    def request(self, method, url, headers=None, body=None, timeout=30):
        """Trả (status, body_bytes, headers_dict_chữ_thường).

        headers_dict có thêm khóa "_set_cookie" là list Set-Cookie.
        Tự theo redirect tối đa 5 lần như urllib opener trước đây.
        """
        with self._lock:
            cur_method, cur_url, cur_body = method, url, body
            for _redirect in range(6):
                parsed = urllib.parse.urlparse(cur_url)
                path = parsed.path or "/"
                if parsed.query:
                    path += "?" + parsed.query
                hdrs = dict(headers or {})
                hdrs.setdefault("Accept-Encoding", "gzip, deflate")
                hdrs.setdefault("Connection", "keep-alive")
                if self.cookies and not any(
                        k.lower() == "cookie" for k in hdrs):
                    hdrs["Cookie"] = "; ".join(
                        f"{k}={v}" for k, v in self.cookies.items())
                if cur_body is not None and not any(
                        k.lower() == "content-length" for k in hdrs):
                    hdrs["Content-Length"] = str(len(cur_body))
                conn = self._connection(parsed, timeout)
                try:
                    conn.request(cur_method, path, body=cur_body,
                                 headers=hdrs)
                    resp = conn.getresponse()
                    raw = resp.read()
                    status = resp.status
                    resp_headers = {}
                    for k, v in resp.getheaders():
                        resp_headers[k.lower()] = v
                    set_cookies = []
                    if resp.msg is not None:
                        set_cookies = resp.msg.get_all("Set-Cookie") or []
                    resp_headers["_set_cookie"] = set_cookies
                    will_close = bool(resp.will_close)
                except Exception:
                    # Kết nối cũ có thể đã bị web đóng giữa chừng:
                    # bỏ kết nối để lần thử sau mở kết nối mới.
                    self.close()
                    raise
                self._store_cookies(set_cookies)
                if will_close:
                    self.close()
                location = resp_headers.get("location")
                if status in (301, 302, 303, 307, 308) and location:
                    cur_url = urllib.parse.urljoin(cur_url, location)
                    if status == 303 or (status in (301, 302)
                                         and cur_method.upper() == "POST"):
                        cur_method, cur_body = "GET", None
                    continue
                encoding = (resp_headers.get("content-encoding")
                            or "").lower()
                if raw and "gzip" in encoding:
                    raw = gzip.decompress(raw)
                elif raw and "deflate" in encoding:
                    try:
                        raw = zlib.decompress(raw)
                    except zlib.error:
                        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
                return status, raw, resp_headers
            raise RuntimeError("quá nhiều lần chuyển hướng (redirect)")

_PLAIN_LOCAL = threading.local()

def _plain_client(site):
    clients = getattr(_PLAIN_LOCAL, "clients", None)
    if clients is None:
        clients = {}
        _PLAIN_LOCAL.clients = clients
    if site not in clients:
        clients[site] = _PersistentHTTP()
    return clients[site]

def _retry_after(headers):
    try:
        return float((headers or {}).get("retry-after"))
    except Exception:
        return None

def _is_timeout_error(e):
    return isinstance(e, TimeoutError) or "timed out" in str(e).lower()

def _plain_request(site, method, url, headers, body, timeout):
    """Một lượt gọi API danh mục/biến thể qua bộ giới hạn của web đó."""
    limiter = _PLAIN_LIMITERS.get(site) or _PLAIN_LIMITERS["tgdd"]
    limiter.acquire()
    started = time.monotonic()
    try:
        status, raw, resp_headers = _plain_client(site).request(
            method, url, headers=headers, body=body, timeout=timeout)
    except Exception as e:
        limiter.release("timeout" if _is_timeout_error(e) else "error",
                        time.monotonic() - started)
        raise
    if status in (429, 503):
        limiter.release("overload", time.monotonic() - started,
                        retry_after=_retry_after(resp_headers))
        raise RuntimeError(f"HTTP {status} quá tải")
    if status >= 400:
        limiter.release("http_error", time.monotonic() - started)
        raise RuntimeError(
            f"HTTP {status}: {raw.decode('utf-8', 'ignore')[:300]}")
    limiter.release("ok", time.monotonic() - started)
    return status, raw, resp_headers

def http_json(url, body, site, tries=None, timeout=None):
    hdr = {"User-Agent": UA, "Origin": SITES[site]["web"],
           "siteid": SITES[site]["siteId"], "os": SITES[site]["os"], "deviceid": device_id(),
           "Referer": SITES[site]["web"] + "/",
           "Accept": "application/json, text/plain, */*",
           "Content-Type": "application/json; charset=utf-8"}
    data = json.dumps(body).encode("utf-8")
    tries = PLAIN_ATTEMPTS if tries is None else tries
    timeout = PLAIN_TIMEOUT if timeout is None else timeout
    last = None
    for k in range(tries):
        try:
            _status, raw, _headers = _plain_request(
                site, "POST", url, hdr, data, timeout)
            return json.loads(raw.decode("utf-8"))
        except Exception as e:
            last = e
            if k + 1 < tries:
                time.sleep(1.0 * (k + 1))
    raise RuntimeError(str(last))

def http_get_json_plain(url, site, tries=None, timeout=None):
    """GET JSON thường (API danh mục/chi tiết), trả dict. KHÔNG trùng tên
    với http_get_json của giỏ trả góp ở dưới (trả tuple status, payload)
    — trùng tên từng gây lỗi 'tuple' object has no attribute 'get'
    ở GetPopup khi anh chạy --test-variants 31/12/2026."""
    hdr = {"User-Agent": UA, "Origin": SITES[site]["web"],
           "siteid": SITES[site]["siteId"], "os": SITES[site]["os"], "deviceid": device_id(),
           "Referer": SITES[site]["web"] + "/",
           "Accept": "application/json, text/plain, */*"}
    tries = PLAIN_ATTEMPTS if tries is None else tries
    timeout = PLAIN_TIMEOUT if timeout is None else timeout
    last = None
    for k in range(tries):
        try:
            _status, raw, _headers = _plain_request(
                site, "GET", url, hdr, None, timeout)
            return json.loads(raw.decode("utf-8"))
        except Exception as e:
            last = e
            if k + 1 < tries:
                time.sleep(1.0 * (k + 1))
    raise RuntimeError(str(last))

def alias_of(name):
    a = name.lower()
    for k, v in ALIASES.items():
        a = a.replace(k, f"{k} {v}")
    a = unicodedata.normalize("NFD", a).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", a)).strip()

def current_price(prices):
    """Mức giá web đang hiển thị: chương trình đang chạy, không thì giá thường."""
    now = datetime.now(VN).strftime("%Y-%m-%dT%H:%M:%S")
    for x in prices[1:]:
        if x.get("isCanBuy") and (x.get("startDate") or "") <= now <= (x.get("endDate") or "9"):
            return x
    return prices[0]

PARTNER_NAMES = {"home": "Home Credit", "homecredit": "Home Credit", "fe": "FE Credit",
                 "fecredit": "FE Credit", "mcredit": "Mcredit", "mc": "Mcredit",
                 "shinhan": "Shinhan Finance", "kredivo": "Kredivo",
                 "homepaylater": "Home Paylater", "mwgpaylater": "MWG Paylater"}

def parse_installment(pp):
    """Lấy data trả góp API trả kèm sản phẩm (trường installment + specialLabel).
    Đã xác nhận từ code công khai dohung712/giaweb: installment có các khóa
    *ZeroPercent; nhãn 'Trả chậm 0%'. Chỉ ghi đúng trường API trả, thiếu để trống.
    Không suy đoán đối tác/kỳ hạn nếu API không nêu tên."""
    inst = pp.get("installment") or {}
    labels = [str(b.get("labelName") or "") for b in pp.get("specialLabel") or []]
    zero = any(k.endswith("ZeroPercent") and v for k, v in inst.items()) or \
        any("0%" in t and "chậm" in t.lower() for t in labels)
    partners, terms, down_pct, interest, fee = [], {}, None, None, None
    def walk(x, path=""):
        nonlocal down_pct, interest, fee
        if isinstance(x, dict):
            for k, v in x.items():
                kl = re.sub(r"[^a-z0-9]", "", str(k).lower())
                for key, name in PARTNER_NAMES.items():
                    if key in kl and v and name not in partners:
                        partners.append(name)
                if isinstance(v, (int, float)):
                    if "down" in kl and "percent" in kl: down_pct = v
                    if "interest" in kl or "rate" in kl: interest = v
                    if "fee" in kl: fee = v
                    if kl in ("term", "terms", "month", "months", "kyhan") and 1 <= v <= 60:
                        terms.setdefault("all", [])
                        if int(v) not in terms["all"]: terms["all"].append(int(v))
                walk(v, path + "/" + str(k))
        elif isinstance(x, list):
            for v in x: walk(v, path)
    walk(inst)
    terms_all = sorted(terms.pop("all", []))
    return {"zeroPercent": bool(zero), "raw": inst, "labels": labels,
            "partners": partners, "terms": terms, "termsAll": terms_all,
            "downPaymentPercent": down_pct, "interest": interest, "fee": fee}

# Ảnh sản phẩm (anh chốt 31/12/2026 19:28): tùy chọn chèn ảnh vào ảnh
# báo giá/ảnh mỗi gói, mặc định không chèn. Ảnh chỉ lấy từ dữ liệu API
# của các web đang bật (topzone.vn/thegioididong.com; dienmayxanh.com
# đang tạm bỏ nhưng miền ảnh được giữ trong danh sách để bật lại sau) và CDN
# ảnh của hệ thống đó (cdn.tgdd.vn...), không lấy nguồn ngoài. API các
# web này trả ảnh ở nhiều trường tùy danh mục/biến thể (avatar, image,
# thumbnail, images...) nên quét đệ quy theo thứ tự ưu tiên khóa ảnh,
# chỉ nhận URL thuộc miền được phép và trông giống file ảnh.
IMAGE_HOSTS = ("topzone.vn", "thegioididong.com", "dienmayxanh.com", "tgdd.vn")
IMAGE_KEYS = ("avatar", "image", "imageurl", "image_url", "mainimage",
              "productimage", "thumbnail", "thumb", "picture", "photo",
              "images", "lstimage", "gallery", "medias", "media", "img", "src", "url")

def _valid_image_url(url, site):
    u = str(url or "").strip()
    if not u:
        return ""
    if u.startswith("//"):
        u = "https:" + u
    elif u.startswith("/"):
        u = SITES[site]["web"] + u
    if not u.lower().startswith(("http://", "https://")):
        return ""
    host = (urllib.parse.urlparse(u).hostname or "").lower()
    if not any(host == h or host.endswith("." + h) for h in IMAGE_HOSTS):
        return ""
    path = urllib.parse.urlparse(u).path.lower()
    if not (path.endswith((".jpg", ".jpeg", ".png", ".webp"))
            or "/products/images/" in path or "/product" in path):
        return ""
    return u

def extract_image(obj, site, _depth=0):
    """Ảnh sản phẩm đầu tiên hợp lệ trong object API (đệ quy có giới hạn)."""
    if _depth > 4 or obj is None:
        return ""
    if isinstance(obj, str):
        return _valid_image_url(obj, site)
    if isinstance(obj, list):
        for it in obj:
            got = extract_image(it, site, _depth + 1)
            if got:
                return got
        return ""
    if isinstance(obj, dict):
        lowered = {re.sub(r"[^a-z_]", "", str(k).lower()): v for k, v in obj.items()}
        for key in IMAGE_KEYS:
            if key in lowered:
                got = extract_image(lowered[key], site, _depth + 1)
                if got:
                    return got
        for k, v in obj.items():
            # Không lấy ảnh quà tặng/banner/logo lẫn trong khuyến mại.
            if any(bad in str(k).lower() for bad in
                   ("promo", "gift", "banner", "label", "icon", "logo")):
                continue
            if isinstance(v, (dict, list)):
                got = extract_image(v, site, _depth + 1)
                if got:
                    return got
    return ""

# Làm sạch chữ khuyến mại (anh báo 31/12/2026 19:37): API 3 web có lúc
# trả khuyến mại kèm HTML thô, vd 'Phiếu mua hàng ... 50.000đ <A
# href="https://www.thegioididong.com/tin-tuc/..." target=_blank>(Xem
# chi tiết tại đây)</EM></A></FONT>' — tool từng in nguyên văn vào ảnh
# báo giá gửi khách. Làm sạch ngay khi quét: bỏ thẻ HTML/link thô/URL
# trần, giải mã &amp; &nbsp; &#...;, chữ link chung chung kiểu "(Xem
# chi tiết tại đây)" bỏ luôn, chữ link có nghĩa thì giữ lại. index.html
# và webdata.py làm sạch tương tự nên dữ liệu cũ cũng sạch khi hiển
# thị, không phải quét lại.
def _is_generic_link_text(text):
    t = unicodedata.normalize("NFD", str(text or "").lower().replace("đ", "d"))
    t = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ",
               t.encode("ascii", "ignore").decode())).strip()
    return bool(re.fullmatch(
        r"xem chi tiet( tai day)?|chi tiet( tai day)?|xem tai day|tai day|"
        r"xem them|(bam|nhan) vao day|click here|here", t))

def _strip_html_text(value):
    s = str(value or "")
    for _ in range(3):
        decoded = html.unescape(s)
        if decoded == s:
            break
        s = decoded
    s = re.sub(r"\[([^\]]*)\]\((?:https?://|www\.)[^)\s]+\)",
               lambda m: " " if _is_generic_link_text(m.group(1)) else m.group(1),
               s, flags=re.I)
    s = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", " ", s, flags=re.I | re.S)
    s = re.sub(r"<(script|style)\b[^>]*>.*$", " ", s, flags=re.I | re.S)
    def _anchor(m):
        clean = _strip_html_text(m.group(1))
        return " " if _is_generic_link_text(clean) else f" {clean} "
    s = re.sub(r"<a\b[^>]*>(.*?)</a\s*>", _anchor, s, flags=re.I | re.S)
    s = re.sub(r"<\s*br\s*/?\s*>", " ", s, flags=re.I)
    s = re.sub(r"</\s*(p|li|div|tr|h[1-6])\s*>", "; ", s, flags=re.I)
    s = re.sub(r"<\s*li\b[^>]*>", " ", s, flags=re.I)
    s = re.sub(r"</?[a-z][a-z0-9:-]*(?:\s[^<>]*)?/?>", " ", s, flags=re.I)
    # Thẻ mở dở dang không có dấu đóng (href bị cắt cụt): bỏ tới cuối.
    s = re.sub(r"</?[a-z][a-z0-9:-]*\b[^<>]*$", " ", s, flags=re.I)
    # Mảnh thuộc tính sót lại khi thẻ bị vỡ: href="..." target=_blank...
    s = re.sub(r"\b(?:href|src|target|rel|class|style|id|title|alt|onclick)"
               r"\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", " ", s, flags=re.I)
    s = re.sub(r"\b(?:https?://|www\.)[^\s<>\"')\]]+", " ", s, flags=re.I)
    s = re.sub(r"\(\s*(?:xem\s+chi\s+tiết(?:\s+tại\s+đây)?|chi\s+tiết\s+tại\s+đây|"
               r"xem\s+tại\s+đây|tại\s+đây|xem\s+thêm)\s*\)", " ", s, flags=re.I)
    s = re.sub(r"(?:^|[\s;,.:\-–—])\(?\s*(?:xem\s+chi\s+tiết(?:\s+tại\s+đây)?|"
               r"chi\s+tiết\s+tại\s+đây|xem\s+tại\s+đây)\s*\)?\s*$", " ", s, flags=re.I)
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r"\s+([,.;:!?%])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    return s.strip()

def clean_promo_text(value):
    s = _strip_html_text(value)
    s = re.sub(r"\(\s*\)", " ", s)
    s = re.sub(r"\[\s*\]", " ", s)
    s = re.sub(r"\s*;\s*(?:;\s*)+", "; ", s)
    s = re.sub(r"^[\s•\-–—+*.,;:]+", "", s)
    s = re.sub(r"[\s.,;:]+$", "", s)
    s = re.sub(r"[\s(\[]+$", "", s)
    return re.sub(r"\s+", " ", s).strip()

def clean_promos(values, limit=12):
    out = []
    for v in values or []:
        t = clean_promo_text(v)
        if t and t not in out:
            out.append(t)
    return out[:limit] if limit else out

def extract_promos(pp):
    """Khuyến mại của 1 mức giá, đã làm sạch HTML/link thô, khử trùng."""
    raw = []
    pr = (pp or {}).get("promotions") or {}
    if pr.get("boxTitle"):
        raw.append(pr["boxTitle"])
    for g in pr.get("giftPromotions") or []:
        for it in g.get("lstGift") or []:
            raw.append(it.get("displayName") or it.get("name") or "")
    return clean_promos(raw)

def to_product(p, site):
    prices = [x for x in (p.get("productPrices") or []) if x.get("price")]
    if not prices or p.get("hiddenPrice"):
        return None
    pp = current_price(prices)
    name = p.get("name") or p.get("modelName") or ""
    if not name:
        return None
    promo = extract_promos(pp)
    inst = parse_installment(pp)
    url = p.get("url") or ""
    if url and not url.startswith("http"):
        url = SITES[site]["web"] + "/" + url.lstrip("/")
    return {
        "name": name,
        "alias": alias_of(name),
        "price": int(pp.get("price") or 0),
        "listPrice": int(pp.get("sysPrice") or pp.get("price") or 0),
        "discountPercent": int(pp.get("discountPercent") or 0),
        "source": SITES[site]["source"],
        "url": url,
        "image": extract_image(p, site) or extract_image(pp, site),
        "brand": (p.get("brand") or {}).get("brandName") or "",
        "category": p.get("cateName") or "",
        "code": str(p.get("productPEId") or ""), "modelCode": p.get("id"),
        "familyCode": p.get("id"), "cateCode": p.get("cateId") or p.get("cateCode"),
        "saleProgramId": pp.get("saleProgramId"), "inventoryStatusId": pp.get("inventoryStatusId") or 1,
        "stock": pp.get("stock"),
        "canBuy": bool(pp.get("isCanBuy")),
        "promo": promo,
        "promoEnd": (pp.get("endDate") or "")[:10],
        # Data trả góp toàn quốc từ trường installment API trả kèm sản phẩm;
        # đối tác/kỳ hạn/% trả trước/lãi/phí chỉ ghi khi API nêu rõ, thiếu để trống.
        "installment": inst,
        "partners": inst["partners"],
        "terms": inst["terms"],
        "termsAll": inst["termsAll"],
        "downPaymentPercent": inst["downPaymentPercent"],
        "interest": inst["interest"],
        "fee": inst["fee"],
        "onlineOnly": bool(p.get("isOnlineOnlyLabel")) or None,
    }

def variant_codes(detail):
    """Mã mọi biến thể từ filter/lstFilter/lstUrlMapProductCode/boxBuys."""
    codes = []
    def add(c):
        c = str(c or "").strip()
        if c and c not in codes: codes.append(c)
    add(detail.get("productCode"))
    for key in ("filter", "lstFilter"):
        for f in detail.get(key) or []:
            for v in (f.get("values") or []) if isinstance(f, dict) else []:
                for c in (v.get("productCodes") or []) if isinstance(v, dict) else []:
                    add(c)
    for m in detail.get("lstUrlMapProductCode") or []:
        if isinstance(m, dict): add(m.get("productCode"))
    for b in detail.get("boxBuys") or []:
        if isinstance(b, dict): add(b.get("productCode"))
    return codes

def variant_label_map(detail):
    """Bản đồ mã biến thể -> nhãn dung lượng/màu, dựng 1 lần cho cả
    GetPopup thay vì quét filter lại cho từng biến thể."""
    out = {}
    for key in ("filter", "lstFilter"):
        for f in sorted(detail.get(key) or [],
                        key=lambda x: x.get("lvl") or 0):
            for v in (f.get("values") or []) if isinstance(f, dict) else []:
                if not isinstance(v, dict):
                    continue
                name = (v.get("name") or "").strip()
                if not name:
                    continue
                for c in v.get("productCodes") or []:
                    labels = out.setdefault(str(c), [])
                    if name not in labels:
                        labels.append(name)
    return out

def variant_labels(detail, code):
    """Nhãn dung lượng/màu của 1 mã biến thể từ filter/lstFilter (JS trang
    chi tiết ghép tên biến thể đúng cách này)."""
    return list(variant_label_map(detail).get(str(code), []))

def box_to_product(box, detail, base, site, labels_map=None, detail_image=None):
    """Chuyển 1 biến thể trong boxBuys (GetPopup) thành dòng sản phẩm.
    JS: GET /Product/GetPopup?modelCode=&provinceId=&sellerId= trả
    data{filter[], boxBuys[{productCode, productPrices, variantName...}]}
    — đây là nguồn đủ biến thể dung lượng/màu, 1 lượt gọi mỗi mẫu.
    GetProductDetail cũ không trả giá/biến thể như dự đoán (test 31/12)."""
    prices = [x for x in (box.get("productPrices") or []) if isinstance(x, dict) and x.get("price")]
    if not prices:
        return None
    pp = current_price(prices)
    code = str(box.get("productCode") or "")
    labels = list((labels_map or {}).get(code) or variant_labels(detail, code))
    vn = (box.get("variantName") or "").strip()
    if vn and vn not in labels: labels.append(vn)
    name = (box.get("name") or box.get("productNameSKU") or box.get("productName") or "").strip()
    if not name:
        core = re.sub(r"\s*\d+\s*GB\s*/\s*\d+\s*(GB|TB)\b", "", base.get("name") or "").strip()
        name = (core + " " + " ".join(labels)).strip() if labels else (base.get("name") or "")
    if not name or not code:
        return None
    row = dict(base)
    promo = extract_promos(pp)
    url = box.get("url") or ""
    if url and not url.startswith("http"):
        url = SITES[site]["web"] + "/" + url.lstrip("/")
    inst = parse_installment(pp)
    row.update({
        "name": name, "alias": alias_of(name),
        "price": int(pp.get("price") or 0),
        "listPrice": int(pp.get("sysPrice") or pp.get("price") or 0),
        "discountPercent": int(pp.get("discountPercent") or 0),
        "url": url or base.get("url") or "", "code": code,
        "image": extract_image(box, site) or base.get("image") or detail_image or extract_image(detail, site) or "",
        "modelCode": box.get("modelCode") or box.get("id") or base.get("modelCode"),
        # Họ biến thể: mọi bản bộ nhớ/màu lấy từ cùng một mẫu gốc (kể cả
        # model bộ nhớ khác mà GetPopup nhắc tới) dùng chung familyCode
        # để khâu gói trả góp không lấy trùng lưới kỳ hạn x %.
        "familyCode": base.get("familyCode") or base.get("modelCode"),
        "saleProgramId": pp.get("saleProgramId"),
        "inventoryStatusId": pp.get("inventoryStatusId") or 1,
        "stock": pp.get("stock"), "canBuy": bool(pp.get("isCanBuy")),
        "promo": promo or clean_promos(base.get("promo") or []),
        "promoEnd": (pp.get("endDate") or "")[:10],
        "installment": inst, "partners": inst["partners"], "terms": inst["terms"],
        "termsAll": inst["termsAll"], "downPaymentPercent": inst["downPaymentPercent"],
        "interest": inst["interest"], "fee": inst["fee"],
    })
    row.pop("packages", None)
    return row if row["price"] else None

def _fetch_popup_uncached(site, model, code=""):
    """GET /Product/GetPopup theo modelCode (JS trang chi tiết/giỏ hàng).
    Trả (data, raw) để test ghi chẩn đoán khi rỗng.

    Anh báo 31/12/2026 20:37: Samsung Galaxy A57 chỉ có bản 12GB/256GB
    trong tool, thiếu 8GB/128GB + 8GB/256GB như web (kiểm tra dữ liệu
    live: đúng 1 dòng A57, cả màu khác cũng không có -> khâu mở rộng
    biến thể rỗng và giữ bản đại diện danh mục). Bản cũ dừng ngay khi
    lượt gọi đầu trả filter/lstFilter dù boxBuys rỗng, không thử tiếp
    cách gọi sellerId=0. Nay thử đủ các cách gọi, giữ bản nhiều
    boxBuys nhất; chỉ dừng sớm khi boxBuys đã đủ mã biến thể mà
    filter/lstUrlMapProductCode liệt kê."""
    extras = [{}, {"sellerId": 0}]
    if code:
        extras.append({"sellerId": 0, "productCode": code})
    best, best_raw, last_err = {}, None, None
    for extra in extras:
        q = {"modelCode": model, "provinceId": PROVINCE, **extra}
        url = SITES[site]["api"] + "/Product/GetPopup?" + urllib.parse.urlencode(q)
        try:
            raw = http_get_json_plain(url, site)
        except Exception as e:
            last_err = e
            continue
        if isinstance(raw, tuple):  # phòng thủ: lỡ nhận (status, payload)
            raw = raw[1] if len(raw) > 1 else {}
        data = (raw or {}).get("data") or {} if isinstance(raw, dict) else {}
        if len(data.get("boxBuys") or []) > len(best.get("boxBuys") or []):
            best, best_raw = data, raw
        elif not best and data:
            best, best_raw = data, raw
        codes = variant_codes(best)
        have = {str(b.get("productCode") or "")
                for b in best.get("boxBuys") or [] if isinstance(b, dict)}
        if best.get("boxBuys") and (not codes or set(codes) <= have):
            break
    if not best and last_err is not None:
        raise last_err
    return best, best_raw

_POPUP_CACHE = {}
_POPUP_INFLIGHT = {}

def _popup_complete(detail):
    boxes = [b for b in (detail or {}).get("boxBuys") or []
             if isinstance(b, dict)]
    if not boxes:
        return False
    codes = variant_codes(detail)
    have = {str(b.get("productCode") or "") for b in boxes}
    return not codes or set(codes) <= have

def fetch_popup(site, model, code=""):
    """GetPopup có cache/single-flight trong cùng lần đồng bộ.

    Nhiều mẫu cùng nhắc tới một model bộ nhớ khác; bản cũ mỗi mẫu
    lại gọi GetPopup cho model đó. Nay model nào đã lấy đủ biến thể
    thì dùng lại kết quả tươi của chính lần đồng bộ này, các luồng
    cùng cần một model thì chờ một lượt gọi chung. Kết quả rỗng/
    thiếu biến thể KHÔNG cache, để lượt thử lại vẫn gọi web thật.
    """
    key = (site, str(model or ""), str(code or ""))
    while True:
        with _CACHE_LOCK:
            if key in _POPUP_CACHE:
                return _POPUP_CACHE[key]
            event = _POPUP_INFLIGHT.get(key)
            if event is None:
                event = threading.Event()
                _POPUP_INFLIGHT[key] = event
                owner = True
            else:
                owner = False
        if owner:
            try:
                result = _fetch_popup_uncached(site, model, code)
                if _popup_complete(result[0]):
                    with _CACHE_LOCK:
                        _POPUP_CACHE[key] = result
                return result
            finally:
                with _CACHE_LOCK:
                    _POPUP_INFLIGHT.pop(key, None)
                event.set()
        # Chờ lượt gọi chung; quá lâu thì tự gọi để không treo cả
        # khâu biến thể vì một model chậm bất thường.
        if not event.wait(timeout=300):
            return _fetch_popup_uncached(site, model, code)

def popup_model_codes(detail, base_model):
    """modelCode của các bản bộ nhớ khác mà GetPopup nhắc tới.

    Một số mẫu web tách mỗi bản RAM/bộ nhớ thành model riêng (URL
    ...-8gb-128gb / ...-12gb-256gb) và GetPopup của model này chỉ trả
    màu của chính nó, model kia nằm trong lstUrlMapProductCode/boxBuys.
    Chỉ lấy khóa modelCode/modelId rõ ràng, không lấy id của giá trị
    filter (đó là mã lựa chọn, không phải model)."""
    out = []
    def add(v):
        v = str(v or "").strip()
        if v and v != str(base_model or "") and v not in out:
            out.append(v)
    for m in detail.get("lstUrlMapProductCode") or []:
        if isinstance(m, dict):
            add(m.get("modelCode")); add(m.get("modelId"))
    for b in detail.get("boxBuys") or []:
        if isinstance(b, dict):
            add(b.get("modelCode"))
    return out[:8]

def expand_variants(products, errors, workers=None):
    """Mở rộng đủ biến thể dung lượng/màu như web cho từng mẫu qua
    GetPopup (1 lượt/mẫu). Lỗi/rỗng thì giữ biến thể đại diện từ danh
    mục, ghi errors, không mất sản phẩm."""
    reps, seen_model = [], set()
    for p in products:
        site = SITE_BY_SOURCE.get(p["source"], "tgdd")
        k = (site, str(p.get("modelCode") or p["code"]))
        if k not in seen_model:
            seen_model.add(k); reps.append(p)
    def collect(detail, base, site, rows_by_code, codes):
        for c in variant_codes(detail):
            if c not in codes:
                codes.append(c)
        labels_map = variant_label_map(detail)
        detail_image = extract_image(detail, site)
        for b in detail.get("boxBuys") or []:
            if not isinstance(b, dict): continue
            r = box_to_product(b, detail, base, site,
                               labels_map=labels_map,
                               detail_image=detail_image)
            if r and r["code"] not in rows_by_code:
                rows_by_code[r["code"]] = r
    def job(base):
        site = SITE_BY_SOURCE.get(base["source"], "tgdd")
        rows_by_code, codes, detail, last_err = {}, [], {}, None
        # Thử lại khi rỗng/thiếu mã biến thể (quét song song dễ bị web
        # trả rỗng nhất thời); mỗi lượt gộp thêm, không mất dòng đã lấy.
        for attempt in range(3):
            try:
                detail, _raw = fetch_popup(site, base.get("modelCode"),
                                           base.get("code") or "")
                collect(detail, base, site, rows_by_code, codes)
                # Lần theo model của bản bộ nhớ khác nếu popup nhắc tới.
                for other in popup_model_codes(detail, base.get("modelCode")):
                    try:
                        d2, _r2 = fetch_popup(site, other)
                        collect(d2, base, site, rows_by_code, codes)
                    except Exception:
                        pass
            except Exception as e:
                last_err = e
            if rows_by_code and (not codes or set(codes) <= set(rows_by_code)):
                break
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
        rows = list(rows_by_code.values())
        for r in rows:
            r["variantCodes"] = codes
        missing = [c for c in codes if c not in rows_by_code]
        if rows and not missing:
            return rows
        if len(errors) < 2000:
            errors.append({"site": base["source"], "code": base["code"],
                           "name": base.get("name") or "",
                           "stage": "variant-missing" if rows else "variant-popup-empty",
                           "error": (f"lấy được {len(rows)}/{len(codes) or '?'} biến thể, "
                                     f"thiếu mã {missing[:8]}"
                                     + (f"; lỗi cuối: {last_err}" if last_err else "")
                                     + f"; boxBuys={len(detail.get('boxBuys') or [])} "
                                       f"keys={list(detail)[:10]}")[:500]})
        return rows or [base]
    workers = workers or VARIANT_WORKERS
    out, done, next_report = [], 0, 500
    # as_completed: mẫu nào xong trước báo trước. ex.map chờ theo thứ
    # tự danh sách nên màn hình trông như đứng im dù các luồng vẫn chạy.
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(job, base) for base in reps]
        for fut in concurrent.futures.as_completed(futures):
            rows = fut.result()
            out.extend(rows); done += 1
            if done >= next_report or done == len(reps):
                print(f"  biến thể: {done}/{len(reps)} mẫu, {len(out)} biến thể", flush=True)
                next_report += 500
    uniq = {}
    for r in out:
        uniq.setdefault((r["source"], r["code"]), r)
    # Không bỏ sót dòng danh mục: bản bộ nhớ nào danh mục đã liệt kê mà
    # GetPopup không trả (rỗng/thiếu) thì giữ nguyên dòng danh mục đó,
    # thay vì mất hẳn như trước (reps chỉ giữ 1 dòng mỗi modelCode).
    kept = 0
    for p in products:
        k = (p["source"], p["code"])
        if p["code"] and k not in uniq:
            uniq[k] = p; kept += 1
    print(f"Biến thể dung lượng/màu: {len(reps)} mẫu -> {len(uniq)} biến thể"
          + (f" (giữ thêm {kept} dòng danh mục GetPopup không trả)." if kept else "."))
    return list(uniq.values())

def _scan_category(site, cate):
    """Quét 1 danh mục tới hết trang thật; trả (rows, errors).

    Đầy đủ chi tiết mỗi lần đồng bộ (anh nhấn mạnh 31/12/2026
    20:39): quét tới khi hết trang thật (trang rỗng/trùng), KHÔNG
    dừng sớm vì vài trang không có hàng mua được — bản bộ nhớ/mẫu
    ở trang sau sẽ bị hụt. Trần 100 trang/danh mục chỉ để tránh
    vòng lặp vô hạn, chạm trần mà vẫn còn sản phẩm mới thì ghi lỗi
    rõ. Các trang trong một danh mục vẫn tuần tự (chưa biết tổng
    số trang), các danh mục/web chạy song song có giới hạn ở
    scan_sites() và vẫn qua bộ giới hạn thích ứng của từng web.
    """
    api = SITES[site]["api"] + "/Cate/GetproductCateV2"
    out, errors, seen = {}, [], set()
    for page in range(0, 100):
        body = {"pageIndex": page, "pageSize": 100, "provinceId": PROVINCE,
                "urlCate": cate, "cateId": "",
                "filters": [{"filterId": 1, "filterTypeId": 6,
                             "sortName": "FEATURED_PRODUCTS", "url": ""}]}
        j = None
        for attempt in range(2):
            try:
                j = http_json(api, body, site)
                break
            except Exception as e:
                if attempt == 0:
                    time.sleep(2)
                    continue
                errors.append({"site": site, "cate": cate, "page": page,
                               "stage": "category-page", "error": str(e)})
                print(f"  [{site}] {cate} trang {page}: lỗi {str(e)[:100]} "
                      f"(bỏ trang này, quét tiếp trang sau)",
                      file=sys.stderr, flush=True)
        if j is None:
            continue
        prods = ((j or {}).get("data") or {}).get("products") or []
        fresh = 0
        for p in prods:
            key = f"{p.get('id')}-{p.get('productPEId') or ''}"
            if key in seen:
                continue
            seen.add(key); fresh += 1
            row = to_product(p, site)
            if row and row["price"]:
                out[key] = row
        if not fresh:
            break
        if page == 99:
            errors.append({"site": site, "cate": cate, "page": page,
                           "stage": "category-page-cap",
                           "error": "chạm trần 100 trang mà vẫn còn sản phẩm mới"})
        time.sleep(0.05)
    print(f"[{site}] {cate}: {len(out)} sản phẩm trong danh mục",
          flush=True)
    return out, errors

def scan_sites(sites, limit_cats=0, errors=None):
    """Quét các danh mục của các web đang bật song song có giới hạn.

    Thứ tự gộp vẫn cố định theo sites/danh mục như bản tuần tự cũ
    (TopZone trước nên Apple giữ bản TopZone khi trùng mã), chỉ
    thời gian chờ mạng được chồng lên nhau. Lỗi một danh mục không
    làm mất các danh mục còn lại.
    """
    errors = errors if errors is not None else []
    tasks = []
    for site in sites:
        cats = (SITES[site]["cats"][:limit_cats] if limit_cats
                else SITES[site]["cats"])
        for cate in cats:
            tasks.append((site, cate))
    results = {}
    workers = max(1, min(CATEGORY_WORKERS, len(tasks) or 1))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(_scan_category, site, cate): (site, cate)
                   for site, cate in tasks}
        for fut in concurrent.futures.as_completed(futures):
            site, cate = futures[fut]
            try:
                rows, errs = fut.result()
            except Exception as e:
                rows, errs = {}, [{"site": site, "cate": cate,
                                   "stage": "category", "error": str(e)}]
                print(f"  [{site}] {cate} lỗi: {e}",
                      file=sys.stderr, flush=True)
            results[(site, cate)] = rows
            errors.extend(errs)
    merged = {}
    for site, cate in tasks:
        for row in results.get((site, cate), {}).values():
            key = row["code"] or (row["source"] + "|" + row["name"].lower())
            merged.setdefault(key, row)
    return list(merged.values())

def scan_site(site, limit_cats=0, errors=None):
    return scan_sites([site], limit_cats=limit_cats, errors=errors)

# --- Gói trả góp chi tiết (đối tác/kỳ hạn/% trả trước/lãi suất) ---
# Chốt từ probe 31/12/2026 + JS công khai trên CDN của TopZone/TGDD:
#  * Endpoint /installment/* đi qua cart gateway (JS: /^\/?installment\// -> cart),
#    TopZone xác nhận: https://api.topzone.vn/gw/bus-cart-topzone/api
#    TGDD/DMX suy theo cùng mẫu bus-cart-tgdd/bus-cart-dmx (CHƯA kiểm chứng live,
#    DMX probe không trích được path).
#  * Header bắt buộc theo JS: installmentType=1 (INSTALLMENTFINANCE; Credit=2, BNPL=3),
#    productCode=<mã sản phẩm>. Không cần đăng nhập/giỏ hàng cho các GET dưới đây
#    theo code JS; nếu server đòi session, lỗi sẽ ghi rõ trong errors/test output.
#  * GET /installment/Financial/getlistcompanyresult?Month=0&Percent=0&PackageId=-1
#        &ProductCode=<code>&InventoryStatusId=1   -> kết quả theo từng công ty tài chính
#  * GET /installment/Financial/financial-partners/get  -> danh sách đối tác
#  * GET /installment/Financial/list-prepaid/get        -> mức % trả trước
#  * GET /installment/Financial/list-month-by-price/get?InventoryStatusId=1&IsSpecialBrief=-1&CateCode=-1
#  * GET /installment/Financial/getinstallmentfeaturebycompany -> gói nổi bật theo công ty
#  * POST {bus api}/Product/SelectBestInstallmentPlan {modelCode,cateCode,price,inventoryStatusId}
# Môi trường ngoài VN bị chặn (HTTP 000) nên chưa kiểm chứng live; anh chạy
# `python sync.py --test-installment` trên máy VN để xác nhận trước khi quét full.
FIN_ENDPOINTS = {
    "companyResult": "/installment/Financial/getlistcompanyresult",
    "partners": "/installment/Financial/financial-partners/get",
    "prepaid": "/installment/Financial/list-prepaid/get",
    "months": "/installment/Financial/list-month-by-price/get",
    "feature": "/installment/Financial/getinstallmentfeaturebycompany",
}

_DEVICE_ID=None

def device_id():
    """DeviceId như web: JS đọc cookie tz_deviceId/tgdd_deviceId/dmx_deviceId,
    chưa có thì sinh uuid mới và lưu cookie 1 năm; header deviceid.
    Script lưu uuid ổn định vào device-id.txt cạnh sync.py (theo máy)."""
    global _DEVICE_ID
    if _DEVICE_ID: return _DEVICE_ID
    f=Path(__file__).with_name('device-id.txt')
    try:
        v=f.read_text().strip(); uuid.UUID(v); _DEVICE_ID=v
    except Exception:
        _DEVICE_ID=str(uuid.uuid4())
        try: f.write_text(_DEVICE_ID)
        except Exception: pass
    return _DEVICE_ID

class CartSession:
    """Phiên giỏ trả góp riêng cho 1 sản phẩm: giữ cookie server trả về.
    Luồng JS trang /tra-cham-tai-chinh (xác nhận 31/12/2026):
    POST /installment/Financial/get {IsNeedCheckout:false, cartType:1,
      products:[{modelCode,sellerId:0,productCode,inventoryStatusId,
                 quantity:1,saleProgramId,productType:1,promotionOptions:[]}]}
    với header installmentType=1, productCode=<code>, provinceid.
    Sau đó mới GET prepaid/months/feature/getlistcompanyresult
    (CompanyIdList nối bằng dấu phẩy) trong CÙNG session/cookie.
    Không đăng nhập, không điền thông tin khách, không đặt hàng.
    Test 31/12/2026 bỏ qua bước POST này nên server trả errorCode 8036."""
    def __init__(self, site, product_code):
        self.site, self.code = site, str(product_code or "")
        # DeviceId riêng cho từng web+mã sản phẩm (ổn định theo máy):
        # quét song song nhiều luồng mà dùng chung 1 deviceid thì giỏ
        # trả góp phía server lẫn nhau, gói của máy này dính sang máy kia.
        self.device_id = str(uuid.uuid5(
            uuid.NAMESPACE_URL, f"{device_id()}|{site}|{self.code}"))
        # Kết nối HTTPS dùng lại trong suốt phiên giỏ của sản phẩm
        # này (init/feature/prepaid/months/lưới), cookie giữ trong
        # _PersistentHTTP. Phiên clone cho lưới song song có kết nối
        # riêng nhưng cùng cookie/deviceId của đúng sản phẩm.
        self.client = _PersistentHTTP()
    def headers(self, json_body=False):
        h = {"User-Agent": UA, "Origin": SITES[self.site]["web"],
             "Referer": SITES[self.site]["web"] + "/tra-cham-tai-chinh",
             "Accept": "application/json, text/plain, */*",
             "installmentType": "1", "productCode": self.code,
             "provinceid": str(PROVINCE), "customerid": "", "isverify": "0",
             "platform": "1",
             # SiteId đúng từng web, xác nhận từ JS công khai trên CDN
             # 31/12/2026: TopZone siteId "16"/os WebTZ, TGDD siteid "1"/
             # os WebTGDD, DMX siteid "2"/os WebDMX. Thiếu header này
             # server trả errorCode 1008 "SiteId không hợp lệ".
             "siteid": SITES[self.site]["siteId"],
             "x-site-id": SITES[self.site]["siteId"],
             "os": SITES[self.site]["os"], "deviceid": self.device_id, "devicetoken": "", "accesstoken": ""}
        if json_body: h["Content-Type"] = "application/json; charset=utf-8"
        return h
    def cookie_names(self):
        return sorted(self.client.cookies)
    def request(self, url, body=None, timeout=None, attempts=None):
        # Timeout ngắn + ít lần thử/lượt (01/01/2027 16:30): nhóm
        # lỗi/rỗng còn được thử lại ở cuối lần đồng bộ bằng biến thể
        # đại diện khác, nên không cần mỗi lượt gọi tự thử 3 lần x
        # 20s làm cả họ sản phẩm treo hàng phút.
        timeout = timeout or CART_TIMEOUT
        data = json.dumps(body).encode() if body is not None else None
        method = "POST" if body is not None else "GET"
        limiter = _cart_limiter(self.site)
        attempts = CART_ATTEMPTS if attempts is None else max(1, attempts)
        last = None
        for attempt in range(attempts):
            # Chờ chỗ/nghỉ quá tải ở ngoài, chỉ giữ chỗ trong lúc
            # thật sự gọi mạng. Bộ giới hạn tách theo từng web nên
            # web này quá tải không làm web kia đứng theo.
            limiter.acquire()
            started = time.monotonic()
            try:
                status, raw, resp_headers = self.client.request(
                    method, url,
                    headers=self.headers(body is not None),
                    body=data, timeout=timeout)
            except Exception as e:
                _outcome = "timeout" if _is_timeout_error(e) else "error"
                _latency = time.monotonic() - started
                limiter.release(_outcome, _latency)
                _record_endpoint(url, _outcome, _latency)
                last = e
                if attempt + 1 < attempts:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise last
            if status in (429, 503):
                _latency = time.monotonic() - started
                limiter.release("overload", _latency,
                                retry_after=_retry_after(resp_headers))
                _record_endpoint(url, "overload", _latency)
                last = RuntimeError(f"HTTP {status} quá tải")
                if attempt + 1 < attempts:
                    continue
                raise last
            if status >= 400:
                _latency = time.monotonic() - started
                limiter.release("http_error", _latency)
                _record_endpoint(url, "http_error", _latency)
                return status, raw.decode("utf-8", "ignore")[:3000]
            _latency = time.monotonic() - started
            limiter.release("ok", _latency)
            _record_endpoint(url, "ok", _latency)
            txt = raw.decode("utf-8", "ignore")
            return status, json.loads(txt) if txt.strip() else None
        raise last
    def clone(self):
        """Phiên con cho lưới kỳ hạn x % của CÙNG sản phẩm: kết nối
        riêng để chạy song song an toàn, nhưng cùng deviceId + cookie
        giỏ đã init nên server vẫn thấy đúng giỏ của sản phẩm này."""
        other = CartSession(self.site, self.code)
        other.device_id = self.device_id
        other.client = _PersistentHTTP(dict(self.client.cookies))
        return other
    def init_cart(self, model_code, sale_program_id, inventory_status_id=1):
        # Đúng JS trang /tra-cham-tai-chinh: modelCode là CHUỖI (lấy từ
        # searchParams), saleProgramId là SỐ (Number(...)), kèm
        # customerProfile/addressReceiver/profileReceiver rỗng khi chưa
        # đăng nhập (gender UNKNOWN=2, entityTypeId=-1).
        # Test 31/12/2026 14:29 server trả 400 cả 3 web:
        #   "request: The request field is required" +
        #   "$.products[0].modelCode could not be converted to System.String"
        # -> modelCode gửi str(), và gửi thêm bản sao body trong trường
        # "request" (server bind cả request lẫn products ở cấp trên;
        # trường thừa ở cấp trên được bỏ qua nếu không dùng).
        inner = {
            "customerProfile": {"customerId": 0, "fullName": "", "gender": 2,
                                "phoneNumber": "", "versionCode": ""},
            "addressReceiver": {"shipAddressId": 0, "entityTypeId": -1,
                                "versionCode": "", "provinceId": PROVINCE,
                                "districtId": 0, "wardId": 0, "address": "",
                                "lat": 0, "lng": 0},
            "profileReceiver": {"receiverId": 0, "entityTypeId": -1,
                                "versionCode": "", "phoneNumber": "",
                                "gender": 2, "fullName": ""},
            "IsNeedCheckout": False, "cartType": 1, "products": [{
                "modelCode": str(model_code or ""), "sellerId": 0,
                "productCode": self.code,
                "inventoryStatusId": int(inventory_status_id or 1),
                "quantity": 1,
                "saleProgramId": int(sale_program_id or 0), "productType": 1,
                "promotionOptions": []}]}
        body = dict(inner); body["request"] = inner
        return self.request(SITES[self.site]["cart"] + "/installment/Financial/get", body)

def http_get_json(url, site, product_code="", timeout=None, session=None):
    sess = session or CartSession(site, product_code)
    return sess.request(url, timeout=timeout)

def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _is_zero_interest_package(x):
    """Gói 0% thật: lãi suất API trả là số 0. Thiếu lãi suất không
    phải 0% (không suy đoán), gói lãi >0 bị bỏ theo anh chốt
    01/01/2027 11:13."""
    rate = (x or {}).get("interest")
    return (isinstance(rate, (int, float)) and not isinstance(rate, bool)
            and abs(rate) <= 1e-9)


def _zero_interest_packages(p):
    return [x for x in ((p or {}).get("packages") or [])
            if _is_zero_interest_package(x)]


def _installment_price_from_packages(pkgs):
    """Giá trả chậm web dùng để tính gói (installmentPrice), lấy mức
    xuất hiện nhiều nhất trong các gói. Giá này có thể KHÁC giá hiển
    thị/khuyến mại: vd OPPO Find X10 Pro Max 16GB/512GB ngày
    01/01/2027 giá hiển thị 46.900.000đ nhưng web ghi giá/khuyến mại
    đó không áp dụng trả chậm đặc biệt, gói 0% tính trên
    49.900.000đ. Không có trường này thì trả None, không suy đoán."""
    counts = {}
    for x in pkgs or []:
        v = _num((x or {}).get("installmentPrice"))
        if v and v > 0:
            counts[int(v)] = counts.get(int(v), 0) + 1
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]


def _only_zero_interest_product(p):
    """Bản sao sản phẩm chỉ còn gói 0% (đối tác/kỳ hạn/trả trước tối
    thiểu tính lại từ gói 0%); không còn gói 0% thì trả None."""
    pkgs = _zero_interest_packages(p)
    if not pkgs:
        return None
    out = dict(p)
    out["packages"] = [dict(x) for x in pkgs]
    inst_price = _installment_price_from_packages(pkgs)
    if inst_price:
        out["installmentPrice"] = inst_price
    out["partners"] = sorted({x["partner"] for x in pkgs if x.get("partner")})
    terms = {}
    for x in pkgs:
        if x.get("partner") and x.get("months"):
            terms.setdefault(x["partner"], [])
            if x["months"] not in terms[x["partner"]]:
                terms[x["partner"]].append(x["months"])
    out["terms"] = {k: sorted(v) for k, v in terms.items()}
    out["termsAll"] = sorted({x["months"] for x in pkgs if x.get("months")})
    downs = [x["downPercent"] for x in pkgs
             if x.get("downPercent") is not None]
    if downs:
        out["downPaymentPercent"] = min(downs)
    else:
        out.pop("downPaymentPercent", None)
    out["interest"] = 0
    return out


def parse_packages(payload):
    """Trích gói theo đúng tên trường thật web trả (test 31/12/2026 14:47:
    feature trả packageId/packageName/companyId/companyName/paymentMonth/
    percentInstallment/prepaidPercent/prepaymentAmount/payPerMonth/
    flatRate/totalInstallment/totalPay/diffAmount/installmentPrice).
    Dùng chung cho feature và getlistcompanyresult."""
    pkgs, seen = [], set()
    def walk(x):
        if isinstance(x, dict):
            partner = x.get("companyName") or x.get("partnerName")
            month = _num(x.get("paymentMonth") or x.get("month"))
            if partner and month and 1 <= month <= 60:
                down = _num(x.get("prepaidPercent"))
                if down is None and _num(x.get("percentInstallment")):
                    down = _num(x.get("percentInstallment"))
                pkg = {"partner": str(partner).strip(),
                       "companyId": x.get("companyId"),
                       "months": int(month), "downPercent": down,
                       "interest": _num(x.get("flatRate")),
                       "monthly": _num(x.get("payPerMonth")),
                       "downAmount": _num(x.get("prepaymentAmount") or x.get("prepaidAmount")),
                       "packageId": x.get("packageId"),
                       "packageName": x.get("packageName"),
                       "installmentPrice": _num(x.get("installmentPrice")),
                       "totalInstallment": _num(x.get("totalInstallment")),
                       "totalPay": _num(x.get("totalPay")),
                       "diffAmount": _num(x.get("diffAmount")),
                       "featureType": x.get("featureType")}
                key = (pkg["partner"], pkg["months"], pkg["downPercent"],
                       pkg["monthly"], pkg["packageId"])
                if key not in seen:
                    seen.add(key); pkgs.append(pkg)
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(payload)
    return pkgs

def _options(payload, keys, lo, hi):
    """Lấy danh sách lựa chọn từ prepaid/months: data là list {percent,money}
    (prepaid, theo JS) hoặc list kỳ hạn; chỉ nhận số trong khoảng hợp lệ."""
    out = set()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if str(k).lower() in keys and _num(v) is not None and lo <= v <= hi:
                    out.add(int(v))
                walk(v)
        elif isinstance(x, list):
            for v in x:
                if _num(v) is not None and lo <= v <= hi: out.add(int(v))
                walk(v)
    walk((payload or {}).get("data") if isinstance(payload, dict) else payload)
    return sorted(out)

_COMPANY_CACHE = {}
_COMPANY_EMPTY_UNTIL = {}
_COMPANY_FETCH_LOCK = threading.Lock()
# Cách gọi getlistcompanyresult đã trả gói theo từng web trong cùng
# lần đồng bộ ("-1" = tất cả đối tác, "1,2,3" = danh sách ID, hoặc
# 1 ID đối tác). Nhớ lại để khỏi dò "-1 -> tất cả ID -> từng đối
# tác" cho từng sản phẩm (mỗi lần dò hụt là 1 lượt gọi thừa x 3.774
# mức giá). Cách đã nhớ mà lần này trả rỗng thì vẫn dò lại đầy đủ,
# không kết luận sản phẩm không có gói.
_MODE_CACHE = {}
def company_ids(site, product_code="", session=None):
    """Lấy CompanyId từ financial-partners/get (server đòi CompanyIdList).

    Chỉ 1 luồng gọi lấy danh sách cho mỗi web (các luồng khác chờ
    dùng chung kết quả); kết quả rỗng do lỗi chỉ nhớ 60 giây rồi
    thử lại, không "đầu độc" cache cả lần đồng bộ như bản cũ."""
    with _CACHE_LOCK:
        if _COMPANY_CACHE.get(site):
            return list(_COMPANY_CACHE[site])
        if time.monotonic() < _COMPANY_EMPTY_UNTIL.get(site, 0):
            return []
    with _COMPANY_FETCH_LOCK:
        with _CACHE_LOCK:
            if _COMPANY_CACHE.get(site):
                return list(_COMPANY_CACHE[site])
            if time.monotonic() < _COMPANY_EMPTY_UNTIL.get(site, 0):
                return []
        return _company_ids_fetch(site, product_code, session)

def _company_ids_fetch(site, product_code="", session=None):
    ids = []
    try:
        st, payload = http_get_json(SITES[site]["cart"] + FIN_ENDPOINTS["partners"], site, product_code, session=session)
        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    lk = re.sub(r"[^a-z0-9]", "", str(k).lower())
                    if lk in ("companyid", "financialcompanyid", "partnerid") and _num(v):
                        ids.append(int(v))
                    elif lk == "id" and _num(v) and any("name" in str(kk).lower() for kk in x):
                        ids.append(int(v))
                    walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
        if st == 200: walk(payload)
    except Exception:
        pass
    ids = sorted({i for i in ids if i > 0})
    with _CACHE_LOCK:
        if ids:
            _COMPANY_CACHE[site] = ids
        else:
            _COMPANY_EMPTY_UNTIL[site] = time.monotonic() + 60
        return list(ids)

_GRID_CACHE = {}
_GRID_INFLIGHT = {}

def _program_signature(feature_pkgs, percents, months):
    """Chữ ký điều khoản chương trình trả góp đang chạy của 1 biến thể:
    gói nổi bật (đối tác/kỳ hạn/% trả trước/lãi) + danh sách % trả
    trước + danh sách kỳ hạn web trả tươi.

    Không đưa packageId vào chữ ký: đó là mã nội bộ của gói, có thể
    khác theo biến thể/sản phẩm dù điều khoản giống hệt. Hai biến
    thể cùng họ + cùng saleProgramId mà chữ ký này giống hệt thì
    chương trình gói giống nhau, chỉ khác giá -> tiền trả trước/
    tiền tháng tính lại theo giá, không cần lấy lại lưới kỳ hạn x %.
    Chữ ký khác (vd giá qua ngưỡng làm đổi kỳ hạn/%, hoặc gói bị
    off) thì bắt buộc lấy lưới riêng cho biến thể đó.
    """
    return (tuple(sorted(
                (str(x.get("partner")), x.get("months"),
                 x.get("downPercent"), x.get("interest"))
                for x in feature_pkgs or [])),
            tuple(percents or []), tuple(months or []))

def _fetch_program_state(site, product_code, model_code=None,
                         sale_program_id=None, inventory_status_id=1,
                         session=None):
    """Kiểm tra tươi chương trình gói mà CHƯA lấy lưới kỳ hạn x %:
    initCart + feature + prepaid + months (4 lượt gọi).

    Trả trạng thái đầy đủ để fetch_packages() tiếp tục lấy lưới
    trong cùng phiên nếu chương trình khác đại diện, khỏi gọi lại
    4 lượt này lần thứ hai cho cùng một mức giá.
    """
    sess = session or CartSession(site, product_code)
    init_status, init_payload = sess.init_cart(
        model_code, sale_program_id, inventory_status_id)
    cart = SITES[site]["cart"]
    def get(name, params=None):
        url = cart + FIN_ENDPOINTS[name]
        if params:
            url += "?" + urllib.parse.urlencode(params)
        return sess.request(url)
    fst, feature = get("feature")
    feature_pkgs = parse_packages(feature) if fst == 200 else []
    pst, prepaid = get("prepaid")
    mst, months_payload = get(
        "months", {"InventoryStatusId": 1, "IsSpecialBrief": -1,
                   "CateCode": -1})
    raw_percents = _options(prepaid, {"percent", "prepaidpercent"}, 0, 90)
    raw_months = _options(months_payload,
                          {"month", "months", "paymentmonth", "value"},
                          3, 36)
    # Không đoán 20%/12 tháng khi prepaid/months lỗi/rỗng: chỉ dùng
    # lựa chọn web trả tươi, hoặc suy ra từ gói feature thật. Thiếu
    # cả hai mà chưa xác nhận no-program thì fetch_packages báo lỗi
    # để thử lại, tránh lấy/hiển thị gói không chắc điều khoản.
    percents = raw_percents or sorted(
        {int(x["downPercent"]) for x in feature_pkgs
         if x.get("downPercent") is not None})
    months = raw_months or sorted(
        {x["months"] for x in feature_pkgs if x.get("months")})
    # Xác nhận không có chương trình: cả 3 lượt gọi tươi đều thành
    # công (200) và đều rỗng (không gói nổi bật, không % trả trước,
    # không kỳ hạn) thì lưới không thể có gói. Chỉ cần 1 lượt lỗi
    # hoặc còn %/kỳ hạn là vẫn gọi lưới như cũ, không suy đoán.
    no_program = (fst == 200 and pst == 200 and mst == 200
                  and not feature_pkgs and not raw_percents
                  and not raw_months)
    return {
        "site": site, "productCode": str(product_code or ""),
        "session": sess, "initStatus": init_status,
        "initPayload": init_payload,
        "featureStatus": fst, "feature": feature,
        "featurePackages": feature_pkgs,
        "prepaidStatus": pst, "prepaid": prepaid,
        "monthsStatus": mst, "monthsPayload": months_payload,
        "rawPercents": raw_percents, "rawMonths": raw_months,
        "percents": percents, "months": months,
        "noProgram": no_program,
        "signature": _program_signature(feature_pkgs, percents, months),
    }

def probe_program(site, product_code, model_code=None, sale_program_id=None,
                  inventory_status_id=1):
    """Chữ ký chương trình tươi của 1 biến thể (xem
    _fetch_program_state). Giữ hàm này cho tương thích/test."""
    return _fetch_program_state(
        site, product_code, model_code, sale_program_id,
        inventory_status_id)["signature"]

def _shared_grid_copy(grid):
    """Bản sao lưới dùng chung: bỏ mã/tên gói nội bộ của sản phẩm
    đã lấy lưới gốc, giữ đúng đối tác/kỳ hạn/%/lãi/số tiền theo giá.
    Giao diện/bản web không dùng packageId/packageName."""
    out = []
    for x in grid or []:
        y = dict(x)
        y["packageId"] = None
        y["packageName"] = None
        out.append(y)
    return out

def fetch_packages(site, product_code, model_code=None, sale_program_id=None,
                   inventory_status_id=1, session=None, steps=None,
                   product_price=None, meta=None, prepared=None):
    """Luồng đúng JS trang trả chậm (chốt 31/12/2026):
    initCart -> feature (gói nổi bật thật, nguồn chính) + prepaid + months,
    rồi getlistcompanyresult theo TỪNG kỳ hạn/% trả trước cụ thể:
    JS gọi {Month: term, Percent: percent, PackageId: -1,
    CompanyIdList: [partnerId]} (partnerId -1 = tất cả).
    Bản cũ gọi Month=0/Percent=0 nên trả 0 gói.

    prepared là trạng thái từ _fetch_program_state() của chính sản
    phẩm này (khi probe thấy chương trình khác đại diện): tiếp tục
    lấy lưới trong cùng phiên, không gọi lại init/feature/prepaid/
    months. Lưới chỉ dùng chung trong cùng lần đồng bộ sau khi đã
    kiểm tra tươi feature/prepaid/months của sản phẩm này và khóa
    gồm saleProgramId + chữ ký điều khoản tươi + giá + % + kỳ hạn;
    gói/%/tháng bị off sẽ làm chữ ký/khóa đổi -> lấy lưới mới.
    """
    if (prepared and prepared.get("site") == site
            and prepared.get("productCode") == str(product_code or "")):
        state = prepared
        sess = state["session"]
    else:
        state = _fetch_program_state(
            site, product_code, model_code, sale_program_id,
            inventory_status_id, session=session)
        sess = state["session"]
    if steps is not None:
        steps["initCart"] = {
            "status": state["initStatus"],
            "body": str(state["initPayload"])[:3000],
            "cookies": sess.cookie_names(),
            "prepared": bool(prepared)}
    cart = SITES[site]["cart"]
    feature = state["feature"]
    feature_pkgs = state["featurePackages"]
    pkgs = [dict(x) for x in feature_pkgs]
    percents, months = state["percents"], state["months"]
    no_program = state["noProgram"]
    if steps is not None:
        steps["feature"] = {"status": state["featureStatus"],
                            "count": len(feature_pkgs),
                            "packages": feature_pkgs[:8],
                            "rawHead": str(feature)[:3000]}
        steps["prepaid"] = {"status": state["prepaidStatus"],
                            "percents": percents,
                            "rawHead": str(state["prepaid"])[:1500]}
        steps["months"] = {"status": state["monthsStatus"],
                           "months": months,
                           "rawHead": str(state["monthsPayload"])[:1500]}
    if not no_program and (not percents or not months):
        raise RuntimeError(
            "prepaid/months rỗng hoặc lỗi và feature không đủ điều "
            "khoản để suy ra lưới; không đoán %/kỳ hạn")
    combos = [(m, pc) for m in months for pc in percents]
    # Khóa dùng chung lưới: cùng web + cùng chương trình bán + cùng
    # điều khoản feature tươi + cùng GIÁ TRẢ CHẬM + cùng %/kỳ hạn.
    # Giá trả chậm (installmentPrice trong gói feature tươi) có thể
    # khác giá hiển thị/khuyến mại (OPPO Find X10 Pro Max 01/01/2027:
    # hiển thị 46,9 triệu, gói 0% tính trên 49,9 triệu) nên khóa phải
    # theo giá trả chậm, không theo giá hiển thị; hai sản phẩm cùng
    # giá hiển thị nhưng khác giá trả chậm mà dùng chung lưới sẽ lẫn
    # số tiền. Thiếu saleProgramId/giá thì quay về khóa chặt theo bộ
    # packageId cũ.
    price_key = _installment_price_from_packages(feature_pkgs)
    effective_price = price_key or product_price
    if (feature_pkgs and effective_price
            and sale_program_id not in (None, 0, "")):
        cache_key = ("program", site, str(sale_program_id),
                     state["signature"], effective_price)
    elif feature_pkgs and (product_price or price_key):
        cache_key = ("packages", site,
                     tuple(sorted(str(x.get("packageId"))
                                  for x in feature_pkgs)),
                     price_key, product_price,
                     tuple(percents), tuple(months))
    else:
        cache_key = None

    def compute_grid():
        # Danh sách đối tác chỉ lấy khi thật cần (chưa biết cách gọi
        # hoặc cách gọi là từng đối tác); đã nhớ cách gọi "-1"/danh
        # sách ID thì khỏi tốn 1 lượt gọi cho mỗi sản phẩm.
        _ids = [None]
        def get_ids():
            if _ids[0] is None:
                _ids[0] = company_ids(site, product_code, session=sess)
            return _ids[0]
        def company_result(month, percent, company_list, session=None):
            params = {"Month": month, "Percent": percent, "PackageId": -1,
                      "ProductCode": product_code,
                      "InventoryStatusId": inventory_status_id or 1,
                      "CompanyIdList": company_list}
            url = (cart + FIN_ENDPOINTS["companyResult"] + "?"
                   + urllib.parse.urlencode(params))
            # Lưới: timeout ngắn + 1 lần thử/lượt; tổ hợp lỗi được
            # thử lại riêng ở company_results_parallel, không hỏng
            # cả họ như bản trước (1 timeout = lấy lại toàn bộ lưới).
            status, pl = (session or sess).request(
                url, timeout=GRID_TIMEOUT, attempts=1)
            return parse_packages(pl) if status == 200 else []
        def company_result_retry(month, percent, company_list):
            """Dò cách gọi: lỗi mạng thử lại 1 lần rồi mới báo lỗi,
            tránh kết luận nhầm cách gọi/lưới rỗng vì 1 lượt timeout."""
            last = None
            for _round in range(2):
                try:
                    return company_result(month, percent, company_list)
                except Exception as e:
                    last = e
            raise last
        def company_results_parallel(todo):
            """todo=[(month,percent,company_list)]: tối đa GRID_WORKERS
            luồng con, mỗi luồng một phiên clone của cùng sản phẩm.
            Tổng lượt gọi vẫn bị bộ giới hạn thích ứng của web chặn.
            Tổ hợp lỗi được cô lập và chỉ thử lại đúng tổ hợp đó tối
            đa GRID_COMBO_ROUNDS vòng; còn lỗi sau các vòng thì báo
            lỗi để họ vào vòng thử lại cuối lần như cũ (không kết
            luận thiếu gói, không cache lưới thiếu)."""
            pending = list(todo)
            out, last_err = [], None
            for _round in range(GRID_COMBO_ROUNDS):
                if not pending:
                    break
                failed = []
                _clones = {}
                _clones_lock = threading.Lock()
                def one(item):
                    m, pc, cl = item
                    # Mỗi luồng con giữ 1 clone/kết nối HTTPS dùng lại
                    # cho mọi tổ hợp của lưới, thay vì clone + bắt tay
                    # TLS lại cho từng tổ hợp.
                    with _clones_lock:
                        clone = _clones.get(threading.get_ident())
                        if clone is None:
                            clone = sess.clone() if hasattr(sess, "clone") else sess
                            _clones[threading.get_ident()] = clone
                    try:
                        return item, company_result(m, pc, cl,
                                                    session=clone), None
                    except Exception as e:
                        return item, [], e
                if GRID_WORKERS <= 1 or len(pending) == 1:
                    results = [one(item) for item in pending]
                else:
                    with concurrent.futures.ThreadPoolExecutor(
                            max_workers=GRID_WORKERS) as ex:
                        results = list(ex.map(one, pending))
                for item, got, err in results:
                    if err is None:
                        out += got
                    else:
                        failed.append(item)
                        last_err = err
                pending = failed
            if pending:
                raise RuntimeError(
                    f"{len(pending)} tổ hợp kỳ hạn/% lỗi sau "
                    f"{GRID_COMBO_ROUNDS} vòng thử lại: {last_err}")
            return out
        grid, mode, calls = [], None, 0
        # Thử cách gọi đã thành công ở sản phẩm trước cùng web trước
        # (khỏi dò lại từng sản phẩm); cách đã nhớ trả rỗng thì dò
        # tiếp đầy đủ: -1 (tất cả, mặc định JS), tất cả ID, từng đối tác.
        with _CACHE_LOCK:
            remembered = _MODE_CACHE.get(site)
        candidates = []
        if remembered:
            candidates.append(remembered)
        candidates.append("-1")
        # Dò cách gọi ở tổ hợp dễ có gói nhất (gần 12 tháng/trả
        # trước 20%) thay vì tổ hợp đầu lưới (thường kỳ hạn ngắn/
        # trả trước 0% có thể thật sự không có gói): tìm đúng cách
        # gọi sớm hơn và đỡ kết luận nhầm lưới rỗng.
        done_combo = min(
            combos,
            key=lambda c: (abs(c[0] - 12) * 10 + abs(c[1] - 20), c))
        tried = set()
        def probe_candidates(cands, combo):
            nonlocal calls
            for company_list in cands:
                if not company_list or company_list in tried:
                    continue
                tried.add(company_list)
                calls += 1
                got = company_result_retry(combo[0], combo[1],
                                           company_list)
                if got:
                    return company_list, got
            return None, []
        mode, got = probe_candidates(candidates, done_combo)
        grid += got
        if not mode:
            # Cách gọi đã nhớ/-1 đều rỗng: mới lấy danh sách đối tác
            # để dò tiếp tất cả ID rồi từng đối tác.
            ids = get_ids()
            more = []
            if ids:
                more.append(",".join(str(i) for i in ids))
                more.extend(str(i) for i in ids)
            mode, got = probe_candidates(more, done_combo)
            grid += got
        if not mode and len(combos) > 1:
            # Tổ hợp dò đầu có thể thật sự không có gói trong khi tổ
            # hợp khác có: thử thêm hai đầu lưới bằng cách gọi đã
            # nhớ/-1 trước khi kết luận lưới rỗng.
            for probe_combo in (combos[0], combos[-1]):
                if probe_combo == done_combo:
                    continue
                for company_list in ([remembered] if remembered else []) + ["-1"]:
                    if not company_list:
                        continue
                    calls += 1
                    got = company_result_retry(probe_combo[0],
                                               probe_combo[1],
                                               company_list)
                    if got:
                        mode = company_list; grid += got
                        done_combo = probe_combo
                        break
                if mode:
                    break
        if mode:
            with _CACHE_LOCK:
                _MODE_CACHE[site] = mode
            if mode not in ("-1",) and "," not in mode:
                # Chỉ 1 đối tác trả gói: phải gọi từng đối tác, giới hạn tổng lượt
                ids = get_ids()
                todo = [(m, pc, str(i)) for (m, pc) in combos for i in ids]
                todo = [t for t in todo
                        if not (t[0] == done_combo[0]
                                and t[1] == done_combo[1]
                                and t[2] == mode)]
                calls += len(todo)
                grid += company_results_parallel(todo)
            else:
                todo = [(m, pc, mode) for (m, pc) in combos
                        if (m, pc) != done_combo]
                calls += len(todo)
                grid += company_results_parallel(todo)
        return grid, mode, calls

    grid, mode, calls, shared_grid = [], None, 0, False
    if no_program:
        grid, mode, calls = [], "skip-no-program", 0
    elif cache_key is None:
        grid, mode, calls = compute_grid()
    else:
        # Single-flight: nhiều họ cùng chương trình/giá/điều khoản
        # đang cần cùng một lưới thì chỉ một luồng lấy lưới, các
        # luồng còn lại chờ dùng chung kết quả tươi của lần đồng bộ
        # này thay vì cùng gọi trùng hàng chục lượt. Lưới rỗng/lỗi
        # không cache/chia sẻ: luồng chờ sẽ tự lấy riêng để không
        # kết luận nhầm sản phẩm không có gói.
        while True:
            with _CACHE_LOCK:
                cached = _GRID_CACHE.get(cache_key)
                if cached:
                    grid = _shared_grid_copy(cached)
                    mode, calls, shared_grid = "shared-grid", 0, True
                    break
                event = _GRID_INFLIGHT.get(cache_key)
                if event is None:
                    event = threading.Event()
                    _GRID_INFLIGHT[cache_key] = event
                    owner = True
                else:
                    owner = False
            if owner:
                try:
                    grid, mode, calls = compute_grid()
                    if grid:
                        with _CACHE_LOCK:
                            _GRID_CACHE[cache_key] = [dict(x) for x in grid]
                    break
                finally:
                    with _CACHE_LOCK:
                        _GRID_INFLIGHT.pop(cache_key, None)
                    event.set()
            if not event.wait(timeout=600):
                grid, mode, calls = compute_grid()
                break
    # Khử trùng theo điều khoản hiển thị, không theo packageId nội bộ:
    # web có thể trả cùng một gói với nhiều packageId, làm danh sách
    # "tất cả gói" phình và đếm trùng dù giá/đối tác không sai.
    seen = {(x["partner"], x["months"], x["downPercent"],
             x["interest"], x.get("installmentPrice")) for x in pkgs}
    for x in grid:
        k = (x["partner"], x["months"], x["downPercent"],
             x["interest"], x.get("installmentPrice"))
        if k not in seen:
            seen.add(k); pkgs.append(x)
    pkgs.sort(key=lambda x: (x["partner"], x["months"],
                             x["downPercent"] or 0))
    confirmed_empty = bool(no_program and not pkgs)
    if steps is not None:
        steps["companyResult"] = {"count": len(grid), "mode": mode,
                                  "calls": calls,
                                  "combos": len(combos),
                                  "sharedGrid": shared_grid,
                                  "confirmedEmpty": confirmed_empty}
        steps["packages"] = pkgs[:8]
    if meta is not None:
        meta["signature"] = state["signature"]
        meta["confirmedEmpty"] = confirmed_empty
        meta["retryable"] = bool(not pkgs and not confirmed_empty)
        meta["gridMode"] = mode
        meta["gridCalls"] = calls
        meta["gridCombos"] = len(combos)
        meta["sharedGrid"] = shared_grid
        meta["noProgram"] = no_program
    return pkgs, feature

SITE_BY_SOURCE = {v["source"]: k for k, v in SITES.items()}

def _valid_package(x, price, list_price=None):
    """Gói có khớp giá tính trả chậm của sản phẩm không: trả trước
    ≈ % x giá trả chậm và tiền tháng ≈ vay*(1+lãi phẳng%/tháng*số
    tháng)/số tháng (làm tròn 500). Lệch hẳn = gói của sản phẩm khác
    lẫn vào, loại bỏ.

    Sửa 01/01/2027 21:40 (anh báo OPPO Find X10 Pro Max không có
    trong tool): giá hiển thị/khuyến mại 46.900.000đ nhưng web ghi
    giá đó không áp dụng trả chậm đặc biệt, gói 0% tính trên giá trả
    chậm 49.900.000đ (installmentPrice). Bản cũ kiểm số tiền gói
    theo giá hiển thị nên loại sạch gói 0% thật, sản phẩm bị lọc
    khỏi dữ liệu. Nay kiểm theo installmentPrice của chính gói;
    vẫn chặn gói lẫn từ máy khác bằng tỉ lệ hợp lý so với giá hiển
    thị/giá niêm yết (gói máy 40 triệu lẫn sang máy 8 triệu vẫn bị
    loại), trừ khi giá trả chậm khớp giá niêm yết web trả."""
    import math
    if not x.get("partner") or not (1 <= (x.get("months") or 0) <= 60):
        return False
    ref = _num(x.get("installmentPrice")) or price
    if not ref:
        return True
    if price and ref != price:
        matches_list = bool(
            list_price and abs(ref - list_price)
            <= max(10000, list_price * 0.02))
        if not matches_list and not (0.4 <= ref / price <= 3.0):
            return False
    pct = x.get("downPercent")
    if pct is None and x.get("downAmount") is not None:
        pct = x["downAmount"] / ref * 100
    if pct is None:
        return not (x.get("downAmount") or 0) > ref
    if pct < 0 or pct > 95:
        return False
    if x.get("downAmount") is not None and abs(
            x["downAmount"] - ref * pct / 100) > max(10000, ref * 0.02):
        return False
    if x.get("monthly") is not None and x.get("interest") is not None:
        down = round(ref * pct / 100 / 1000) * 1000
        loan = max(ref - down, 0)
        expected = math.ceil(
            loan * (1 + x["interest"] / 100 * x["months"])
            / x["months"] / 500) * 500
        if abs(x["monthly"] - expected) > max(2000, expected * 0.04):
            return False
    return True

def _apply_packages(p, pkgs):
    valid = [x for x in (pkgs or [])
             if _valid_package(x, p.get("price"), p.get("listPrice"))]
    pkgs, seen_terms = [], set()
    for x in valid:
        k = (x.get("partner"), x.get("months"), x.get("downPercent"),
             x.get("interest"), x.get("installmentPrice"))
        if k not in seen_terms:
            seen_terms.add(k); pkgs.append(x)
    if not pkgs:
        return
    p["packages"] = [dict(x) for x in pkgs]
    inst_price = _installment_price_from_packages(pkgs)
    if inst_price:
        # Giữ riêng giá trả chậm cạnh giá hiển thị (p["price"]) để
        # giao diện/báo giá tính đúng số tiền gói, không tính lại
        # theo giá khuyến mại không áp dụng trả chậm.
        p["installmentPrice"] = inst_price
    else:
        p.pop("installmentPrice", None)
    p["partners"] = sorted({x["partner"] for x in pkgs})
    terms = {}
    for x in pkgs:
        terms.setdefault(x["partner"], [])
        if x["months"] not in terms[x["partner"]]:
            terms[x["partner"]].append(x["months"])
    p["terms"] = {k: sorted(v) for k, v in terms.items()}
    p["termsAll"] = sorted({x["months"] for x in pkgs})
    downs = [x["downPercent"] for x in pkgs if x.get("downPercent") is not None]
    if downs: p["downPaymentPercent"] = min(downs)
    rates = [x["interest"] for x in pkgs if x.get("interest") is not None]
    if rates: p["interest"] = rates[0]

def _recalc_packages(pkgs, price):
    """Tính lại số tiền của bộ gói chương trình theo GIÁ TRẢ CHẬM của
    biến thể khác (price ở đây là installmentPrice, có thể khác giá
    hiển thị/khuyến mại): trả trước = làm tròn nghìn (% x giá trả
    chậm), tiền tháng =
    ceil(vay*(1+lãi phẳng%/tháng*số tháng)/tháng/500)*500 — đúng công
    thức web trả và index.html đang dùng. Trả None nếu có gói thiếu
    %/lãi (không suy đoán, phải lấy lưới riêng cho biến thể đó)."""
    import math
    if not price or not pkgs:
        return None
    out = []
    for x in pkgs:
        pct, rate, months = x.get("downPercent"), x.get("interest"), x.get("months")
        if pct is None or rate is None or not months:
            return None
        down = round(price * pct / 100 / 1000) * 1000
        loan = max(price - down, 0)
        monthly = math.ceil(loan * (1 + rate / 100 * months) / months / 500) * 500
        y = dict(x)
        # Mã/tên gói nội bộ của biến thể đại diện không còn đúng cho
        # biến thể này; điều khoản/số tiền mới là phần hiển thị.
        y["packageId"] = None
        y["packageName"] = None
        y.update({"downAmount": down, "monthly": monthly,
                  "installmentPrice": price,
                  "totalInstallment": monthly * months,
                  "totalPay": down + monthly * months,
                  "diffAmount": monthly * months - loan})
        out.append(y)
    return out

def _checkpoint_today():
    return datetime.now(VN).strftime("%Y-%m-%d")

def _load_checkpoint(path):
    """Đọc checkpoint gói đã lấy trong CÙNG ngày (01/01/2027 16:30).

    Mỗi dòng: 1 mức giá đã kiểm tra xong {date, key:[site, họ,
    saleProgramId], codes, price, packages, confirmedEmpty}. Nhóm
    web đã xác nhận không có chương trình cũng được checkpoint để
    chạy lại cùng ngày không kiểm tra/thử lại vô ích. Sang ngày mới
    hoặc file hỏng thì bỏ toàn bộ (gói phải lấy tươi mỗi ngày,
    không dùng lại gói hôm trước). Trả dict (key, price) ->
    [(codes, packages, confirmed_empty)]."""
    out = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except Exception:
        return out
    today = _checkpoint_today()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if rec.get("date") != today or not (
                rec.get("packages") or rec.get("confirmedEmpty")):
            continue
        key = tuple(rec.get("key") or [])
        if len(key) != 3:
            continue
        price = rec.get("price")
        if isinstance(price, list):
            price = tuple(price)
        out.setdefault((key, price), []).append(
            (set(rec.get("codes") or []), rec.get("packages") or [],
             bool(rec.get("confirmedEmpty"))))
    return out

def clear_checkpoint(path=None):
    """Xóa checkpoint sau khi dữ liệu mới đã ghi thành công."""
    try:
        (path or CHECKPOINT_FILE).unlink()
    except Exception:
        pass

def _interleave_by_site(pending_items):
    """Xen kẽ họ sản phẩm của các web theo tỉ lệ số họ mỗi web.

    Danh sách gốc xếp TopZone trước Thế Giới Di Động nên các luồng
    đầu toàn họ TopZone: bộ giới hạn TopZone chậm/xuống thấp thì
    mọi luồng cùng chờ, trong khi Thế Giới Di Động ngồi không
    (ảnh 17:39 ngày 01/01/2027: 90 giây vẫn 0 mức giá xong). Xen
    kẽ theo tỉ lệ để cả hai web cùng chạy ngay từ đầu, thứ tự
    trong từng web giữ nguyên."""
    by_site = {}
    for item in pending_items:
        by_site.setdefault(item[0][0], []).append(item)
    if len(by_site) <= 1:
        return list(pending_items)
    ranked = []
    for site, items in by_site.items():
        for i, item in enumerate(items):
            ranked.append(((i + 0.5) / len(items), site, i, item))
    ranked.sort(key=lambda x: (x[0], x[1], x[2]))
    return [item for _r, _s, _i, item in ranked]

def enrich_installment(products, errors, workers=None, resume=True,
                       checkpoint_path=None):
    """Lấy gói chi tiết ĐANG CHẠY cho toàn bộ sản phẩm chính có mã.

    Cơ chế chốt 31/12/2026 18:31 theo anh dặn: mỗi lần đồng bộ
    (thứ 2 + thứ 6 07:30, bấm tay) đều lấy gói tươi từ web, KHÔNG dùng lại
    gói cũ trong data.json. Lý do: qua ngày/tháng gói có thể bị off
    1-2 mức trả trước hoặc số tháng dù giá/khuyến mại không đổi, nên
    chữ ký giá/chương trình không đủ để kết luận gói còn chạy.
    Sản phẩm được dựng mới mỗi lần quét và chỉ nhận gói lấy tươi;
    lấy lỗi/rỗng thì sản phẩm không có gói trong lần này (ghi lỗi),
    tuyệt đối không đắp gói cũ đã có thể bị off.

    Tối ưu chỉ trong cùng một lần đồng bộ (01/01/2027, anh hỏi biến
    thể có cùng gói chỉ khác giá không): KHÔNG phải lúc nào cũng giống
    hệt — biến thể có thể khác saleProgramId, và kỳ hạn/% trả trước có
    thể đổi theo mức giá (web có endpoint list-month-by-price). Vì vậy:
    - Gom theo họ biến thể (familyCode) + saleProgramId; mỗi mức giá
      trong họ vẫn được kiểm tra tươi chương trình (probe: feature +
      prepaid + months).
    - Chữ ký chương trình giống hệt biến thể đại diện -> dùng chung bộ
      gói tươi của đại diện, tính lại tiền theo giá biến thể, khỏi lấy
      lại lưới kỳ hạn x % (phần tốn thời gian nhất).
    - Chữ ký khác -> lấy lưới riêng cho mức giá đó, không suy đoán.
    - Lưới trong fetch_packages chỉ dùng chung trong cùng lần đồng
      bộ sau khi đã gọi tươi feature/prepaid/months của sản phẩm,
      khóa gồm saleProgramId + chữ ký điều khoản tươi + giá + % +
      kỳ hạn; nhiều họ cùng khóa thì single-flight một lượt lấy lưới.
    - Nhóm web xác nhận không có chương trình (feature/prepaid/
      months đều 200 và rỗng) không thử lại và được checkpoint
      cùng ngày; nhóm lỗi/rỗng chưa chắc chắn vẫn thử lại như cũ."""

    todo = [p for p in products if p.get("code")]
    for p in todo:
        # Xóa mọi gói/đối tác/kỳ hạn cũ dính trên sản phẩm trước khi lấy
        # tươi: web trả rỗng/lỗi thì sản phẩm để trống gói, không giữ
        # gói đã off của lần quét trước.
        for k in ("packages", "partners", "terms", "termsAll",
                  "downPaymentPercent", "interest", "installmentPrice"):
            p.pop(k, None)
    # Họ biến thể + chương trình -> các mức giá trong họ. Mức giá gồm
    # cả giá hiển thị và giá niêm yết: hai biến thể cùng giá khuyến
    # mại nhưng khác giá niêm yết có thể khác giá trả chậm
    # (installmentPrice) nên không gộp chung một lượt kiểm gói.
    families = {}
    for p in todo:
        site = SITE_BY_SOURCE.get(p["source"], "tgdd")
        fam = str(p.get("familyCode") or p.get("modelCode") or p["code"])
        key = (site, fam, p.get("saleProgramId"))
        price_key = (p.get("price"), p.get("listPrice"))
        families.setdefault(key, {}).setdefault(price_key, []).append(p)
    family_items = list(families.items())
    price_groups = sum(len(v) for _k, v in family_items)
    print(f"  gói trả góp: lấy tươi toàn bộ {len(todo)} sản phẩm "
          f"({len(family_items)} họ biến thể/chương trình, {price_groups} mức giá; "
          f"mỗi mức giá kiểm tra tươi chương trình, trùng chữ ký thì dùng "
          f"chung gói tính lại theo giá; không dùng lại gói cũ)", flush=True)
    workers = workers or PACKAGE_WORKERS
    print(f"  chạy song song thích ứng: {workers} họ sản phẩm cùng lúc, "
          f"lưới mỗi sản phẩm tối đa {GRID_WORKERS} luồng con; lượt gọi giỏ "
          f"TGDD bắt đầu {CART_START_CONCURRENCY} tăng dần tới "
          f"{MAX_CART_REQUESTS}, TopZone bắt đầu "
          f"{CART_START_CONCURRENCY_TZ} tăng dần tới "
          f"{MAX_CART_REQUESTS_TZ}, web nào quá tải thì web đó tự giảm "
          f"+ nghỉ. Kết nối HTTPS dùng lại, lưới trùng chương trình/giá "
          f"dùng chung trong lần chạy. Báo tiến độ mỗi "
          f"{HEARTBEAT_SECONDS} giây.", flush=True)
    # --- Checkpoint cùng ngày: tắt giữa chừng chạy lại tiếp tục ---
    checkpoint_path = checkpoint_path or CHECKPOINT_FILE
    checkpoint = _load_checkpoint(checkpoint_path) if resume else {}
    if not resume or not checkpoint:
        # Bắt đầu file checkpoint mới cho lần chạy này (file cũ của
        # ngày trước bị bỏ, gói hôm trước không dùng lại).
        try:
            checkpoint_path.write_text("", encoding="utf-8")
        except Exception:
            pass
    progress = {"groups_done": 0, "products_done": 0,
                "groups_this_run": 0, "phase": "kiểm tra gói",
                "started": time.monotonic()}
    progress_lock = threading.Lock()
    in_flight = {}
    resumed_groups = resumed_products = 0
    pending_items = []
    for key, price_map in family_items:
        remaining = {}
        for price, group in price_map.items():
            codes = {p["code"] for p in group}
            hit = None
            for rec_codes, rec_pkgs, rec_empty in checkpoint.get(
                    (key, price), []):
                if codes & rec_codes:
                    hit = (rec_pkgs, rec_empty)
                    break
            if hit is not None:
                for p in group:
                    _apply_packages(p, [dict(x) for x in hit[0]])
                resumed_groups += 1
                resumed_products += len(group)
            else:
                remaining[price] = group
        if remaining:
            pending_items.append((key, remaining))
    progress["groups_done"] = resumed_groups
    progress["products_done"] = resumed_products
    if resumed_groups:
        print(f"  tiếp tục từ checkpoint hôm nay: đã kiểm tra xong "
              f"{resumed_groups}/{price_groups} mức giá "
              f"({resumed_products}/{len(todo)} sản phẩm), "
              f"chỉ kiểm tra phần còn lại.", flush=True)
    ckpt_fh = None
    ckpt_warned = [False]
    ckpt_lock = threading.Lock()
    def checkpoint_group(key, group, pkgs, confirmed_empty=False):
        nonlocal ckpt_fh
        if not pkgs and not confirmed_empty:
            return
        # Ghi ngay khi từng mức giá xong (nhiều luồng cùng gọi):
        # khóa để các dòng checkpoint không lẫn nhau.
        with ckpt_lock:
            try:
                if ckpt_fh is None:
                    ckpt_fh = open(checkpoint_path, "a", encoding="utf-8")
                rec = {"date": _checkpoint_today(), "key": list(key),
                       "codes": [p["code"] for p in group],
                       "price": [group[0].get("price"),
                                 group[0].get("listPrice")],
                       "packages": pkgs,
                       "confirmedEmpty": bool(confirmed_empty)}
                ckpt_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                ckpt_fh.flush()
            except Exception as e:
                if not ckpt_warned[0]:
                    ckpt_warned[0] = True
                    print(f"  cảnh báo: không ghi được checkpoint ({e}); "
                          f"đồng bộ vẫn chạy tiếp.", flush=True)
    # --- Báo tiến độ định kỳ (heartbeat) ---
    heartbeat_stop = threading.Event()
    def heartbeat():
        while not heartbeat_stop.wait(HEARTBEAT_SECONDS):
            with progress_lock:
                gd = progress["groups_done"]
                pd = progress["products_done"]
                gr = progress["groups_this_run"]
                phase = progress["phase"]
                elapsed = time.monotonic() - progress["started"]
                oldest = None
                if in_flight:
                    started_at, label = min(in_flight.values())
                    oldest = (time.monotonic() - started_at, label)
            rate = (gr / elapsed * 60) if elapsed > 0 else 0
            left = max(0, price_groups - gd)
            eta = (left / rate) if rate > 0 else None
            snap = _cart_snapshot()
            eta_txt = (f"còn khoảng {eta:.0f} phút" if eta is not None and eta >= 1
                       else "còn dưới 1 phút" if eta is not None
                       else "chưa ước lượng được thời gian còn lại")
            oldest_txt = (f" | lâu nhất: {oldest[1]} ({oldest[0]:.0f}s)"
                          if oldest else "")
            cooldown_txt = (f" | đang nghỉ quá tải {snap['cooldown_left']:.0f}s"
                            if snap["cooldown_left"] > 0.5 else "")
            limit_txt = "/".join(
                f"{site}:{snap['by_site'][site]['limit']}"
                for site in ENABLED_SITES if site in snap["by_site"])
            print(f"  [{datetime.now(VN).strftime('%H:%M:%S')}] {phase}: "
                  f"{gd}/{price_groups} mức giá, {pd}/{len(todo)} sản phẩm "
                  f"({gd * 100 // max(1, price_groups)}%) | "
                  f"{rate:.1f} mức giá/phút, {eta_txt} | "
                  f"gọi giỏ {snap['ok']} ok, {snap['overload']} quá tải, "
                  f"{snap['timeout']} timeout, {snap['http_error'] + snap['error']} lỗi, "
                  f"trung bình {snap['avg_latency']:.1f}s/lượt, "
                  f"song song {limit_txt}{cooldown_txt}{oldest_txt}",
                  flush=True)
    heartbeat_thread = threading.Thread(target=heartbeat, daemon=True)
    heartbeat_thread.start()
    stats = {"full": 0, "reused": 0, "diff": 0, "shared_grid": 0,
             "confirmed_empty": 0, "grid_calls": 0, "grid_combos": 0}
    stats_lock = threading.Lock()
    def bump(key, amount=1):
        with stats_lock:
            stats[key] += amount
    def full_fetch(group, rep_index=0, prepared=None):
        p = group[min(rep_index, len(group) - 1)]
        site = SITE_BY_SOURCE.get(p["source"], "tgdd")
        meta = {}
        pkgs, _ = fetch_packages(site, p["code"], p.get("modelCode"),
                                 p.get("saleProgramId"),
                                 p.get("inventoryStatusId") or 1,
                                 product_price=p.get("price"), meta=meta,
                                 prepared=prepared)
        bump("full")
        if meta.get("sharedGrid"):
            bump("shared_grid")
        if meta.get("confirmedEmpty"):
            bump("confirmed_empty")
        bump("grid_calls", int(meta.get("gridCalls") or 0))
        bump("grid_combos", int(meta.get("gridCombos") or 0))
        return pkgs, meta.get("signature"), meta
    def job(key, price_map, on_result=None):
        """Xử lý 1 họ; mỗi mức giá xong báo ngay qua on_result để
        tiến độ/checkpoint cập nhật tức thì, không chờ cả họ."""
        subgroups = sorted(price_map.values(), key=len, reverse=True)
        label = (subgroups[0][0].get("name") or subgroups[0][0].get("code")
                 or "?")[:60] if subgroups else "?"
        with progress_lock:
            in_flight[id(price_map)] = (time.monotonic(), label)
        try:
            return _job_inner(key, subgroups, on_result)
        finally:
            with progress_lock:
                in_flight.pop(id(price_map), None)
    def _job_inner(key, subgroups, on_result=None):
        results, rep_pkgs, rep_sig = [], None, None
        rep_display_price = rep_installment_price = None
        def emit(group, pkgs, err, confirmed_empty):
            results.append((group, pkgs, err, confirmed_empty))
            if on_result is not None:
                on_result(key, group, pkgs, err, confirmed_empty)
        for i, group in enumerate(subgroups):
            p = group[0]
            try:
                if i == 0 or not rep_pkgs:
                    pkgs, sig, meta = full_fetch(group)
                    if pkgs and rep_pkgs is None:
                        rep_pkgs, rep_sig = pkgs, sig
                        rep_display_price = p.get("price")
                        rep_installment_price = (
                            _installment_price_from_packages(pkgs)
                            or rep_display_price)
                    emit(group, pkgs, None,
                         bool(meta.get("confirmedEmpty")))
                    continue
                site = SITE_BY_SOURCE.get(p["source"], "tgdd")
                state = _fetch_program_state(
                    site, p["code"], p.get("modelCode"),
                    p.get("saleProgramId"),
                    p.get("inventoryStatusId") or 1)
                # Tính lại theo GIÁ TRẢ CHẬM tươi của biến thể này
                # (installmentPrice trong gói feature), không theo
                # giá hiển thị/khuyến mại. Không biết giá trả chậm
                # của biến thể này mà đại diện có giá trả chậm khác
                # giá hiển thị thì không suy đoán: lấy lưới riêng.
                target_price = _installment_price_from_packages(
                    state.get("featurePackages"))
                if (not target_price
                        and rep_installment_price == rep_display_price):
                    target_price = p.get("price")
                recalc = (_recalc_packages(rep_pkgs, target_price)
                          if target_price
                          and state["signature"] == rep_sig else None)
                if recalc:
                    bump("reused")
                    emit(group, recalc, None, False)
                elif state["noProgram"]:
                    # Web xác nhận mức giá này không có chương trình:
                    # không lấy lưới/thử lại, ghi checkpoint cùng ngày.
                    bump("confirmed_empty")
                    emit(group, [], None, True)
                else:
                    # Chương trình khác theo giá (hoặc không tính lại
                    # được): lấy lưới riêng trong cùng phiên probe,
                    # không gọi lại init/feature/prepaid/months và
                    # không suy đoán gói.
                    bump("diff")
                    pkgs, _sig, meta = full_fetch(group, prepared=state)
                    emit(group, pkgs, None,
                         bool(meta.get("confirmedEmpty")))
            except Exception as e:
                emit(group, [], str(e)[:300], False)
        return results
    failed = []
    failed_lock = threading.Lock()
    def invalid_reason(group, pkgs):
        if not pkgs:
            return None
        inst_price = _installment_price_from_packages(pkgs)
        return (f"web trả {len(pkgs)} gói nhưng số tiền không khớp "
                f"giá hiển thị {group[0].get('price')} / giá niêm yết "
                f"{group[0].get('listPrice')} / giá trả chậm "
                f"{inst_price} (đã thử lại)")
    def handle_result(key, group, pkgs, err, confirmed_empty):
        # Chạy trong luồng họ sản phẩm ngay khi 1 mức giá xong:
        # tiến độ nhảy số và checkpoint ghi ngay, tắt giữa chừng
        # không mất phần vừa xong của họ đang chạy dở.
        with progress_lock:
            progress["groups_done"] += 1
            progress["groups_this_run"] += 1
            progress["products_done"] += len(group)
        valid_pkgs = [x for x in pkgs or []
                      if _valid_package(x, group[0].get("price"),
                                        group[0].get("listPrice"))]
        if err or (not valid_pkgs and not confirmed_empty):
            with failed_lock:
                failed.append((key, group,
                               err or invalid_reason(group, pkgs)))
        else:
            for p in group:
                _apply_packages(p, pkgs)
            checkpoint_group(key, group, pkgs, confirmed_empty)
    try:
        # Xen kẽ họ hai web theo tỉ lệ để cả TopZone lẫn Thế Giới
        # Di Động cùng chạy ngay từ đầu (xem _interleave_by_site).
        pending_items = _interleave_by_site(pending_items)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            futures = [ex.submit(job, key, price_map, handle_result)
                       for key, price_map in pending_items]
            for fut in concurrent.futures.as_completed(futures):
                fut.result()
        if failed:
            # Chỉ thử lại nhóm lỗi/rỗng CHƯA chắc chắn bằng biến thể
            # đại diện khác, lấy lưới đầy đủ, vẫn chỉ nhận gói tươi.
            # Nhóm web đã xác nhận không có chương trình không nằm
            # trong danh sách này.
            with progress_lock:
                progress["phase"] = (
                    f"thử lại {len(failed)} mức giá lỗi/rỗng chưa chắc chắn")
            print(f"  trả góp: thử lại {len(failed)} mức giá "
                  f"lỗi/rỗng chưa chắc chắn...",
                  flush=True)
            time.sleep(3)
            still = []
            def retry(item):
                key, group, old_err = item
                try:
                    pkgs, _sig, meta = full_fetch(group, rep_index=1)
                    return (key, group, pkgs, old_err,
                            bool(meta.get("confirmedEmpty")))
                except Exception as e:
                    return key, group, [], str(e)[:300], False
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                retry_futures = [ex.submit(retry, item) for item in failed]
                for fut in concurrent.futures.as_completed(retry_futures):
                    key, group, pkgs, old_err, confirmed_empty = fut.result()
                    valid_pkgs = [x for x in pkgs or []
                                  if _valid_package(
                                      x, group[0].get("price"),
                                      group[0].get("listPrice"))]
                    if not valid_pkgs and not confirmed_empty:
                        still.append((group,
                                      invalid_reason(group, pkgs)
                                      or old_err))
                    else:
                        for p in group:
                            _apply_packages(p, pkgs)
                        checkpoint_group(key, group, pkgs,
                                         confirmed_empty)
            for group, err in still:
                for p in group:
                    if len(errors) < 2000:
                        errors.append({"site": p["source"], "code": p["code"],
                                       "name": p.get("name") or "",
                                       "stage": "installment",
                                       "error": err or "web không trả gói đang chạy (đã thử lại)"})
    finally:
        heartbeat_stop.set()
        if ckpt_fh is not None:
            try:
                ckpt_fh.close()
            except Exception:
                pass
    got = sum(1 for p in todo if p.get("packages"))
    got_zero = sum(1 for p in todo if _zero_interest_packages(p))
    snap = _cart_snapshot()
    elapsed_min = (time.monotonic() - progress["started"]) / 60
    print(f"Gói trả góp chi tiết: {got}/{len(todo)} sản phẩm có gói đang chạy "
          f"({got_zero} sản phẩm có gói 0% lãi suất) "
          f"từ API ({stats['full']} lần lấy lưới đầy đủ, "
          f"{stats['reused']} mức giá dùng chung chương trình tính lại theo giá, "
          f"{stats['diff']} mức giá chương trình khác phải lấy riêng, "
          f"{stats['shared_grid']} lần dùng chung lưới trùng chương "
          f"trình/giá, {stats['confirmed_empty']} mức giá web xác nhận "
          f"không có chương trình (không thử lại), "
          f"{stats['grid_calls']} lượt gọi lưới/{stats['grid_combos']} "
          f"tổ hợp kỳ hạn-%, {resumed_groups} mức giá tiếp tục từ "
          f"checkpoint hôm nay, "
          f"{len(todo) - got} sản phẩm web không trả gói/lỗi; "
          f"khâu gói chạy {elapsed_min:.1f} phút, gọi giỏ {snap['ok']} ok/"
          f"{snap['overload']} quá tải/{snap['timeout']} timeout/"
          f"{snap['http_error'] + snap['error']} lỗi, "
          f"trung bình {snap['avg_latency']:.1f}s/lượt).", flush=True)
    _eps = _endpoint_summary()
    if _eps:
        print(f"Thống kê lượt gọi giỏ theo endpoint: {_eps}.", flush=True)
    return got

def test_installment():
    """Thử 1 sản phẩm mẫu mỗi web: initCart -> feature/prepaid/months ->
    lưới getlistcompanyresult theo kỳ hạn/% trả trước. In số gói + gói mẫu.
    Chạy trên máy VN: python sync.py --test-installment"""
    samples = {"tz": ("0131491005411", 370982, 524),
               "tgdd": ("0131491005412", 232466, 302),
               "dmx": ("3051097002033", 164652, 348)}
    # DMX đang tạm bỏ: test cũng chỉ chạy các web trong phạm vi hiện tại.
    samples = {site: samples[site] for site in ENABLED_SITES}
    out = {"testedAt": datetime.now(VN).isoformat(timespec="seconds"), "sites": {}}
    for site, (code, model, sale) in samples.items():
        sess = CartSession(site, code)
        entry = {"productCode": code, "modelCode": model, "saleProgramId": sale,
                 "cartBase": SITES[site]["cart"]}
        steps = {}
        try:
            pkgs, _ = fetch_packages(site, code, model, sale, 1, session=sess, steps=steps)
            entry.update(steps); entry["totalPackages"] = len(pkgs)
            print(f"[{site}] initCart: {steps['initCart']['status']} siteid={SITES[site]['siteId']}")
            print(f"[{site}] feature: {steps['feature']['count']} gói | prepaid %: {steps['prepaid']['percents']} | kỳ hạn: {steps['months']['months']}")
            cr = steps["companyResult"]
            print(f"[{site}] getlistcompanyresult: {cr['count']} gói (mode={cr['mode']}, {cr['calls']} lượt gọi/{cr['combos']} tổ hợp)")
            print(f"[{site}] TỔNG: {len(pkgs)} gói, đối tác: {sorted({x['partner'] for x in pkgs})}")
            for x in pkgs[:5]:
                print(f"    {x['partner']} | {x['months']} tháng | trả trước {x['downPercent']}%"
                      f" | lãi {x['interest']}% | {x['monthly']}đ/tháng")
        except Exception as e:
            entry.update(steps); entry["error"] = str(e)[:500]
            print(f"[{site}] LỖI: {e}")
        out["sites"][site] = entry
    f = HERE / "test-tra-gop.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {f}. Nếu lỗi, gửi file này cho em để sửa tiếp.")
    print("Test hiện gói > 0 ở TopZone và Thế Giới Di Động thì bấm đúp chay-dong-bo.bat quét full nhé anh.")
    return 0


def test_variants():
    """Thử mở rộng biến thể S26 Ultra (TGDD) qua GetPopup; ghi raw rút gọn
    vào test-bien-the.json để chẩn đoán nếu vẫn chỉ 1 biến thể."""
    base = {"name": "Samsung Galaxy S26 Ultra 5G 12GB/256GB", "source": "thegioididong.com",
            "code": "0131491005068", "modelCode": 201332, "url": "", "promo": [], "price": 0}
    errors, raw_head, detail = [], "", {}
    try:
        detail, raw = fetch_popup("tgdd", base["modelCode"])
        raw_head = json.dumps(raw, ensure_ascii=False)[:8000]
        print(f"GetPopup: keys={list(detail)[:12]} boxBuys={len(detail.get('boxBuys') or [])} "
              f"filter={len(detail.get('filter') or detail.get('lstFilter') or [])}")
    except Exception as e:
        errors.append({"stage": "popup", "error": str(e)[:500]})
        print(f"GetPopup LỖI: {e}")
    rows = expand_variants([base], errors, workers=8)
    for r in rows:
        print(f"{r.get('name','')} | {r.get('price',0)}đ | mã {r.get('code','')}")
    out = {"testedAt": datetime.now(VN).isoformat(timespec="seconds"),
           "variants": [{"name": r.get("name"), "price": r.get("price"), "code": r.get("code")} for r in rows],
           "popupKeys": list(detail)[:20],
           "boxBuysCount": len(detail.get("boxBuys") or []),
           "filter": (detail.get("filter") or detail.get("lstFilter") or [])[:4],
           "boxBuysHead": (detail.get("boxBuys") or [])[:3],
           "rawHead": raw_head, "errors": errors}
    f = HERE / "test-bien-the.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(f"Đã ghi {f}. Tổng {len(rows)} biến thể.")
    if len(rows) <= 1:
        print("Vẫn 1 biến thể thì gửi file test-bien-the.json cho em nhé anh.")
    return 0

def probe_installment():
    """Dò endpoint gói trả góp chi tiết (đối tác/kỳ hạn) từ trang trả chậm công khai.
    Chạy trên máy Việt Nam: tải HTML trang /tra-cham-tai-chinh mẫu của các web đang bật,
    trích mọi chuỗi chứa 'api'/'Installment'/'tra-cham' trong HTML và file JS
    cùng tên miền, ghi probe-tra-cham.json để xác định endpoint thật.
    Không đăng nhập, không điền form, không mua hàng."""
    samples = {
        "tz": "/tra-cham-tai-chinh?modelCode=370982&productCode=0131491005411&saleProgramId=524",
        "tgdd": "/tra-cham-tai-chinh?modelCode=232466&productCode=0131491005412&saleProgramId=302&packageSelection=1",
        "dmx": "/tra-cham-tai-chinh?modelCode=164652&productCode=3051097002033&saleProgramId=348&packageSelection=1",
    }
    # DMX đang tạm bỏ: probe cũng chỉ chạy các web trong phạm vi hiện tại.
    samples = {site: samples[site] for site in ENABLED_SITES}
    report = {"probedAt": datetime.now(VN).isoformat(timespec="seconds"), "sites": {}}
    for site, path in samples.items():
        url = SITES[site]["web"] + path
        entry = {"url": url, "apiStrings": [], "jsFiles": [], "error": None}
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
            entry["htmlBytes"] = len(html)
            entry["apiStrings"] = sorted(set(re.findall(
                r"[A-Za-z0-9_./:-]*(?:api|Installment|installment|TraCham|tra-cham)[A-Za-z0-9_./:-]*", html)))[:200]
            js = sorted(set(re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', html)))
            entry["jsFiles"] = js[:50]
            for j in js[:20]:
                ju = j if j.startswith("http") else SITES[site]["web"] + "/" + j.lstrip("/")
                try:
                    req = urllib.request.Request(ju, headers={"User-Agent": UA, "Referer": url})
                    txt = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
                    hits = sorted(set(re.findall(
                        r"/[A-Za-z][A-Za-z0-9_]*(?:/[A-Za-z][A-Za-z0-9_]*)+", txt)))
                    entry.setdefault("jsApiPaths", {})[ju] = [
                        h for h in hits if re.search(r"install|tracham|finance|credit|package", h, re.I)][:100]
                except Exception as e:
                    entry.setdefault("jsErrors", {})[ju] = str(e)[:200]
        except Exception as e:
            entry["error"] = str(e)
        report["sites"][site] = entry
        print(f"[{site}] probe: {entry.get('htmlBytes', 0)} bytes, lỗi={entry['error']}")
    out = HERE / "probe-tra-cham.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {out}. Gửi file này cho em để chốt endpoint gói trả góp chi tiết.")
    return 0


def _pkg_set(p):
    # Chỉ so gói 0%: gói có lãi đã bỏ khỏi phạm vi từ 01/01/2027
    # 11:13, dữ liệu cũ còn gói có lãi không bị báo là "bị tắt".
    return {(x.get("partner"), x.get("months"), x.get("downPercent"),
             x.get("interest")) for x in _zero_interest_packages(p)}


def compute_changes(old_products, new_products):
    """Báo cáo thay đổi giá/gói so với lần đồng bộ trước (cho quản lý).

    Chỉ so các nguồn đang bật: Điện Máy Xanh tạm bỏ từ 01/01/2027 nên
    sản phẩm DMX trong dữ liệu cũ không bị báo thành hàng loạt
    "ngừng/hết" ở lần đồng bộ đầu tiên sau khi bỏ mảng này.
    """
    # Chỉ so sản phẩm có gói 0%: từ 01/01/2027 11:13 dữ liệu ghi ra
    # chỉ giữ sản phẩm có gói 0%, dữ liệu cũ còn sản phẩm không gói/
    # chỉ có gói lãi không bị báo thành hàng loạt "ngừng/hết".
    old_products = [p for p in old_products or []
                    if (p.get("source") or "") in ENABLED_SOURCES
                    and _zero_interest_packages(p)]
    new_products = [p for p in new_products or []
                    if (p.get("source") or "") in ENABLED_SOURCES
                    and _zero_interest_packages(p)]
    def key(p):
        return p.get("code") or (p.get("source", "") + "|" + (p.get("name") or "").lower())
    old = {key(p): p for p in old_products or []}
    new = {key(p): p for p in new_products or []}
    price_ex, pkg_ex = [], []
    price_n = pkg_n = 0
    for k in old.keys() & new.keys():
        o, n = old[k], new[k]
        if o.get("price") != n.get("price"):
            price_n += 1
            if len(price_ex) < 50:
                price_ex.append(f"{n.get('name')}: {o.get('price'):,}đ -> "
                                f"{n.get('price'):,}đ".replace(",", "."))
        added, removed = _pkg_set(n) - _pkg_set(o), _pkg_set(o) - _pkg_set(n)
        if added or removed:
            pkg_n += 1
            if len(pkg_ex) < 50:
                fmt = lambda t: f"{t[0]} {t[1]} tháng trả trước {t[2]}% lãi {t[3]}%"
                parts = []
                if added:
                    parts.append("mới mở: " + "; ".join(fmt(t) for t in sorted(added, key=str)[:3]))
                if removed:
                    parts.append("bị tắt: " + "; ".join(fmt(t) for t in sorted(removed, key=str)[:3]))
                pkg_ex.append(f"{n.get('name')}: " + " | ".join(parts))
    return {"priceChanges": price_n, "packageChanges": pkg_n,
            "newProducts": len(new.keys() - old.keys()),
            "removedProducts": len(old.keys() - new.keys()),
            "priceExamples": price_ex, "packageExamples": pkg_ex,
            "comparedWithPrevious": bool(old_products)}


def write_change_report(changes, updated_at):
    lines = [f"# Thay đổi ở lần đồng bộ {updated_at}", "",
             f"- Đổi giá: {changes['priceChanges']} sản phẩm",
             f"- Đổi gói trả góp: {changes['packageChanges']} sản phẩm",
             f"- Sản phẩm mới: {changes['newProducts']}",
             f"- Sản phẩm ngừng/hết: {changes['removedProducts']}", "",
             "## Ví dụ đổi giá"] + [f"- {x}" for x in changes["priceExamples"]] + \
            ["", "## Ví dụ đổi gói (mới mở/bị tắt)"] + \
            [f"- {x}" for x in changes["packageExamples"]]
    (HERE / "thay-doi-gan-nhat.md").write_text("\n".join(lines) + "\n",
                                               encoding="utf-8")


def completeness_stats(products, errors):
    """Kiểm tra độ đầy đủ chi tiết sau mỗi lần đồng bộ (anh nhấn mạnh
    31/12/2026 20:39: hàng ngày lấy data phải đầy đủ chi tiết).

    Đếm theo từng web: tổng biến thể, có giá, có khuyến mại, có gói
    trả góp tươi, có ảnh sản phẩm; kèm ví dụ sản phẩm còn thiếu để
    nhìn log/báo cáo là biết hụt ở đâu, không phải đoán."""
    by_source = {}
    for p in products or []:
        s = by_source.setdefault(p.get("source") or "?", {
            "total": 0, "price": 0, "promo": 0, "packages": 0,
            "zeroPackages": 0, "image": 0})
        s["total"] += 1
        if p.get("price"): s["price"] += 1
        if p.get("promo"): s["promo"] += 1
        if p.get("packages"): s["packages"] += 1
        if _zero_interest_packages(p): s["zeroPackages"] += 1
        if p.get("image"): s["image"] += 1
    def examples(pred, limit=20):
        return [f"{p.get('name')} ({p.get('source')}, mã {p.get('code')})"
                for p in products or [] if pred(p)][:limit]
    stages = {}
    for e in errors or []:
        stages[e.get("stage") or "?"] = stages.get(e.get("stage") or "?", 0) + 1
    # Đối chiếu tín hiệu trả chậm 0% ở danh mục với gói 0% thật lấy
    # tươi: số "không tín hiệu nhưng có gói 0%" là số sẽ bị sót nếu
    # lọc trước theo nhãn — ghi ra để có số liệu thật, chưa lọc
    # trước khi chưa chứng minh được tín hiệu không sót.
    def zero_signal(p):
        inst = p.get("installment") or {}
        return bool(inst.get("zeroPercent"))
    signal = {
        "signalWithPackages": sum(1 for p in products or []
                                  if zero_signal(p) and _zero_interest_packages(p)),
        "signalNoPackages": sum(1 for p in products or []
                                if zero_signal(p) and not _zero_interest_packages(p)),
        "noSignalWithPackages": sum(1 for p in products or []
                                    if not zero_signal(p) and _zero_interest_packages(p)),
        "noSignalNoPackages": sum(1 for p in products or []
                                  if not zero_signal(p) and not _zero_interest_packages(p)),
    }
    return {
        "total": len(products or []),
        "bySource": by_source,
        "withPrice": sum(1 for p in products or [] if p.get("price")),
        "withPromo": sum(1 for p in products or [] if p.get("promo")),
        "withPackages": sum(1 for p in products or [] if p.get("packages")),
        "withZeroInterestPackages": sum(
            1 for p in products or [] if _zero_interest_packages(p)),
        "installmentPriceDiffers": sum(
            1 for p in products or []
            if p.get("installmentPrice") and p.get("price")
            and abs(p["installmentPrice"] - p["price"])
            > max(10000, p["price"] * 0.02)),
        "withImage": sum(1 for p in products or [] if p.get("image")),
        "errorStages": stages,
        "zeroPercentSignal": signal,
        "missingPackagesExamples": examples(
            lambda p: not _zero_interest_packages(p)),
        "missingImageExamples": examples(lambda p: not p.get("image")),
        "missingPromoExamples": examples(lambda p: not p.get("promo")),
    }

def write_completeness_report(stats, updated_at, verdict):
    lines = [f"# Kiểm tra đầy đủ dữ liệu — lần đồng bộ {updated_at}", "",
             f"Kết luận: {verdict}", "",
             f"- Tổng biến thể: {stats['total']}",
             f"- Có giá: {stats['withPrice']}/{stats['total']}",
             f"- Có khuyến mại: {stats['withPromo']}/{stats['total']}",
             f"- Có gói trả góp tươi: {stats['withPackages']}/{stats['total']}",
             f"- Có gói 0% lãi suất: "
             f"{stats.get('withZeroInterestPackages', 0)}/{stats['total']}",
             f"- Giá trả chậm khác giá hiển thị/khuyến mại: "
             f"{stats.get('installmentPriceDiffers', 0)} biến thể "
             f"(gói tính theo giá trả chậm riêng, vẫn giữ trong dữ liệu)",
             f"- Giữ lại trong dữ liệu (chỉ sản phẩm có gói 0%): "
             f"{stats.get('keptWithPackages', stats.get('withZeroInterestPackages', 0))}; "
             f"bỏ sản phẩm không có gói 0% (không gói/chỉ gói có lãi/"
             f"lỗi sau thử lại): {stats.get('droppedNoPackages', 0)}",
             "- Đối chiếu tín hiệu trả chậm 0% ở danh mục với gói 0% thật: "
             + (lambda s: f"có tín hiệu+có gói 0% {s['signalWithPackages']}, "
                f"có tín hiệu+không gói 0% {s['signalNoPackages']}, "
                f"không tín hiệu nhưng có gói 0% {s['noSignalWithPackages']} "
                f"(lọc trước theo nhãn sẽ sót số này), "
                f"không tín hiệu+không gói 0% {s['noSignalNoPackages']}.")(
                    stats.get("zeroPercentSignal") or {
                        "signalWithPackages": 0, "signalNoPackages": 0,
                        "noSignalWithPackages": 0, "noSignalNoPackages": 0}),
             f"- Có ảnh sản phẩm: {stats['withImage']}/{stats['total']}",
             f"- Lỗi theo khâu: {stats['errorStages'] or 'không có'}",
             "- Phạm vi hiện tại: TopZone + Thế Giới Di Động; "
             "Điện Máy Xanh đang tạm bỏ để đồng bộ nhanh hơn.", "",
             "## Theo từng web"]
    for src, s in sorted(stats["bySource"].items()):
        lines.append(f"- {src}: {s['total']} biến thể, giá {s['price']}, "
                     f"khuyến mại {s['promo']}, gói {s['packages']}, "
                     f"gói 0% {s.get('zeroPackages', 0)}, ảnh {s['image']}")
    for title, key in (("Ví dụ chưa có gói 0% lãi suất", "missingPackagesExamples"),
                       ("Ví dụ chưa có ảnh sản phẩm", "missingImageExamples"),
                       ("Ví dụ chưa có khuyến mại", "missingPromoExamples")):
        lines += ["", f"## {title}"] + [f"- {x}" for x in stats[key]]
    (HERE / "kiem-tra-du-lieu.md").write_text("\n".join(lines) + "\n",
                                              encoding="utf-8")

def scan_overwrite_assessment(old_products, new_products,
                              scanned_products=None, errors=None,
                              stats=None, old_stats=None):
    """Đánh giá có ghi đè dữ liệu đang dùng bằng bản quét mới không.

    Trả (reason, note): reason khác rỗng = chặn ghi đè vì bản quét
    lỗi/hụt NGHIÊM TRỌNG; note khác rỗng = vẫn ghi đè nhưng ghi rõ
    vì sao (đưa vào log + kiem-tra-du-lieu.md).

    Sửa 01/01/2027 20:39 (anh nói "Sửa đi e"): lần đồng bộ 20:21
    quét đủ 5.822 biến thể, giá/ảnh 5.822/5.822, chỉ 8 lỗi khâu gói,
    nhưng số biến thể có gói 0% giảm 3.523 -> 1.796 (qua tháng,
    nhiều chương trình 0% bị off/web xác nhận không còn chương
    trình). Chốt cũ chỉ so số gói 0% (>15% tổng hoặc >40% một web
    là chặn) nên chặn oan dữ liệu mới hợp lệ, trang live kẹt ở bản
    31/12/2026 18:11. Từ nay số gói 0% giảm một mình KHÔNG còn là
    lý do chặn: phải xét chất lượng bản quét. Quét đủ danh mục hai
    web, giá/ảnh gần đủ, lỗi gói ít thì giảm gói 0% được coi là
    thay đổi chương trình thật và ghi đè. Chỉ chặn khi có dấu hiệu
    quét lỗi/hụt nghiêm trọng:
    - tổng biến thể quét được hụt hẳn (dưới 50% số biến thể có gói
      0% của bản cũ, hoặc giảm >30% so với tổng quét lần trước nếu
      bản cũ có lưu completeness), hoặc một web mất/hụt danh mục;
    - tỉ lệ có giá <90% hoặc có ảnh <80%;
    - lỗi khâu gói sau thử lại nhiều (>50 và >5% biến thể quét);
    - số gói 0% sụt >80% tổng thể hoặc >80% ở một web (API gói
      hỏng hàng loạt), hoặc >70% sản phẩm có tín hiệu trả chậm 0%
      ở danh mục mà không lấy được gói 0% thật.
    Muốn ghi đè bất chấp cả các trường hợp trên: --force.
    Chỉ so các nguồn đang bật (Điện Máy Xanh đang tạm bỏ) và chỉ
    đếm biến thể có gói 0% ở bản cũ/mới như trước, để dữ liệu cũ
    còn DMX/gói có lãi không gây chặn nhầm.
    """
    def zero_rows(rows):
        return [p for p in rows or []
                if (p.get("source") or "") in ENABLED_SOURCES
                and _zero_interest_packages(p)]
    def counts(rows):
        c = {}
        for p in rows or []:
            src = p.get("source") or "?"
            c[src] = c.get(src, 0) + 1
        return c
    old_zero = zero_rows(old_products)
    new_zero = zero_rows(new_products)
    if not old_zero:
        return "", ""
    if not new_zero:
        return (f"bản quét mới không còn biến thể có gói 0% nào "
                f"(bản cũ có {len(old_zero)})"), ""
    scanned = [p for p in (scanned_products
                           if scanned_products is not None
                           else new_products) or []
               if (p.get("source") or "") in ENABLED_SOURCES]
    scanned_total = len(scanned)
    scanned_c = counts(scanned)
    old_c, new_c = counts(old_zero), counts(new_zero)
    stats = stats or {}
    if stats.get("errorStages") is not None:
        installment_errors = int(
            (stats.get("errorStages") or {}).get("installment") or 0)
    else:
        installment_errors = sum(
            1 for e in errors or [] if e.get("stage") == "installment")
    price_cov = (sum(1 for p in scanned if p.get("price"))
                 / scanned_total) if scanned_total else 0.0
    image_cov = (sum(1 for p in scanned if p.get("image"))
                 / scanned_total) if scanned_total else 0.0
    signal = stats.get("zeroPercentSignal") or {}
    if not signal and scanned:
        def _sig(p):
            return bool((p.get("installment") or {}).get("zeroPercent"))
        signal = {
            "signalWithPackages": sum(
                1 for p in scanned
                if _sig(p) and _zero_interest_packages(p)),
            "signalNoPackages": sum(
                1 for p in scanned
                if _sig(p) and not _zero_interest_packages(p)),
        }
    severe = []
    if scanned_total < len(old_zero) * 0.5:
        severe.append(
            f"tổng biến thể quét được chỉ {scanned_total}, dưới 50% số "
            f"biến thể có gói 0% của bản cũ ({len(old_zero)}) — danh "
            f"mục hụt nghiêm trọng")
    old_scanned_total = 0
    if isinstance(old_stats, dict):
        try:
            old_scanned_total = int(old_stats.get("total") or 0)
        except (TypeError, ValueError):
            old_scanned_total = 0
    if old_scanned_total and scanned_total < old_scanned_total * 0.7:
        severe.append(
            f"tổng biến thể quét giảm từ {old_scanned_total} xuống "
            f"{scanned_total} (>30%)")
    for src, n in old_c.items():
        if n >= 50 and scanned_c.get(src, 0) < n * 0.6:
            severe.append(
                f"{src} chỉ quét được {scanned_c.get(src, 0)} biến thể, "
                f"dưới 60% số biến thể có gói 0% của bản cũ ({n}) — "
                f"danh mục web này hụt nghiêm trọng")
    if scanned_total and price_cov < 0.90:
        severe.append(f"chỉ {price_cov:.0%} biến thể quét được có giá "
                      f"(<90%)")
    if scanned_total and image_cov < 0.80:
        severe.append(f"chỉ {image_cov:.0%} biến thể quét được có ảnh "
                      f"(<80%)")
    if installment_errors > max(50, scanned_total * 0.05):
        severe.append(
            f"lỗi khâu gói sau thử lại {installment_errors} biến thể "
            f"(>50 và >5% tổng quét {scanned_total})")
    if len(new_zero) < len(old_zero) * 0.20:
        severe.append(
            f"tổng biến thể có gói 0% sụt từ {len(old_zero)} xuống "
            f"{len(new_zero)} (>80%) — nghi API gói hỏng hàng loạt")
    for src, n in old_c.items():
        if n >= 50 and new_c.get(src, 0) < n * 0.20:
            severe.append(
                f"{src} biến thể có gói 0% sụt từ {n} xuống "
                f"{new_c.get(src, 0)} (>80%) — nghi API gói của web "
                f"này hỏng")
    signal_total = (int(signal.get("signalWithPackages") or 0)
                    + int(signal.get("signalNoPackages") or 0))
    signal_missing = int(signal.get("signalNoPackages") or 0)
    if (signal_total >= 100 and signal_missing > signal_total * 0.70
            and len(new_zero) < len(old_zero) * 0.85):
        severe.append(
            f"{signal_missing}/{signal_total} sản phẩm có tín hiệu trả "
            f"chậm 0% ở danh mục mà không lấy được gói 0% thật (>70%)")
    if severe:
        return "; ".join(severe), ""
    drop_total = len(new_zero) < len(old_zero) * 0.85
    drop_sources = [src for src, n in old_c.items()
                    if n >= 50 and new_c.get(src, 0) < n * 0.6]
    if not drop_total and not drop_sources:
        return "", ""
    note = (
        f"số biến thể có gói 0% giảm từ {len(old_zero)} xuống "
        f"{len(new_zero)}"
        + (f" ({', '.join(drop_sources)} giảm >40%)"
           if drop_sources else "")
        + f" nhưng bản quét đủ chất lượng: quét {scanned_total} biến "
          f"thể hai web, có giá {price_cov:.0%}, có ảnh "
          f"{image_cov:.0%}, lỗi khâu gói sau thử lại "
          f"{installment_errors}; coi là chương trình 0% thay đổi/"
          f"bị off thật (web xác nhận không còn gói), không phải "
          f"quét hụt, nên vẫn ghi dữ liệu mới")
    return "", note

def partial_scan_reason(old_products, new_products, **kwargs):
    """Tương thích ngược: chỉ trả lý do chặn (rỗng = ghi đè)."""
    return scan_overwrite_assessment(
        old_products, new_products, **kwargs)[0]

def write_data(data, out):
    """Ghi data.json đầy đủ trên máy shop + bản web rút gọn cạnh nhau.

    data.json giữ nguyên mọi trường API trả nhưng ghi JSON gọn một
    dòng dạng streaming (bản cũ indent=2 có thể ~445 MB và tốn bộ
    nhớ/thời gian ở cuối lần đồng bộ; file này máy đọc, không cần
    trình bày đẹp). Bản rút gọn data-web.json/data.js (webdata.py:
    bỏ trường thừa, gộp bộ gói/khuyến mại trùng) để đẩy GitHub dưới
    giới hạn 100 MB/file và nhân viên tải nhanh; data.js nhúng
    window.TOOL_DATA để mở trực tiếp file:// trên Windows vẫn đọc
    được dữ liệu thật."""
    with out.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")
    from webdata import write_web_files
    web_path, js_out, size = write_web_files(data, out.parent)
    print(f"Bản web rút gọn {web_path.name}/{js_out.name}: "
          f"{size / 1048576:.1f} MB (đẩy GitHub/tải nhanh; "
          f"data.json đầy đủ giữ trên máy shop).")
    return js_out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="số danh mục đầu mỗi web (thử nhanh)")
    ap.add_argument("--only", choices=list(ENABLED_SITES),
                    help="chỉ quét 1 web đang bật: tz|tgdd (Điện Máy Xanh đang tạm bỏ)")
    ap.add_argument("--out", default=str(HERE / "data.json"))
    ap.add_argument("--test-installment", action="store_true", help="thử gói trả góp chi tiết với 1 sản phẩm mẫu mỗi web, ghi test-tra-gop.json")
    ap.add_argument("--no-installment", action="store_true", help="bỏ qua lấy gói trả góp chi tiết (quét nhanh)")
    ap.add_argument("--no-variants", action="store_true", help="không mở rộng biến thể dung lượng/màu (quét nhanh, mỗi mẫu 1 bản)")
    ap.add_argument("--test-variants", action="store_true", help="thử mở rộng biến thể S26 Ultra, ghi test-bien-the.json")
    ap.add_argument("--force", action="store_true", help="ghi đè dữ liệu kể cả khi bản quét mới lỗi/hụt nghiêm trọng (bỏ chốt chặn chất lượng quét)")
    ap.add_argument("--no-resume", action="store_true", help="không tiếp tục từ checkpoint gói hôm nay, kiểm tra lại toàn bộ từ đầu")
    ap.add_argument("--probe-installment", action="store_true",
                    help="dò endpoint trả chậm: tải trang /tra-cham-tai-chinh mẫu + JS, trích chuỗi API, ghi probe-tra-cham.json")
    a = ap.parse_args()

    if a.probe_installment:
        return probe_installment()
    if a.test_installment:
        return test_installment()
    if a.test_variants:
        return test_variants()
    errors = []
    sync_started = time.monotonic()
    phase_started = sync_started
    def phase_done(label):
        nonlocal phase_started
        now = time.monotonic()
        print(f"  [{label}] xong sau {(now - phase_started) / 60:.1f} phút "
              f"(tổng {(now - sync_started) / 60:.1f} phút).", flush=True)
        phase_started = now
    print("Phạm vi đồng bộ: TopZone + Thế Giới Di Động. "
          "Điện Máy Xanh đang tạm bỏ để đồng bộ nhanh hơn.")
    sites = [a.only] if a.only else list(ENABLED_SITES)
    try:
        products = scan_sites(sites, a.limit, errors)
    except Exception as e:
        errors.append({"site": ",".join(sites), "error": str(e)})
        print(f"Quét danh mục lỗi: {e}", file=sys.stderr)
        products = []
    products.sort(key=lambda r: (r["source"] != "topzone.vn", r["name"]))
    phase_done("danh mục")
    if products and not a.no_variants:
        products = expand_variants(products, errors)
        products.sort(key=lambda r: (r["source"] != "topzone.vn", r["name"]))
        phase_done("biến thể")
    scanned_products = products
    if products and not a.no_installment:
        # Mỗi lần đồng bộ lấy gói tươi đang chạy, không dùng lại gói cũ
        # trong data.json (gói có thể bị off qua ngày/tháng dù giá không đổi).
        enrich_installment(products, errors, resume=not a.no_resume)
        phase_done("gói trả góp")
        if ONLY_ZERO_INTEREST_PACKAGES:
            # Kiểm tra xong (đã thử lại nhóm lỗi/rỗng trong
            # enrich_installment) mới bỏ gói có lãi và sản phẩm
            # không còn gói 0% khỏi dữ liệu ghi ra. Sản phẩm lỗi API
            # sau thử lại cũng bị bỏ lần này; nếu lỗi hàng loạt,
            # chốt chặn hụt dữ liệu bên dưới sẽ giữ dữ liệu cũ thay
            # vì ghi bản thiếu.
            products = [q for q in (_only_zero_interest_product(p)
                                    for p in products) if q]
            print(f"Chỉ giữ sản phẩm có gói 0% lãi suất: {len(products)}/"
                  f"{len(scanned_products)} biến thể (bỏ "
                  f"{len(scanned_products) - len(products)} biến thể "
                  f"không có gói 0%/chỉ có gói có lãi/lỗi sau thử lại; "
                  f"gói có lãi của sản phẩm còn lại cũng đã bỏ).",
                  flush=True)
    data = {"updatedAt": datetime.now(VN).isoformat(timespec="seconds"),
            "provinceId": PROVINCE,
            "sources": list(ENABLED_SOURCES),
            "disabledSources": list(DISABLED_SOURCES),
            "onlyWithPackages": bool(ONLY_WITH_PACKAGES and not a.no_installment),
            "onlyZeroInterestPackages": bool(
                ONLY_ZERO_INTEREST_PACKAGES and not a.no_installment),
            "note": "Giá/khuyến mại/data trả góp lấy từ API công khai của TopZone và Thế Giới Di Động cho toàn bộ sản phẩm chính, kiểm tra gói tươi xong chỉ giữ sản phẩm có ít nhất 1 gói 0% lãi suất và bỏ mọi gói có lãi; "
                    "Điện Máy Xanh đang tạm bỏ khỏi phạm vi đồng bộ/hiển thị từ 01/01/2027 để đồng bộ nhanh hơn. "
                    "Tồn kho theo tỉnh Đà Nẵng (1020). Trường trống = API không trả, không suy đoán.",
            "products": products, "errors": errors}
    out = Path(a.out)
    if not products and out.exists():
        try:
            old = json.loads(out.read_text(encoding="utf-8"))
            if old.get("products"):
                # Lần quét lỗi không được làm Điện Máy Xanh hiện lại từ
                # dữ liệu cũ: chỉ giữ các nguồn đang bật khi ghi dự phòng.
                old["products"] = [q for q in (
                    _only_zero_interest_product(p)
                    if ONLY_ZERO_INTEREST_PACKAGES else p
                    for p in old["products"]
                    if (p.get("source") or "") in ENABLED_SOURCES) if q]
                old["onlyWithPackages"] = ONLY_WITH_PACKAGES
                old["onlyZeroInterestPackages"] = ONLY_ZERO_INTEREST_PACKAGES
                old["sources"] = list(ENABLED_SOURCES)
                old["disabledSources"] = list(DISABLED_SOURCES)
                write_data(old, out)  # tạo lại data.js từ data cũ cho file://
                print("Lần chạy này 0 sản phẩm — giữ dữ liệu cũ, không ghi đè.", file=sys.stderr)
                print("Kiểm tra mạng/máy ở Việt Nam rồi chạy lại nhé.", file=sys.stderr)
                return 1
        except Exception:
            pass
    old_products = []
    old_stats = None
    if out.exists():
        try:
            old_data = json.loads(out.read_text(encoding="utf-8"))
            old_products = old_data.get("products") or []
            old_stats = old_data.get("completeness")
        except Exception:
            pass
    stats = completeness_stats(scanned_products, errors)
    stats["keptWithPackages"] = len(products)
    stats["droppedNoPackages"] = len(scanned_products) - len(products)
    data["completeness"] = stats
    print(f"Đầy đủ chi tiết: quét {stats['total']} biến thể, giữ {len(products)} có gói 0% | giá {stats['withPrice']} | "
          f"khuyến mại {stats['withPromo']} | gói tươi {stats['withPackages']} | "
          f"gói 0% {stats.get('withZeroInterestPackages', 0)} | "
          f"ảnh {stats['withImage']} | lỗi theo khâu {stats['errorStages'] or 'không có'} "
          f"(chi tiết: kiem-tra-du-lieu.md)")
    full_run = not (a.only or a.limit or a.no_variants or a.no_installment)
    # Chốt ghi đè xét chất lượng bản quét (danh mục/giá/ảnh/lỗi gói),
    # không chỉ đếm gói 0%: qua tháng chương trình 0% bị off hàng
    # loạt mà quét vẫn đủ thì vẫn ghi dữ liệu mới (sửa 01/01/2027
    # 20:39, lần quét 20:21 bị chặn oan). Chỉ chặn khi quét lỗi/hụt
    # nghiêm trọng; xem scan_overwrite_assessment().
    reason, accept_note = (scan_overwrite_assessment(
        old_products, products, scanned_products=scanned_products,
        errors=errors, stats=stats, old_stats=old_stats)
        if full_run else ("", ""))
    if accept_note:
        stats["overwriteNote"] = accept_note
        print(f"Lưu ý ghi đè: {accept_note}.", flush=True)
    if reason and not a.force:
        write_completeness_report(
            stats, data["updatedAt"],
            f"KHÔNG ghi đè dữ liệu đang dùng: bản quét mới lỗi/hụt "
            f"nghiêm trọng ({reason}). Giữ nguyên bản cũ, lịch đồng bộ "
            f"sẽ tự thử lại; muốn ghi đè bất chấp thì chạy "
            f"python sync.py --force.")
        print(f"CHƯA ghi đè dữ liệu: bản quét mới lỗi/hụt nghiêm "
              f"trọng ({reason}). Giữ nguyên bản cũ cho nhân viên "
              f"dùng, lịch sẽ tự thử lại sau 15 phút. Xem "
              f"kiem-tra-du-lieu.md.", file=sys.stderr)
        return 1
    write_completeness_report(
        stats, data["updatedAt"],
        "đã ghi dữ liệu mới"
        + (f" (ghi đè theo --force dù lỗi/hụt nghiêm trọng: {reason})"
           if reason else "")
        + (f"; {accept_note}" if accept_note else "") + ".")
    data["changes"] = compute_changes(old_products, products)
    write_change_report(data["changes"], data["updatedAt"])
    js_out = write_data(data, out)
    phase_done("ghi dữ liệu")
    # Dữ liệu mới đã ghi xong: checkpoint gói hôm nay hết nhiệm vụ.
    # (Nếu chốt chặn hụt dữ liệu ở trên chặn ghi, checkpoint được
    # giữ để lần chạy lại cùng ngày tiếp tục phần còn thiếu.)
    clear_checkpoint()
    ch = data["changes"]
    print(f"Thay đổi so với lần trước: đổi giá {ch['priceChanges']}, "
          f"đổi gói {ch['packageChanges']}, mới {ch['newProducts']}, "
          f"ngừng/hết {ch['removedProducts']} (chi tiết: thay-doi-gan-nhat.md).")
    print(f"Đã ghi {out} và {js_out}: {len(products)} sản phẩm, {len(errors)} lỗi.")
    # Tự đẩy lên GitHub cho nhân viên dùng chung (nếu anh đã bật 1 lần
    # bằng day-len-github.bat). Lỗi đẩy không làm hỏng dữ liệu trên máy.
    if (HERE / "github-config.json").exists():
        try:
            import subprocess
            subprocess.run([sys.executable, str(HERE / "day-len-github.py"),
                            "--auto"], cwd=str(HERE), timeout=600)
        except Exception as e:
            print(f"Chưa đẩy được lên GitHub ({e}); dữ liệu trên máy vẫn mới.",
                  file=sys.stderr)
    print("Mở index.html trong cùng thư mục là dùng được ngay (kể cả mở trực tiếp từ ổ đĩa).")
    return 0 if products else 1

if __name__ == "__main__":
    sys.exit(main())

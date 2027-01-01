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
import argparse, concurrent.futures, html, http.cookiejar, json, os, re, sys, threading, time, unicodedata, urllib.request, urllib.parse, urllib.error, uuid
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
# ngoài: 10 họ sản phẩm được kiểm tra gói cùng lúc; lưới kỳ hạn x %
# của từng sản phẩm dùng tối đa 3 luồng con, nhưng tổng số lượt gọi
# giỏ trả góp đang bay bị chặn ở 16 và nhịp bắt đầu lượt gọi bị giãn
# tối thiểu 40 ms/lượt để tránh dồn tải/bị web chặn. Gặp 429/503 thì
# toàn bộ luồng nghỉ theo Retry-After/backoff rồi mới thử lại. Có thể
# chỉnh bằng biến môi trường khi cần, luôn bị kẹp trong khoảng an toàn.
def _env_int(name, default, lo, hi):
    try:
        return max(lo, min(hi, int(os.environ.get(name, default))))
    except Exception:
        return default
PACKAGE_WORKERS = _env_int("SYNC_PACKAGE_WORKERS", 10, 1, 16)
GRID_WORKERS = _env_int("SYNC_GRID_WORKERS", 3, 1, 4)
MAX_CART_REQUESTS = _env_int("SYNC_MAX_CART_REQUESTS", 16, 4, 24)
VARIANT_WORKERS = _env_int("SYNC_VARIANT_WORKERS", 16, 1, 24)
DISABLED_SOURCES = tuple(SITES[s]["source"] for s in DISABLED_SITES)
SITE_BY_SOURCE = {v["source"]: k for k, v in SITES.items()}
ALIASES = {"iphone": "ip", "pro max": "pm", "samsung": "ss", "galaxy": "glx",
           "macbook": "mac", "apple watch": "aw", "xiaomi": "xm"}

def http_json(url, body, site, tries=3, timeout=40):
    hdr = {"User-Agent": UA, "Origin": SITES[site]["web"],
           "siteid": SITES[site]["siteId"], "os": SITES[site]["os"], "deviceid": device_id(),
           "Referer": SITES[site]["web"] + "/",
           "Accept": "application/json, text/plain, */*",
           "Content-Type": "application/json; charset=utf-8"}
    data = json.dumps(body).encode("utf-8")
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(1.5 * (k + 1))
    raise RuntimeError(str(last))

def http_get_json_plain(url, site, tries=3, timeout=40):
    """GET JSON thường (API danh mục/chi tiết), trả dict. KHÔNG trùng tên
    với http_get_json của giỏ trả góp ở dưới (trả tuple status, payload)
    — trùng tên từng gây lỗi 'tuple' object has no attribute 'get'
    ở GetPopup khi anh chạy --test-variants 31/12/2026."""
    hdr = {"User-Agent": UA, "Origin": SITES[site]["web"],
           "siteid": SITES[site]["siteId"], "os": SITES[site]["os"], "deviceid": device_id(),
           "Referer": SITES[site]["web"] + "/",
           "Accept": "application/json, text/plain, */*"}
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e; time.sleep(1.5 * (k + 1))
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
        "installment": parse_installment(pp),
        "partners": parse_installment(pp)["partners"],
        "terms": parse_installment(pp)["terms"],
        "termsAll": parse_installment(pp)["termsAll"],
        "downPaymentPercent": parse_installment(pp)["downPaymentPercent"],
        "interest": parse_installment(pp)["interest"],
        "fee": parse_installment(pp)["fee"],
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

def variant_labels(detail, code):
    """Nhãn dung lượng/màu của 1 mã biến thể từ filter/lstFilter (JS trang
    chi tiết ghép tên biến thể đúng cách này)."""
    labels = []
    for key in ("filter", "lstFilter"):
        for f in sorted(detail.get(key) or [], key=lambda x: x.get("lvl") or 0):
            for v in (f.get("values") or []) if isinstance(f, dict) else []:
                if isinstance(v, dict) and str(code) in [str(c) for c in v.get("productCodes") or []]:
                    n = (v.get("name") or "").strip()
                    if n and n not in labels: labels.append(n)
    return labels

def box_to_product(box, detail, base, site):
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
    labels = variant_labels(detail, code)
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
        "image": extract_image(box, site) or base.get("image") or extract_image(detail, site) or "",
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

def fetch_popup(site, model, code=""):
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
        for b in detail.get("boxBuys") or []:
            if not isinstance(b, dict): continue
            r = box_to_product(b, detail, base, site)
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

def scan_site(site, limit_cats=0, errors=None):
    api = SITES[site]["api"] + "/Cate/GetproductCateV2"
    cats = SITES[site]["cats"][:limit_cats] if limit_cats else SITES[site]["cats"]
    out = {}
    for cate in cats:
        seen = set()
        # Đầy đủ chi tiết mỗi ngày (anh nhấn mạnh 31/12/2026 20:39):
        # quét tới khi hết trang thật (trang rỗng/trùng), KHÔNG dừng sớm
        # vì vài trang không có hàng mua được — bản bộ nhớ/mẫu ở trang
        # sau sẽ bị hụt. Trần 100 trang/danh mục chỉ để tránh vòng lặp
        # vô hạn, chạm trần mà vẫn còn sản phẩm mới thì ghi lỗi rõ.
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
                        time.sleep(3)
                        continue
                    errors.append({"site": site, "cate": cate, "page": page,
                                   "stage": "category-page", "error": str(e)})
                    print(f"  [{site}] {cate} trang {page}: lỗi {str(e)[:100]} "
                          f"(bỏ trang này, quét tiếp trang sau)", file=sys.stderr)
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
            time.sleep(0.15)
        print(f"[{site}] {cate}: tổng {len(out)} sản phẩm", flush=True)
    return list(out.values())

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
_CART_SEMAPHORE = threading.BoundedSemaphore(MAX_CART_REQUESTS)
class _RequestGate:
    """Giãn nhịp bắt đầu lượt gọi và nghỉ chung khi web báo quá tải."""
    def __init__(self, min_interval=0.04):
        self.min_interval = min_interval
        self.lock = threading.Lock()
        self.next_start = 0.0
        self.cooldown_until = 0.0
        self.overload_count = 0
    def acquire(self):
        while True:
            with self.lock:
                now = time.monotonic()
                start = max(now, self.next_start, self.cooldown_until)
                if start <= now + 0.001:
                    self.next_start = now + self.min_interval
                    return
                wait = start - now
            time.sleep(min(wait, 1.0))
    def report_overload(self, retry_after=None):
        with self.lock:
            self.overload_count += 1
            delay = retry_after if retry_after else min(60, 5 * (2 ** min(self.overload_count - 1, 4)))
            self.cooldown_until = max(self.cooldown_until, time.monotonic() + delay)
            return delay
_CART_GATE = _RequestGate()
_CACHE_LOCK = threading.Lock()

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
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar))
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
    def request(self, url, body=None, timeout=20):
        data = json.dumps(body).encode() if body is not None else None
        last = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=data,
                        headers=self.headers(body is not None))
                # Chặn tổng số lượt gọi giỏ đang bay + giãn nhịp bắt đầu.
                # Semaphore chỉ giữ trong lúc gọi mạng, không giữ khi ngủ
                # chờ thử lại nên không khóa các luồng khác.
                with _CART_SEMAPHORE:
                    _CART_GATE.acquire()
                    try:
                        with self.opener.open(req, timeout=timeout) as r:
                            txt = r.read().decode("utf-8", "ignore")
                            return r.status, json.loads(txt) if txt.strip() else None
                    except urllib.error.HTTPError as e:
                        body_text = e.read().decode("utf-8", "ignore")[:3000]
                        if e.code in (429, 503) and attempt < 2:
                            retry_after = None
                            try:
                                retry_after = min(120, float(e.headers.get("Retry-After")))
                            except Exception:
                                pass
                            _CART_GATE.report_overload(retry_after)
                            last = RuntimeError(f"HTTP {e.code} quá tải")
                            continue
                        return e.code, body_text
            except Exception as e:
                last = e
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
        raise last
    def clone(self):
        """Phiên con cho lưới kỳ hạn x % của CÙNG sản phẩm: opener/cookie
        jar riêng để chạy song song an toàn, nhưng cùng deviceId + cookie
        giỏ đã init nên server vẫn thấy đúng giỏ của sản phẩm này."""
        other = CartSession(self.site, self.code)
        other.device_id = self.device_id
        for cookie in self.jar:
            other.jar.set_cookie(cookie)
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

def http_get_json(url, site, product_code="", timeout=20, session=None):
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


def _only_zero_interest_product(p):
    """Bản sao sản phẩm chỉ còn gói 0% (đối tác/kỳ hạn/trả trước tối
    thiểu tính lại từ gói 0%); không còn gói 0% thì trả None."""
    pkgs = _zero_interest_packages(p)
    if not pkgs:
        return None
    out = dict(p)
    out["packages"] = [dict(x) for x in pkgs]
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
def company_ids(site, product_code="", session=None):
    """Lấy CompanyId từ financial-partners/get (server đòi CompanyIdList)."""
    with _CACHE_LOCK:
        if site in _COMPANY_CACHE: return list(_COMPANY_CACHE[site])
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
        _COMPANY_CACHE.setdefault(site, ids)
        return list(_COMPANY_CACHE[site])

_GRID_CACHE = {}
def _program_signature(feature_pkgs, percents, months):
    """Chữ ký chương trình trả góp đang chạy của 1 biến thể: bộ gói nổi
    bật (đối tác/kỳ hạn/% trả trước/lãi/mã gói) + danh sách % trả trước
    + danh sách kỳ hạn web trả tươi. Hai biến thể cùng họ + cùng
    saleProgramId mà chữ ký này giống hệt thì chương trình gói giống
    nhau, chỉ khác giá -> tiền trả trước/tiền tháng tính lại theo giá,
    không cần lấy lại lưới kỳ hạn x % (phần tốn thời gian nhất).
    Chữ ký khác (vd giá qua ngưỡng làm đổi kỳ hạn/%, hoặc gói bị off)
    thì bắt buộc lấy lưới riêng cho biến thể đó."""
    return (tuple(sorted(
                (str(x.get("partner")), x.get("months"),
                 x.get("downPercent"), x.get("interest"),
                 str(x.get("packageId"))) for x in feature_pkgs or [])),
            tuple(percents or []), tuple(months or []))

def probe_program(site, product_code, model_code=None, sale_program_id=None,
                  inventory_status_id=1):
    """Kiểm tra tươi chương trình gói của 1 biến thể mà KHÔNG lấy lưới
    kỳ hạn x %: initCart + feature + prepaid + months (4 lượt gọi).
    Trả chữ ký chương trình để so với biến thể đại diện cùng họ."""
    sess = CartSession(site, product_code)
    sess.init_cart(model_code, sale_program_id, inventory_status_id)
    cart = SITES[site]["cart"]
    def get(name, params=None):
        url = cart + FIN_ENDPOINTS[name]
        if params: url += "?" + urllib.parse.urlencode(params)
        return sess.request(url)
    fst, feature = get("feature")
    pkgs = parse_packages(feature) if fst == 200 else []
    _pst, prepaid = get("prepaid")
    _mst, months_payload = get("months", {"InventoryStatusId": 1,
                                          "IsSpecialBrief": -1, "CateCode": -1})
    percents = _options(prepaid, {"percent", "prepaidpercent"}, 0, 90)
    months = _options(months_payload, {"month", "months", "paymentmonth", "value"}, 3, 36)
    if not percents:
        percents = sorted({int(x["downPercent"]) for x in pkgs if x["downPercent"]}) or [20]
    if not months:
        months = sorted({x["months"] for x in pkgs}) or [12]
    return _program_signature(pkgs, percents, months)

def fetch_packages(site, product_code, model_code=None, sale_program_id=None,
                   inventory_status_id=1, session=None, steps=None,
                   product_price=None, meta=None):
    """Luồng đúng JS trang trả chậm (chốt 31/12/2026):
    initCart -> feature (gói nổi bật thật, nguồn chính) + prepaid + months,
    rồi getlistcompanyresult theo TỪNG kỳ hạn/% trả trước cụ thể:
    JS gọi {Month: term, Percent: percent, PackageId: -1,
    CompanyIdList: [partnerId]} (partnerId -1 = tất cả).
    Bản cũ gọi Month=0/Percent=0 nên trả 0 gói."""
    sess = session or CartSession(site, product_code)
    st, payload = sess.init_cart(model_code, sale_program_id, inventory_status_id)
    if steps is not None:
        steps["initCart"] = {"status": st, "body": str(payload)[:3000],
                             "cookies": [c.name for c in sess.jar]}
    cart = SITES[site]["cart"]
    def get(name, params=None):
        url = cart + FIN_ENDPOINTS[name]
        if params: url += "?" + urllib.parse.urlencode(params)
        return sess.request(url)
    fst, feature = get("feature")
    pkgs = parse_packages(feature) if fst == 200 else []
    pst, prepaid = get("prepaid")
    mst, months_payload = get("months", {"InventoryStatusId": 1,
                                         "IsSpecialBrief": -1, "CateCode": -1})
    raw_percents = _options(prepaid, {"percent", "prepaidpercent"}, 0, 90)
    raw_months = _options(months_payload, {"month", "months", "paymentmonth", "value"}, 3, 36)
    percents = raw_percents
    months = raw_months
    if not percents:
        percents = sorted({int(x["downPercent"]) for x in pkgs if x["downPercent"]}) or [20]
    if not months:
        months = sorted({x["months"] for x in pkgs}) or [12]
    # Xác nhận không có chương trình: cả 3 lượt gọi tươi đều thành
    # công (200) và đều rỗng (không gói nổi bật, không % trả trước,
    # không kỳ hạn) thì khỏi gọi lưới kỳ hạn x % nữa — lưới không thể
    # có gói khi web không trả chương trình nào. Chỉ cần 1 lượt lỗi
    # hoặc còn %/kỳ hạn là vẫn gọi lưới như cũ, không suy đoán.
    no_program = (fst == 200 and pst == 200 and mst == 200
                  and not pkgs and not raw_percents and not raw_months)
    if steps is not None:
        steps["feature"] = {"status": fst, "count": len(pkgs),
                            "packages": pkgs[:8], "rawHead": str(feature)[:3000]}
        steps["prepaid"] = {"status": pst, "percents": percents,
                            "rawHead": str(prepaid)[:1500]}
        steps["months"] = {"status": mst, "months": months,
                           "rawHead": str(months_payload)[:1500]}
    # Lưới kỳ hạn x % trả trước. Cache CHỈ trong cùng một lần đồng bộ và
    # chỉ dùng sau khi đã gọi tươi feature + prepaid + months cho mẫu này:
    # khóa gồm bộ packageId feature hiện tại + giá trả góp + danh sách
    # % trả trước + danh sách kỳ hạn hiện tại. Gói/%/tháng bị off qua
    # ngày/tháng sẽ làm khóa đổi -> lấy lưới mới, không giữ gói đã off.
    price_key = pkgs[0]["installmentPrice"] if pkgs else None
    # Số tiền trong lưới (trả trước/tiền tháng) tính theo giá sản phẩm,
    # nên khóa cache bắt buộc gồm giá; thiếu giá thì không dùng cache,
    # tránh lấy lưới của sản phẩm khác giá (lẫn số tiền).
    cache_key = (site, tuple(sorted(str(x["packageId"]) for x in pkgs)),
                 price_key, product_price, tuple(percents), tuple(months))
    use_cache = bool(pkgs and (product_price or price_key))
    if no_program:
        grid, mode, calls = [], "skip-no-program", 0
    elif use_cache and cache_key in _GRID_CACHE:
        with _CACHE_LOCK:
            grid = list(_GRID_CACHE.get(cache_key) or [])
        mode, calls = "cache", 0
    else:
        ids = company_ids(site, product_code, session=sess)
        def company_result(month, percent, company_list, session=None):
            params = {"Month": month, "Percent": percent, "PackageId": -1,
                      "ProductCode": product_code,
                      "InventoryStatusId": inventory_status_id or 1,
                      "CompanyIdList": company_list}
            url = cart + FIN_ENDPOINTS["companyResult"] + "?" + urllib.parse.urlencode(params)
            status, pl = (session or sess).request(url)
            return parse_packages(pl) if status == 200 else []
        def company_results_parallel(todo):
            """todo=[(month,percent,company_list)]: tối đa GRID_WORKERS
            luồng con, mỗi luồng một phiên clone của cùng sản phẩm.
            Tổng lượt gọi vẫn bị _CART_SEMAPHORE/_CART_GATE chặn chung."""
            if not todo:
                return []
            if GRID_WORKERS <= 1 or len(todo) == 1:
                out = []
                for m, pc, cl in todo:
                    out += company_result(m, pc, cl)
                return out
            def one(item):
                m, pc, cl = item
                clone = sess.clone() if hasattr(sess, "clone") else sess
                return company_result(m, pc, cl, session=clone)
            out = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=GRID_WORKERS) as ex:
                for got in ex.map(one, todo):
                    out += got
            return out
        combos = [(m, pc) for m in months for pc in percents]
        grid, mode, calls = [], None, 0
        # Thử combo đầu với -1 (tất cả, mặc định JS), rồi tất cả ID, rồi từng đối tác
        for cand in (["-1"], [",".join(str(i) for i in ids)] if ids else [],
                     [[str(i)] for i in ids]):
            cand = cand[0] if cand and isinstance(cand[0], list) else cand
            for company_list in (cand if isinstance(cand, list) else [cand]):
                if not company_list: continue
                calls += 1
                got = company_result(combos[0][0], combos[0][1], company_list)
                if got:
                    mode = company_list; grid += got; break
            if mode: break
        if mode:
            rest = combos[1:]
            if mode not in ("-1",) and "," not in mode:
                # Chỉ 1 đối tác trả gói: phải gọi từng đối tác, giới hạn tổng lượt
                todo = [(m, pc, str(i)) for (m, pc) in combos for i in ids]
                todo = [t for t in todo if not (t[0] == combos[0][0] and t[1] == combos[0][1] and t[2] == mode)][:160]
                calls += len(todo); grid += company_results_parallel(todo)
            else:
                todo = [(m, pc, mode) for m, pc in rest]
                calls += len(todo); grid += company_results_parallel(todo)
        if use_cache:
            with _CACHE_LOCK:
                _GRID_CACHE[cache_key] = list(grid)
    seen = {(x["partner"], x["months"], x["downPercent"], x["monthly"], x["packageId"]) for x in pkgs}
    for x in grid:
        k = (x["partner"], x["months"], x["downPercent"], x["monthly"], x["packageId"])
        if k not in seen: seen.add(k); pkgs.append(x)
    pkgs.sort(key=lambda x: (x["partner"], x["months"], x["downPercent"] or 0))
    if steps is not None:
        steps["companyResult"] = {"count": len(grid), "mode": mode, "calls": calls,
                                  "combos": len(months) * len(percents)}
        steps["packages"] = pkgs[:8]
    if meta is not None:
        # Chữ ký lấy từ feature tươi của chính lần gọi này (trước khi
        # gộp lưới) để biến thể khác giá so sánh khi probe.
        meta["signature"] = _program_signature(
            parse_packages(feature) if fst == 200 else [], percents, months)
    return pkgs, feature

SITE_BY_SOURCE = {v["source"]: k for k, v in SITES.items()}

def _valid_package(x, price):
    """Gói có khớp giá sản phẩm không: trả trước ≈ % x giá và tiền
    tháng ≈ vay*(1+lãi phẳng%/tháng*số tháng)/số tháng (làm tròn 500).
    Lệch hẳn = gói của sản phẩm khác lẫn vào, loại bỏ."""
    import math
    if not x.get("partner") or not (1 <= (x.get("months") or 0) <= 60):
        return False
    if not price:
        return True
    pct = x.get("downPercent")
    if pct is None and x.get("downAmount") is not None:
        pct = x["downAmount"] / price * 100
    if pct is None:
        return not (x.get("downAmount") or 0) > price
    if pct < 0 or pct > 95:
        return False
    if x.get("downAmount") is not None and abs(
            x["downAmount"] - price * pct / 100) > max(10000, price * 0.02):
        return False
    if x.get("monthly") is not None and x.get("interest") is not None:
        down = round(price * pct / 100 / 1000) * 1000
        loan = max(price - down, 0)
        expected = math.ceil(
            loan * (1 + x["interest"] / 100 * x["months"])
            / x["months"] / 500) * 500
        if abs(x["monthly"] - expected) > max(2000, expected * 0.04):
            return False
    return True

def _apply_packages(p, pkgs):
    pkgs = [x for x in (pkgs or []) if _valid_package(x, p.get("price"))]
    if not pkgs:
        return
    p["packages"] = [dict(x) for x in pkgs]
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
    """Tính lại số tiền của bộ gói chương trình theo giá biến thể khác:
    trả trước = làm tròn nghìn (% x giá), tiền tháng =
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
        y.update({"downAmount": down, "monthly": monthly,
                  "installmentPrice": price,
                  "totalInstallment": monthly * months,
                  "totalPay": down + monthly * months,
                  "diffAmount": monthly * months - loan})
        out.append(y)
    return out

def enrich_installment(products, errors, workers=None):
    """Lấy gói chi tiết ĐANG CHẠY cho toàn bộ sản phẩm chính có mã.

    Cơ chế chốt 31/12/2026 18:31 theo anh dặn: mỗi lần đồng bộ
    (07:30 mỗi ngày, bấm tay) đều lấy gói tươi từ web, KHÔNG dùng lại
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
    - Cache lưới trong fetch_packages chỉ dùng sau khi đã gọi tươi
      feature/prepaid/months và khóa gồm bộ packageId + % + kỳ hạn."""

    todo = [p for p in products if p.get("code")]
    for p in todo:
        # Xóa mọi gói/đối tác/kỳ hạn cũ dính trên sản phẩm trước khi lấy
        # tươi: web trả rỗng/lỗi thì sản phẩm để trống gói, không giữ
        # gói đã off của lần quét trước.
        for k in ("packages", "partners", "terms", "termsAll",
                  "downPaymentPercent", "interest"):
            p.pop(k, None)
    # Họ biến thể + chương trình -> các mức giá trong họ.
    families = {}
    for p in todo:
        site = SITE_BY_SOURCE.get(p["source"], "tgdd")
        fam = str(p.get("familyCode") or p.get("modelCode") or p["code"])
        key = (site, fam, p.get("saleProgramId"))
        families.setdefault(key, {}).setdefault(p.get("price"), []).append(p)
    family_list = list(families.values())
    price_groups = sum(len(v) for v in family_list)
    print(f"  gói trả góp: lấy tươi toàn bộ {len(todo)} sản phẩm "
          f"({len(family_list)} họ biến thể/chương trình, {price_groups} mức giá; "
          f"mỗi mức giá kiểm tra tươi chương trình, trùng chữ ký thì dùng "
          f"chung gói tính lại theo giá; không dùng lại gói cũ)", flush=True)
    workers = workers or PACKAGE_WORKERS
    print(f"  chạy song song: {workers} họ sản phẩm cùng lúc, "
          f"lưới mỗi sản phẩm tối đa {GRID_WORKERS} luồng con, "
          f"tổng lượt gọi giỏ đang bay tối đa {MAX_CART_REQUESTS}.", flush=True)
    stats = {"full": 0, "reused": 0, "diff": 0}
    stats_lock = threading.Lock()
    def bump(key):
        with stats_lock:
            stats[key] += 1
    def full_fetch(group, rep_index=0):
        p = group[min(rep_index, len(group) - 1)]
        site = SITE_BY_SOURCE.get(p["source"], "tgdd")
        meta = {}
        pkgs, _ = fetch_packages(site, p["code"], p.get("modelCode"),
                                 p.get("saleProgramId"),
                                 p.get("inventoryStatusId") or 1,
                                 product_price=p.get("price"), meta=meta)
        bump("full")
        return pkgs, meta.get("signature")
    def job(price_map):
        """Trả [(nhóm cùng giá, gói, lỗi)] cho 1 họ biến thể."""
        subgroups = sorted(price_map.values(), key=len, reverse=True)
        results, rep_pkgs, rep_sig = [], None, None
        for i, group in enumerate(subgroups):
            p = group[0]
            try:
                if i == 0 or not rep_pkgs:
                    pkgs, sig = full_fetch(group)
                    if pkgs and rep_pkgs is None:
                        rep_pkgs, rep_sig = pkgs, sig
                    results.append((group, pkgs, None))
                    continue
                site = SITE_BY_SOURCE.get(p["source"], "tgdd")
                sig = probe_program(site, p["code"], p.get("modelCode"),
                                    p.get("saleProgramId"),
                                    p.get("inventoryStatusId") or 1)
                recalc = (_recalc_packages(rep_pkgs, p.get("price"))
                          if sig == rep_sig else None)
                if recalc:
                    bump("reused")
                    results.append((group, recalc, None))
                else:
                    # Chương trình khác theo giá (hoặc không tính lại
                    # được): lấy lưới riêng, không suy đoán.
                    bump("diff")
                    pkgs, _sig = full_fetch(group)
                    results.append((group, pkgs, None))
            except Exception as e:
                results.append((group, [], str(e)[:300]))
        return results
    done = 0
    next_report = 250
    failed = []
    # as_completed thay ex.map: họ nào xong trước xử lý/báo trước,
    # màn hình không còn đứng im chờ họ đầu danh sách chạy lâu.
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(job, price_map) for price_map in family_list]
        for fut in concurrent.futures.as_completed(futures):
            results = fut.result()
            for group, pkgs, err in results:
                done += len(group)
                if err or not pkgs:
                    failed.append((group, err))
                else:
                    for p in group:
                        _apply_packages(p, pkgs)
            if done >= next_report or done == len(todo):
                print(f"  trả góp chi tiết: {done}/{len(todo)} sản phẩm", flush=True)
                next_report += 250
    if failed:
        # Thử lại nhóm lỗi/rỗng bằng biến thể đại diện khác, lấy lưới
        # đầy đủ, vẫn chỉ nhận gói tươi.
        print(f"  trả góp: thử lại {len(failed)} mức giá lỗi/rỗng...", flush=True)
        time.sleep(3)
        still = []
        def retry(item):
            group, _err = item
            try:
                pkgs, _sig = full_fetch(group, rep_index=1)
                return group, pkgs, None
            except Exception as e:
                return group, [], str(e)[:300]
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            retry_futures = [ex.submit(retry, item) for item in failed]
            for fut in concurrent.futures.as_completed(retry_futures):
                group, pkgs, err = fut.result()
                if err or not pkgs:
                    still.append((group, err))
                else:
                    for p in group:
                        _apply_packages(p, pkgs)
        for group, err in still:
            for p in group:
                if len(errors) < 2000:
                    errors.append({"site": p["source"], "code": p["code"],
                                   "name": p.get("name") or "",
                                   "stage": "installment",
                                   "error": err or "web không trả gói đang chạy (đã thử lại)"})
    got = sum(1 for p in todo if p.get("packages"))
    got_zero = sum(1 for p in todo if _zero_interest_packages(p))
    print(f"Gói trả góp chi tiết: {got}/{len(todo)} sản phẩm có gói đang chạy "
          f"({got_zero} sản phẩm có gói 0% lãi suất) "
          f"từ API ({stats['full']} lần lấy lưới đầy đủ, "
          f"{stats['reused']} mức giá dùng chung chương trình tính lại theo giá, "
          f"{stats['diff']} mức giá chương trình khác phải lấy riêng, "
          f"{len(todo) - got} sản phẩm web không trả gói/lỗi).")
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

def partial_scan_reason(old_products, new_products):
    """Chốt chặn ghi đè: bản quét mới hụt hẳn so với bản đang dùng thì
    giữ bản cũ (lịch tự thử lại sau 15 phút), không để nhân viên dùng
    dữ liệu thiếu. Ngưỡng rộng để thay đổi danh mục thật không bị chặn:
    tổng giảm >15% hoặc 1 web giảm >40% trong nửa ngày là bất thường.

    Chỉ so các nguồn đang bật và chỉ đếm biến thể CÓ GÓI 0%: Điện
    Máy Xanh tạm bỏ từ 01/01/2027 và từ 01/01/2027 11:13 dữ liệu
    chỉ giữ sản phẩm có gói 0%, nên dữ liệu cũ còn DMX/sản phẩm
    không gói/chỉ gói có lãi không làm lần quét đầu tiên theo phạm
    vi mới bị chặn nhầm. Ngược lại, nếu web lỗi làm số sản phẩm có
    gói 0% hụt hẳn thì vẫn chặn ghi đè, giữ dữ liệu cũ.
    """
    old_products = [p for p in old_products or []
                    if (p.get("source") or "") in ENABLED_SOURCES
                    and _zero_interest_packages(p)]
    new_products = [p for p in new_products or []
                    if (p.get("source") or "") in ENABLED_SOURCES
                    and _zero_interest_packages(p)]
    if not old_products or not new_products:
        return ""
    if len(new_products) < len(old_products) * 0.85:
        return (f"tổng biến thể có gói 0% giảm từ {len(old_products)} xuống "
                f"{len(new_products)} (>15%)")
    def counts(rows):
        c = {}
        for p in rows:
            c[p.get("source") or "?"] = c.get(p.get("source") or "?", 0) + 1
        return c
    old_c, new_c = counts(old_products), counts(new_products)
    for src, n in old_c.items():
        if n >= 50 and new_c.get(src, 0) < n * 0.6:
            return f"{src} giảm từ {n} xuống {new_c.get(src, 0)} biến thể có gói 0% (>40%)"
    return ""

def write_data(data, out):
    """Ghi data.json đầy đủ trên máy shop + bản web rút gọn cạnh nhau.

    data.json giữ nguyên mọi trường API trả (có thể ~445 MB). Bản rút
    gọn data-web.json/data.js (webdata.py: bỏ trường thừa, gộp bộ
    gói/khuyến mại trùng) để đẩy GitHub dưới giới hạn 100 MB/file và
    nhân viên tải nhanh; data.js nhúng window.TOOL_DATA để mở trực
    tiếp file:// trên Windows vẫn đọc được dữ liệu thật."""
    text = json.dumps(data, ensure_ascii=False, indent=2)
    out.write_text(text, encoding="utf-8")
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
    ap.add_argument("--force", action="store_true", help="ghi đè dữ liệu kể cả khi bản quét mới hụt hẳn so với bản cũ (bỏ chốt chặn đầy đủ)")
    ap.add_argument("--probe-installment", action="store_true",
                    help="dò endpoint trả chậm: tải trang /tra-cham-tai-chinh mẫu + JS, trích chuỗi API, ghi probe-tra-cham.json")
    a = ap.parse_args()

    if a.probe_installment:
        return probe_installment()
    if a.test_installment:
        return test_installment()
    if a.test_variants:
        return test_variants()
    errors, merged = [], {}
    print("Phạm vi đồng bộ: TopZone + Thế Giới Di Động. "
          "Điện Máy Xanh đang tạm bỏ để đồng bộ nhanh hơn.")
    for site in ([a.only] if a.only else list(ENABLED_SITES)):
        try:
            rows = scan_site(site, a.limit, errors)
        except Exception as e:
            errors.append({"site": site, "error": str(e)})
            print(f"[{site}] lỗi: {e}", file=sys.stderr)
            continue
        for r in rows:
            key = r["code"] or (r["source"] + "|" + r["name"].lower())
            # tz quét trước nên Apple giữ bản TopZone khi trùng mã
            merged.setdefault(key, r)
    products = sorted(merged.values(), key=lambda r: (r["source"] != "topzone.vn", r["name"]))
    if products and not a.no_variants:
        products = expand_variants(products, errors)
        products.sort(key=lambda r: (r["source"] != "topzone.vn", r["name"]))
    scanned_products = products
    if products and not a.no_installment:
        # Mỗi lần đồng bộ lấy gói tươi đang chạy, không dùng lại gói cũ
        # trong data.json (gói có thể bị off qua ngày/tháng dù giá không đổi).
        enrich_installment(products, errors)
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
    if out.exists():
        try:
            old_products = json.loads(out.read_text(encoding="utf-8")).get("products") or []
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
    reason = partial_scan_reason(old_products, products) if full_run else ""
    if reason and not a.force:
        write_completeness_report(
            stats, data["updatedAt"],
            f"KHÔNG ghi đè dữ liệu đang dùng: bản quét mới hụt ({reason}). "
            f"Giữ nguyên bản cũ, lịch đồng bộ sẽ tự thử lại; muốn ghi đè "
            f"bất chấp thì chạy python sync.py --force.")
        print(f"CHƯA ghi đè dữ liệu: bản quét mới hụt ({reason}). "
              f"Giữ nguyên bản cũ cho nhân viên dùng, lịch sẽ tự thử lại "
              f"sau 15 phút. Xem kiem-tra-du-lieu.md.", file=sys.stderr)
        return 1
    write_completeness_report(
        stats, data["updatedAt"],
        "đã ghi dữ liệu mới" + (" (ghi đè theo --force dù hụt)" if reason else "") + ".")
    data["changes"] = compute_changes(old_products, products)
    write_change_report(data["changes"], data["updatedAt"])
    js_out = write_data(data, out)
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

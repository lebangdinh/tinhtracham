#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tạo bản dữ liệu web rút gọn (data-web.json + data.js) cho GitHub Pages.

data.json đầy đủ trên máy shop có thể tới ~445 MB (7.760 biến thể, mỗi
biến thể lặp lại toàn bộ gói trả góp + khuyến mại + trường thô của API),
vượt giới hạn 100 MB/file của GitHub và tải rất chậm cho nhân viên.

Bản web rút gọn giữ đúng mọi thông tin tool hiển thị/tính toán, chỉ:
- bỏ trường tool không dùng (installment.raw, packageName, companyId,
  brand/category/modelCode... — vẫn còn nguyên trong data.json máy shop);
- gộp bộ gói trả góp trùng nhau giữa các biến thể thành pkgSets dùng
  chung, khuyến mại trùng thành promoSets, tên đối tác thành bảng tra;
- ghi dạng mảng gọn, JSON 1 dòng (GitHub Pages tự nén khi truyền).

index.html tự mở rộng bản rút gọn (v=2) thành đúng cấu trúc cũ, và vẫn
đọc được data.js/data.json bản đầy đủ cũ.
"""
import html
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Điện Máy Xanh tạm bỏ khỏi phạm vi đồng bộ/hiển thị từ 01/01/2027
# theo anh chốt để đồng bộ nhanh hơn. Lọc ngay khi đóng gói bản web
# để dữ liệu cũ còn DMX cũng không hiện trên tool; muốn bật lại sau
# này thì gỡ nguồn này khỏi DISABLED_SOURCES (cùng lúc với sync.py
# và index.html).
DISABLED_SOURCES = {"dienmayxanh.com"}

# Chỉ đóng gói sản phẩm CÓ ÍT NHẤT 1 GÓI 0% LÃI SUẤT và bỏ mọi gói
# có lãi (anh chốt 01/01/2027 11:13): dữ liệu cũ còn sản phẩm
# không gói/chỉ gói có lãi cũng bị lọc ngay khi đóng gói bản web,
# anh không phải quét lại. Gói thiếu lãi suất không phải 0% (không
# suy đoán). sync.py kiểm tra tươi toàn bộ rồi mới lọc ở data.json;
# ở đây là lớp lọc thứ hai cho dữ liệu cũ. Muốn hiện lại gói có lãi
# thì gỡ bộ lọc này cùng lúc với sync.py/index.html rồi đồng bộ lại.
ONLY_WITH_PACKAGES = True
ONLY_ZERO_INTEREST_PACKAGES = True


def _is_zero_interest_package(x):
    rate = (x or {}).get("interest")
    return (isinstance(rate, (int, float)) and not isinstance(rate, bool)
            and abs(rate) <= 1e-9)


def _zero_interest_packages(p):
    return [x for x in ((p or {}).get("packages") or [])
            if _is_zero_interest_package(x)]


def _installment_price_from_packages(pkgs):
    """Giá trả chậm (installmentPrice) xuất hiện nhiều nhất trong gói.
    Giá này có thể khác giá hiển thị/khuyến mại (OPPO Find X10 Pro
    Max 01/01/2027: hiển thị 46,9 triệu, gói 0% tính trên 49,9
    triệu) nên bản web rút gọn phải giữ riêng, không bỏ như trường
    thừa."""
    counts = {}
    for x in pkgs or []:
        v = (x or {}).get("installmentPrice")
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
            counts[int(v)] = counts.get(int(v), 0) + 1
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]


# Làm sạch chữ khuyến mại khi đóng gói bản web (anh báo 31/12/2026
# 19:37): dữ liệu đã quét có thể chứa HTML thô kiểu '<A href="https://
# www.thegioididong.com/tin-tuc/..." target=_blank>(Xem chi tiết tại
# đây)</EM></A></FONT>'. Bản rút gọn đẩy GitHub phải sạch thẻ/link thô;
# sync.py làm sạch ở nguồn quét và index.html làm sạch khi hiển thị
# nên dữ liệu cũ cũng sạch ngay, không phải quét lại.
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
    s = re.sub(r"</?[a-z][a-z0-9:-]*\b[^<>]*$", " ", s, flags=re.I)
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


def clean_promos(values):
    out = []
    for v in values or []:
        t = clean_promo_text(v)
        if t and t not in out:
            out.append(t)
    return out


def build_web_data(data):
    """data đầy đủ -> dict rút gọn v2 (JSON-serializable)."""
    sources = [s for s in (data.get("sources") or [])
               if s not in DISABLED_SOURCES]
    partners, partner_idx = [], {}
    promo_sets, promo_idx = [], {}
    pkg_sets, pkg_idx = [], {}
    image_sets, image_idx = [], {}
    products = []

    def pidx(name):
        if name not in partner_idx:
            partner_idx[name] = len(partners)
            partners.append(name)
        return partner_idx[name]

    for p in data.get("products") or []:
        source = p.get("source") or ""
        if source in DISABLED_SOURCES:
            continue
        zero_pkgs = _zero_interest_packages(p)
        if ONLY_ZERO_INTEREST_PACKAGES and not zero_pkgs:
            continue
        if ONLY_WITH_PACKAGES and not zero_pkgs:
            continue
        if source not in sources:
            sources.append(source)
        promo = clean_promos(p.get("promo") or [])
        pkey = json.dumps(promo, ensure_ascii=False)
        if pkey not in promo_idx:
            promo_idx[pkey] = len(promo_sets)
            promo_sets.append(promo)
        for x in zero_pkgs:
            pidx(x.get("partner") or "")
        inst_price = (p.get("installmentPrice")
                      or _installment_price_from_packages(zero_pkgs)
                      or p.get("price") or 0)
        # Phần tử thứ 8 của mỗi gói là installmentPrice (giá trả
        # chậm gói tính trên, có thể khác giá hiển thị ở cột giá của
        # dòng sản phẩm); index.html bản cũ bỏ qua phần tử thừa này.
        pkgs = [[partner_idx[x.get("partner") or ""], x.get("months"),
                 x.get("downPercent"), 0, x.get("monthly"),
                 x.get("downAmount"), x.get("diffAmount"),
                 x.get("installmentPrice") or inst_price]
                for x in zero_pkgs]
        gkey = json.dumps(pkgs, ensure_ascii=False, separators=(",", ":"))
        if gkey not in pkg_idx:
            pkg_idx[gkey] = len(pkg_sets)
            pkg_sets.append(pkgs)
        url = p.get("url") or ""
        for prefix in (f"https://www.{source}", f"https://{source}"):
            if url.startswith(prefix + "/"):
                url = url[len(prefix):]
                break
        inst = p.get("installment") or {}
        downs = [x["downPercent"] for x in zero_pkgs
                 if x.get("downPercent") is not None]
        row = [p.get("name") or "", p.get("price") or 0, sources.index(source),
               p.get("code") or "", url, promo_idx[pkey], pkg_idx[gkey],
               1, p.get("stock"),
               1 if p.get("canBuy") else 0,
               min(downs) if downs else None,
               p.get("fee")]
        # Đối tác/kỳ hạn suy ra từ gói 0% còn lại; không lưu extras
        # partners/terms cũ vì có thể còn đối tác/kỳ hạn chỉ có gói
        # có lãi đã bị bỏ.
        extras = {}
        # Ảnh sản phẩm từ các web đang bật (sync.py extract_image), gộp trùng qua
        # imageSets cho nhẹ. Luôn ghi extras (hoặc None) ở vị trí 12 rồi
        # chỉ số ảnh ở vị trí 13: bản index.html cũ vẫn đọc được extras,
        # bản mới đọc thêm ảnh; dữ liệu cũ chưa có ảnh thì -1.
        image = str(p.get("image") or "")
        if image and image not in image_idx:
            image_idx[image] = len(image_sets)
            image_sets.append(image)
        row.append(extras or None)
        row.append(image_idx[image] if image else -1)
        # Vị trí 14: giá trả chậm của sản phẩm (khác giá hiển thị ở
        # vị trí 1 khi khuyến mại không áp dụng trả chậm đặc biệt).
        row.append(inst_price)
        products.append(row)

    return {"v": 2, "installmentPriceVersion": 1,
            "updatedAt": data.get("updatedAt"),
            "onlyWithPackages": ONLY_WITH_PACKAGES,
            "onlyZeroInterestPackages": ONLY_ZERO_INTEREST_PACKAGES,
            "sources": sources,
            "disabledSources": sorted(DISABLED_SOURCES),
            "changes": data.get("changes"),
            "completeness": data.get("completeness"),
            "partners": partners, "promoSets": promo_sets, "imageSets": image_sets,
            "pkgSets": pkg_sets, "products": products}


def write_web_files(data, folder=HERE):
    """Ghi data-web.json (JSON gọn) + data.js (nhúng cho file:// và
    GitHub Pages) từ data đầy đủ. Trả (web_path, js_path, size_bytes)."""
    folder = Path(folder)
    web = build_web_data(data)
    text = json.dumps(web, ensure_ascii=False, separators=(",", ":"))
    web_path = folder / "data-web.json"
    web_path.write_text(text, encoding="utf-8")
    js_path = folder / "data.js"
    js_path.write_text("window.TOOL_DATA = " + text.replace("</", "<\\/") + ";\n",
                       encoding="utf-8")
    return web_path, js_path, len(text.encode("utf-8"))


def ensure_web_files(folder=HERE):
    """Đảm bảo data-web.json/data.js khớp data.json hiện tại.

    Dùng lại bản rút gọn nếu mới hơn data.json (sync.py vừa ghi), tránh
    đọc lại file đầy đủ ~445 MB mỗi lần đẩy. Chưa có/cũ hơn thì tạo từ
    data.json — anh không phải quét lại dữ liệu.
    Trả (web_path, js_path, size_bytes) hoặc None nếu chưa có data.json.
    """
    folder = Path(folder)
    full = folder / "data.json"
    web_path, js_path = folder / "data-web.json", folder / "data.js"
    if not full.exists():
        return None
    if (web_path.exists() and js_path.exists()
            and web_path.stat().st_mtime >= full.stat().st_mtime
            and js_path.stat().st_mtime >= full.stat().st_mtime):
        # Bản rút gọn cũ có thể còn Điện Máy Xanh dù mới hơn data.json
        # (quét trước khi tạm bỏ mảng này). Chỉ tái dùng khi chắc chắn
        # không còn nguồn đang tắt; còn thì đóng gói lại từ data.json
        # (build_web_data sẽ lọc DMX), anh không phải quét lại.
        try:
            old_web = web_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            old_web = ""
        if (not any(src in old_web for src in DISABLED_SOURCES)
                and '"onlyZeroInterestPackages":true' in old_web
                and '"installmentPriceVersion":1' in old_web):
            return web_path, js_path, web_path.stat().st_size
        print("Bản dữ liệu web cũ còn Điện Máy Xanh (đang tạm bỏ), "
              "còn sản phẩm/gói không phải 0% lãi suất hoặc chưa có "
              "giá trả chậm riêng — đóng gói lại chỉ TopZone + Thế "
              "Giới Di Động, chỉ gói 0% và giữ giá trả chậm, "
              "không quét lại...")
    print("Đang nén dữ liệu cho GitHub (bỏ trường thừa, gộp gói/khuyến mại "
          "trùng) — dữ liệu đầy đủ trên máy giữ nguyên...")
    data = json.loads(full.read_text(encoding="utf-8"))
    return write_web_files(data, folder)

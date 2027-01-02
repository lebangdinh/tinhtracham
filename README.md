# Tính Trả Chậm ICT — 351 Nguyễn Hữu Thọ

Data lấy chính xác từ **topzone.vn / thegioididong.com**, không tự sáng tạo
data. Apple ưu tiên topzone.vn. Trường nào web không hiển thị thì để trống
("Chưa có dữ liệu"), không suy đoán. **Điện Máy Xanh
(dienmayxanh.com) tạm bỏ khỏi phạm vi đồng bộ/hiển thị từ 01/01/2027**
theo anh chốt để đồng bộ nhanh hơn; cấu hình DMX vẫn giữ trong `sync.py`
để sau bật lại được. Các mục lịch sử phía dưới nhắc 3 web là cách chạy cũ.

## File
- `index.html` — giao diện tool (tìm viết tắt, sửa giá, nhập trả trước trực tiếp
  có dấu chấm, phí thu hộ 12.000đ/tháng bật/tắt, kỳ hạn theo sản phẩm).
  Nạp `data.js` (`window.TOOL_DATA`) cùng thư mục trước nên mở trực tiếp
  bằng file:// trên Windows vẫn đọc được data thật; `fetch('data.json')`
  chỉ là dự phòng khi chạy qua web/GitHub Pages. Chưa có data thì dùng
  dữ liệu mẫu và ghi rõ "demo".
- `sync.py` — script đồng bộ (Python 3, chỉ thư viện chuẩn).
- `seeds.json` — file danh mục/sản phẩm cũ, `sync.py` hiện quét theo
  `SITES`/`ENABLED_SITES`; Điện Máy Xanh đang tạm bỏ nên không còn seed DMX.
- `data.json` + `data.js` — kết quả đồng bộ (kèm `updatedAt`, `sources`,
  `errors`); `sync.py` ghi cả hai, `data.js` để mở file:// trực tiếp.
- `.github/workflows/sync.yml` — mẫu GitHub Actions chỉ kiểm tra file khi bấm tay; dữ liệu do máy shop đồng bộ thứ 2 + thứ 6 07:30 hoặc chạy tay rồi đẩy lên.

## Chạy đồng bộ thủ công
```bash
cd tool-tra-gop
python3 sync.py --limit 5     # test ít sản phẩm trước
python3 sync.py               # đồng bộ theo seeds.json
python3 -m http.server 8000   # mở http://localhost:8000 xem tool
```
Mở `index.html` trực tiếp bằng file:// vẫn dùng được: tool nạp `data.js`
bằng thẻ script (trình duyệt chỉ chặn `fetch('data.json')` từ file cục bộ,
nên fetch chỉ là dự phòng khi chạy qua web/GitHub Pages). Ba file
`index.html`, `data.js`, `data.json` phải nằm cùng thư mục.

## Đưa lên GitHub Pages (index.html + data.js + data.json)
1. Tạo repo mới trên GitHub (anh tự tạo, chưa có repo/quyền thì chưa đăng).
2. Đẩy các file trong thư mục này lên repo (giữ `.github/workflows/sync.yml`
   ở gốc repo để Actions chạy; nếu tool nằm trong thư mục con, sửa đường dẫn
   `python3 sync.py` và `git add data.json data.js` cho khớp).
3. Repo → Settings → Pages → Source: Deploy from a branch → `main` / `(root)`.
4. Repo → Settings → Actions → General → Workflow permissions:
   "Read and write permissions" (để Actions commit `data.json`/`data.js`).
5. Máy shop đồng bộ thứ 2 + thứ 6 lúc 07:30 giờ Việt Nam hoặc chạy
   tay bằng `chay-dong-bo.bat`, xong tự đẩy dữ liệu lên. Kiểm tra
   log + mục `errors` trong `data.json`.

## Giới hạn đã biết
- Chưa xác định được API/JSON nội bộ công khai của 3 web; `sync.py` đọc HTML
  công khai (JSON-LD + link trả chậm + dòng khuyến mại hiển thị).
- Gói trả góp chi tiết theo từng đối tác/kỳ hạn trên trang `/tra-cham-tai-chinh`
  được nạp bằng JavaScript phía trình duyệt; HTML tĩnh có thể không chứa đủ
  thẻ gói. Khi đó `partners`/`termsAll` lấy được phần hiển thị, `terms` theo
  từng đối tác để trống thay vì suy đoán. Muốn khớp 100% từng thẻ gói cần
  xác định API nội bộ qua DevTools > Network trên máy thật, hoặc dùng trình
  duyệt tự động (nặng hơn, dễ bị chặn hơn).
- Web có thể chặn bot/đổi cấu trúc: script có nghỉ 1 giây giữa các trang,
  ghi lỗi vào `errors`, không bypass captcha/đăng nhập.
- Giá/khuyến mại trên web có thể khác tại cửa hàng; tool cho sửa giá khi tư vấn
  và luôn hiển thị nguồn + thời gian cập nhật.

## Anh làm trên GitHub bằng web (không cần cài app/máy Windows)
1. Vào github.com, đăng nhập, bấm **+ → New repository**, đặt tên ví dụ
   `tool-tra-gop`, chọn Public, bấm **Create repository**.
2. Trong repo trống, bấm **uploading an existing file**, kéo thả các file:
   `index.html`, `sync.py`, `seeds.json`, `README.md` (và `data.json` nếu có),
   bấm **Commit changes**. Riêng `.github/workflows/sync.yml`: bấm
   **Add file → Create new file**, gõ tên `.github/workflows/sync.yml`,
   dán nội dung file đó, Commit.
3. **Settings → Pages**: Source = Deploy from a branch, Branch = `main`,
   thư mục `/ (root)`, Save. Sau 1-2 phút GitHub hiện link dạng
   `https://<tên-github>.github.io/tool-tra-gop/` — gửi link này cho nhân viên.
4. **Settings → Actions → General → Workflow permissions**: chọn
   **Read and write permissions**, Save.
5. Tab **Actions → Sync data tra gop → Run workflow** để chạy đồng bộ ngay
   lần đầu; sau đó máy shop tự chạy thứ 2 + thứ 6 07:30 giờ VN hoặc chạy tay. Mở `data.json` trong repo
   kiểm tra `updatedAt`, số sản phẩm và `errors`.
6. Nếu Actions báo lỗi/không lấy được data: chụp màn hình log gửi lại để sửa,
   đừng tự sửa số trong `data.json`.


## Gói trả góp chi tiết (đối tác/kỳ hạn)

Bản mới tự lấy gói chi tiết theo từng đối tác/kỳ hạn/% trả trước/lãi suất cho toàn bộ sản phẩm chính khi chạy `chay-dong-bo.bat` (endpoint `/installment/Financial/getlistcompanyresult` qua cart gateway của từng web). Trước khi quét full, anh chạy thử 1 sản phẩm mẫu mỗi web:

```
python sync.py --test-installment
```

Xem màn hình hiện số gói lấy được; nếu lỗi, gửi lại file `test-tra-gop.json` trong thư mục tool. Quét nhanh không lấy gói chi tiết: `python sync.py --no-installment`.

Cập nhật 31/12/2026: feature là nguồn gói chính; getlistcompanyresult gọi theo từng Month/Percent cụ thể như JS web.

## Cập nhật 31/12/2026 — bỏ 5 nhóm + tối ưu + gói chép đè
- Bỏ khỏi quét: PC máy in, màn hình máy tính, máy lọc không khí, nồi cơm điện, bếp điện (anh chốt 31/12/2026); nhóm còn lại giữ nguyên. Ước còn khoảng 5.227 sản phẩm từ 6.885.
- `enrich_installment` lấy gói tươi mỗi lần đồng bộ, không dùng lại gói cũ (chốt 31/12/2026 18:31, xem mục cuối); biến thể cùng `modelCode` + giá + chương trình dùng chung một lần `fetch_packages` tươi trong cùng lần quét.
- Zip cập nhật không chứa `data.json`/`data.js`: chép đè file chương trình vào thư mục cũ, dữ liệu đã quét giữ nguyên, không quét lại từ đầu. Không xóa `device-id.txt`.

## Biến thể dung lượng/màu + thêm/bớt nhóm hàng (31/12/2026)
API danh mục chỉ trả 1 biến thể đại diện/mẫu; `expand_variants` gọi
`/Product/GetProductDetail` từng mẫu, lấy mọi mã biến thể từ
`filter[].values[].productCodes` + `lstUrlMapProductCode`, rồi chi tiết
từng biến thể (giá/khuyến mại riêng). Thử: `python sync.py --test-variants`.
Thêm/bớt nhóm: sửa danh sách `cats` của từng web trong khối `SITES` đầu
`sync.py` (thêm mã nhóm = quét thêm, xóa mã = bỏ), chạy lại đồng bộ;
zip cập nhật không chứa data.json/data.js nên chép đè giữ dữ liệu cũ.

## Hiển thị gọn biến thể + gói đại diện (31/12/2026 18:12)
`index.html` gộp ở tầng hiển thị/tìm kiếm: cùng nguồn + cùng cấu hình
(tên đã bỏ màu sắc) + cùng giá thì 1 dòng đại diện, hợp nhất
packages/partners/terms/promo của các màu; màu khác giá tách dòng riêng
và ghi rõ mức giá còn lại. Chi tiết chỉ hiện mỗi đối tác 1 gói tốt nhất
(lãi thấp nhất/0% trước, chênh lệch/tổng trả thấp, tiền/tháng thấp, kỳ hạn
dài, trả trước thấp); danh sách đầy đủ ẩn sau `<details>` “Xem tất cả”.
Zip cập nhật không chứa data.json/data.js: chép đè giữ dữ liệu, tải lại
trang, không cần quét lại.

## Nút Đồng bộ dữ liệu + máy chủ cục bộ (31/12/2026)
Trình duyệt ở file:// hoặc GitHub Pages không được phép chạy `sync.py`
trên máy shop, nên nút **🔄 Đồng bộ dữ liệu** ở hai nơi đó chỉ hiện
hướng dẫn. Muốn bấm nút là đồng bộ thật: bấm đúp `chay-may-chu.bat`
(chạy `server.py`, chỉ thư viện chuẩn, nghe ở `127.0.0.1:8765`, chỉ
phục vụ `index.html`/`data.js`/`data.json`), tool tự mở tại
`http://127.0.0.1:8765`; nút gọi `POST /api/sync` (bắt buộc header
`X-Tool-Sync: 1` + Origin cục bộ), trang poll `GET /api/status` hiện
tiến độ/log, xong tự fetch `data.json` mới và giữ sản phẩm đang xem.
Giữ cửa sổ `chay-may-chu.bat` mở khi dùng; đóng là tắt máy chủ.
`chay-dong-bo.bat` và hẹn giờ 07:30 giữ nguyên. Zip chép đè không chứa
`data.json`/`data.js` nên dữ liệu đã quét giữ nguyên.

## Lịch tự đồng bộ 07:30 + 15:00 (31/12/2026 18:29)
Anh dặn lấy data 2 lần/ngày: 07:30 và 15:00. Bấm đúp
`cai-lich-dong-bo.bat` (gọi `cai-lich-dong-bo.ps1`, dùng
`schtasks /Create /XML` để bật `StartWhenAvailable`): tạo task
“Tool Tra Gop - Dong Bo 0730 1500” với 2 CalendarTrigger hằng ngày,
chạy `dong-bo-tu-dong.bat` (như `chay-dong-bo.bat` nhưng không `pause`,
ghi log nối vào `dong-bo.log`, trả mã lỗi của `sync.py`).
Máy tắt đúng giờ thì mở máy + đăng nhập Windows xong chạy bù ngay;
máy sleep thì WakeToRun đánh thức; MultipleInstances=IgnoreNew nên
không chạy chồng; lỗi thì RestartOnFailure 2 lần cách 15 phút;
ExecutionTimeLimit 6 giờ; chạy bằng tài khoản đang đăng nhập
(InteractiveToken, LeastPrivilege, không cần quyền admin).
File cài tự xóa task cũ “Dong bo gia tra gop” nếu có để tránh trùng.
Bỏ lịch: `xoa-lich-dong-bo.bat`. Đổi/di chuyển thư mục tool thì chạy
lại `cai-lich-dong-bo.bat` ở chỗ mới. Zip chép đè không chứa
`data.json`/`data.js` nên dữ liệu đã quét giữ nguyên.

## Gói đang chạy, không dùng lại gói cũ (31/12/2026 18:31)
Anh dặn lấy đúng gói đang chạy; qua ngày/tháng gói có thể bị off
1-2 mức trả trước/số tháng dù giá không đổi. Vì vậy bỏ cơ chế
dùng lại gói cũ theo chữ ký giá/chương trình: mỗi lần đồng bộ
07:30/15:00/bấm tay, `enrich_installment` xóa mọi
packages/partners/terms cũ dính trên sản phẩm rồi `fetch_packages`
tươi cho từng mẫu (biến thể cùng modelCode+giá+chương trình dùng
chung một lần lấy tươi). Web trả rỗng/lỗi thì sản phẩm trống gói
+ ghi `errors`, không đắp gói cũ. Cache lưới trong
`fetch_packages` chỉ trong cùng lần chạy, dùng sau khi gọi tươi
feature/prepaid/months, khóa gồm packageId feature + giá trả góp
+ tuple(% trả trước) + tuple(kỳ hạn) hiện tại. Zip chép đè không
chứa data.json/data.js, dữ liệu hiện tại giữ nguyên.

## Cập nhật 31/12/2026 18:33 — báo giá/hình ảnh, so sánh, thay đổi, GitHub
- `index.html`: thẻ báo giá (copy Zalo, xuất PNG canvas 1080x1350, copy hình, in), bảng so sánh top-3 đối tác cùng kỳ hạn/trả trước gần nhất, cảnh báo dữ liệu cũ theo mốc 07:30/15:00, tồn kho theo API (không bịa tồn theo shop), thẻ thay đổi từ `data.changes`, vừa xem/hay tra + giá/ghi chú shop (localStorage), đăng ký `sw.js` khi http(s).
- `sync.py`: `compute_changes()` so giá/gói (partner+months+downPercent+interest) với lần trước, ghi `data.changes` + `thay-doi-gan-nhat.md`; sau đồng bộ tự gọi `day-len-github.py --auto` nếu có `github-config.json`.
- `day-len-github.py/.bat`: clone/pull repo `lebangdinh/tinhtracham` vào `github-repo/`, copy whitelist file tool+data, commit/push; `--setup` bật autoPush. Cần anh tạo repo Public + cài Git + đăng nhập 1 lần; bật Pages main/root để có link nhân viên.
- `sw.js` + `manifest.webmanifest`: offline bản gần nhất trên GitHub Pages/localhost. Workflow GitHub chỉ kiểm tra file, không tự quét (IP nước ngoài bị chặn).

## Nén dữ liệu GitHub (31/12/2026 18:44, sửa lỗi 445 MB)
- `webdata.py`: `build_web_data()` tạo bản v2 rút gọn — products dạng
  mảng gọn, `pkgSets`/`promoSets`/`partners` dùng chung, bỏ trường
  thừa (installment.raw, packageName, companyId, brand/category...).
  `write_web_files()` ghi `data-web.json` + `data.js` (nhúng
  window.TOOL_DATA); `ensure_web_files()` tái dùng bản rút gọn nếu mới
  hơn data.json, chưa có thì nén từ data.json sẵn có (không quét lại).
- `sync.py:write_data()` ghi data.json đầy đủ (máy shop) + bản rút gọn.
- `index.html:expandData()` mở rộng v2 thành cấu trúc cũ, vẫn đọc bản
  đầy đủ cũ; dự phòng fetch data-web.json trước data.json. `sw.js`
  cache data.js/data-web.json (v2). `server.py` phục vụ data-web.json.
- `day-len-github.py`: nén trước khi đẩy, whitelist bỏ data.json thêm
  data-web.json/webdata.py, xóa data.json khỏi bản clone, ghi
  .gitignore, chặn file >95 MB; repo remote còn trống mà clone cũ có
  commit file lớn bị từ chối thì tải lại clone sạch (chỉ github-repo/);
  xóa clone cũ có xử lý file .git chỉ đọc trên Windows (WinError 5),
  không xóa được thì đổi tên github-repo-cu-<thời gian> rồi clone sạch.
> Cập nhật 31/12/2026 tối: sửa lỗi trang GitHub Pages kẹt "Đang tải dữ liệu…" (script dừng trước khi tải dữ liệu thật). Chép đè gói mới, chạy day-len-github.bat đẩy lại, mở trang bấm Ctrl+F5 một lần.

## Sửa lẫn số tiền gói giữa sản phẩm (31/12/2026 tối)
- `sync.py`: `CartSession` dùng deviceid riêng theo web+mã sản phẩm
  (ổn định theo máy) — trước đây 8 luồng quét dùng chung deviceid nên
  giỏ trả góp server-side lẫn nhau, gói máy 40,49tr dính sang máy
  8,19tr. Cache lưới `_GRID_CACHE` khóa gồm giá sản phẩm, thiếu giá
  thì không dùng cache. `_valid_package()` lọc gói không khớp giá
  (trả trước ≈ %×giá; tiền tháng ≈ vay×(1+lãi%/tháng×tháng)/tháng,
  làm tròn 500) trước `_apply_packages()`.
- `index.html`: `validPackage()` loại gói lẫn khi gộp biến thể, đối
  tác/kỳ hạn suy từ gói hợp lệ; `pkgCalc()` tính lại mọi số tiền hiển
  thị (gói đại diện, tất cả gói, so sánh, báo giá, xuất ảnh, in) từ
  giá hiện tại + điều khoản gói, nên dữ liệu cũ đúng ngay không cần
  quét lại và sửa giá/trả trước/kỳ hạn/phí đều cập nhật đồng bộ.
  So sánh dùng đúng số tiền trả trước đang nhập. `sw.js` cache v5.
- Zip chép đè không chứa data.json/data.js/data-web.json; chép đè
  vào D:\Tool Trả Góp, chạy day-len-github.bat, Ctrl+F5 trang Pages.

## Khuyến mại đại diện (31/12/2026 19:18)
- `index.html`: `promoRank()`/`rankedPromos()`/`topPromos()` xếp hạng
  khuyến mại theo giá trị tiền (đọc được `1,500,000đ`, `3,5 triệu`,
  `500k`, giảm/hoàn theo % ước theo giá máy chỉ để xếp hạng), trọng số
  giảm trực tiếp/hoàn tiền > phiếu mua hàng > thu cũ/mua kèm có điều
  kiện, giảm điểm dần cùng loại để đa dạng; số tiền ngưỡng "từ …"
  không tính là giá trị. Chi tiết hiện 3 ưu đãi nổi bật + `details`
  "Xem thêm … khuyến mại khác" (giữ trạng thái mở khi sửa giá);
  báo giá/in lấy top 3, hình xuất lấy top 2 mỗi ưu đãi một dòng, kèm
  "+… ưu đãi khác tại cửa hàng". Dữ liệu khuyến mại gốc giữ nguyên.
  `sw.js` cache v6. Zip chép đè không chứa dữ liệu, không quét lại.

## Báo giá đầy đủ khuyến mại + sửa text (31/12/2026 19:22)
- Anh gửi ảnh báo giá iPhone 18 Pro Max và dặn hiển thị đầy đủ khuyến
  mại trong ảnh để gửi khách, hoặc có tùy chọn sửa text/ảnh. Bản này
  làm cả hai: báo giá sao chép/in và hình ảnh xuất/sao chép hiện **toàn
  bộ khuyến mại** của sản phẩm (mục "Khuyến mại đầy đủ (N ưu đãi)", mỗi
  ưu đãi một dòng), không còn top 3/top 2 kèm "+… ưu đãi khác". Phần
  chi tiết sản phẩm giữ nguyên 3 ưu đãi nổi bật + "Xem thêm" cho gọn.
- Hình ảnh bỏ khổ cố định 1080x1350: đo từng dòng rồi chốt chiều cao
  theo nội dung (rộng vẫn 1080), thẻ trắng ôm sát, không trống thừa;
  ít khuyến mại ảnh thấp gọn, nhiều khuyến mại ảnh cao lên.
- Thêm nút **Sửa nội dung báo giá**: ô text tự do chứa đúng nội dung
  báo giá hiện tại; sửa xong sao chép Zalo, xuất/sao chép hình và in
  đều dùng bản đã sửa (hình vẽ lại từ text đã sửa). Bản sửa giữ nguyên
  khi đổi giá/trả trước/kỳ hạn/phí; bấm **Lấy lại nội dung tự động**
  để quay về bản gốc, chọn sản phẩm khác thì tự lấy bản tự động của
  sản phẩm mới. `sw.js` cache v7.

## Tải ảnh mỗi gói + sửa sđt + chèn ảnh sản phẩm (31/12/2026 19:25–19:28)
- Mỗi thẻ gói đối tác (FE Credit, Home Credit...) có nút **⬇️ Tải ảnh gói …** riêng: ảnh PNG gồm sản phẩm, giá, đúng đối tác/kỳ hạn/lãi/trả trước/tiền mỗi tháng của gói đó, **khuyến mại đầy đủ**, tên **Thế Giới Di Động Topzone**, địa chỉ **351 Nguyễn Hữu Thọ** và số điện thoại đang lưu. Thẻ gói, bảng so sánh, báo giá và ảnh dùng chung `partnerCalc()` nên số khớp nhau; lãi giữ đúng dạng 0,99% (`fmtInterest`), đối tác chưa có gói chi tiết cho kỳ hạn đang chọn thì ghi rõ "ước tính".
- **Sửa số điện thoại:** ô trong thẻ Báo giá, mặc định **0909936989**, sửa xong tự **lưu mặc định trên trình duyệt của người dùng** (`localStorage` khóa `tool_shop_phone`), lần sau mở tool tự dùng số đó; có nút về số mặc định. Áp dụng cho mọi mục gửi khách/tải về: ảnh mỗi gói, ảnh báo giá, sao chép báo giá, sao chép hình, in thẻ (kể cả bản báo giá đã sửa tay còn số cũ/thiếu số cũng bị ép số đang lưu). Mỗi trình duyệt/máy lưu riêng.
- **Chèn ảnh sản phẩm:** tùy chọn trong thẻ Báo giá, **mặc định không chèn** (không lưu trạng thái bật). Bật lên thì ảnh báo giá, sao chép hình, ảnh tải ở mỗi gói và xem trước/in thẻ có thêm ảnh sản phẩm. Ảnh chỉ lấy từ dữ liệu đã quét của topzone.vn/thegioididong.com/dienmayxanh.com và CDN ảnh của hệ thống đó: `sync.py:extract_image()` lấy trường ảnh API trả (avatar/image/thumbnail/images...), chặn miền ngoài và ảnh quà tặng/banner; `webdata.py` gộp trùng qua `imageSets` (vị trí 13, dữ liệu cũ chưa có ảnh vẫn đọc được). Thiếu ảnh/tải lỗi thì vẫn xuất ảnh bình thường kèm ghi chú. Cần đồng bộ 1 lần bằng bản mới để dữ liệu có ảnh sản phẩm. `sw.js` cache v9.

## Làm sạch HTML thô trong khuyến mại (31/12/2026 19:37)
- Anh gửi ảnh báo giá Home Credit Samsung Galaxy S26 Ultra 5G
  12GB/512GB: dòng "Phiếu mua hàng mua thẻ nhớ tại TGĐĐ/ĐMX trị giá
  50.000đ" lòi mã HTML thô `<A href="https://www.thegioididong.com/
  tin-tuc/..." target=_blank>(Xem chi tiết tại đây)</EM></A></FONT>`
  vì API trả khuyến mại kèm thẻ link và tool in nguyên văn.
- Làm sạch ở cả 3 lớp: `sync.py:extract_promos()`/`clean_promo_text()`
  khi quét, `webdata.py:clean_promos()` khi đóng gói bản web rút gọn,
  và `index.html:cleanPromoText()`/`cleanPromos()`/`cleanQuoteText()`
  khi hiển thị. Bỏ mọi thẻ HTML, link thô, URL trần, mảnh thuộc tính
  `href=`/`target=` sót lại; giải mã `&amp;` `&nbsp;` `&#...;` kể cả
  thẻ bị mã hóa `&lt;A ...&gt;`; chữ link chung chung "(Xem chi tiết
  tại đây)" bỏ luôn, chữ link có nghĩa (vd "mua iPad") giữ lại; dòng
  sau khi sạch mà rỗng/trùng thì bỏ và tiêu đề "Khuyến mại đầy đủ
  (N ưu đãi)" đếm lại cho khớp.
- Áp dụng mọi nơi: chi tiết sản phẩm (3 nổi bật + Xem thêm), xếp hạng
  khuyến mại, gộp biến thể, báo giá sao chép Zalo, xem trước/in thẻ,
  xuất hình, sao chép hình, ảnh tải ở mỗi gói, kể cả bản báo giá đã
  sửa tay còn sót HTML của dữ liệu cũ. **Dữ liệu đã quét sạch ngay khi
  hiển thị, không phải quét lại.** `sw.js` cache v10.

## Giao diện gọn, mục phụ ẩn mặc định (31/12/2026 19:40)
- Anh dặn: bỏ nút tải ảnh to tướng dưới mỗi gói, để nút tải nhỏ; ẩn
  khuyến mại, ẩn mẫu báo giá, ẩn danh sách mấy chục gói trả góp, bấm
  hiện thì hiện; vào trang thấy ngay mục cần.
- `index.html`: `.pkg-download` thu nhỏ (width auto, padding 7px 14px,
  chữ 14.5px, căn phải, nhãn "⬇️ Tải ảnh"). Thêm lớp `.fold`
  (details/summary) gấp mặc định: `#promoFold` khuyến mại (3 nổi bật +
  xem thêm ở trong), `#packagesFold` gói đại diện + `#allPackages` tất
  cả gói, `#quoteFold` mẫu báo giá + sửa nội dung/số điện thoại/chèn
  ảnh sản phẩm (nút sao chép/xuất/in vẫn hiện ngay ngoài fold),
  `#storeFold` giá/ghi chú shop, thẻ thay đổi đồng bộ gấp với tóm tắt
  ở summary. `detail(resetFolds)`: sửa giá giữ trạng thái mở, `pick()`
  gọi `detail(true)` gấp lại khi chọn sản phẩm khác. In thẻ:
  beforeprint tự mở `#quoteFold`, afterprint gấp lại như cũ; CSS print
  ẩn summary của fold. Báo giá/ảnh vẫn đầy đủ khuyến mại.
- `sw.js` cache v11. Zip chép đè không chứa dữ liệu, không quét lại.

## Thu nhỏ lịch sử vừa xem / hay tra cứu (31/12/2026 20:11)
- Anh gửi ảnh điện thoại: Vừa xem + Hay tra cứu chiếm nhiều chỗ, chip to
  2 dòng và 2 mục trùng sản phẩm; dặn thu nhỏ lịch sử lại.
- `index.html:renderQuick()` nay render 1 `<details class="history-fold">`
  gấp mặc định, summary 1 dòng "🕘 Lịch sử (vừa xem N • hay tra cứu M)
  — bấm để hiện"; trong fold mỗi nhóm 1 hàng chip nhỏ
  (`.history-chip` 13,5px, nowrap + ellipsis, `.history-chips` vuốt
  ngang), bỏ tiền tố "Điện thoại" khi hiển thị, tên đầy đủ ở `title`.
  Hay tra cứu lọc bỏ key đã có trong Vừa xem rồi mới lấy top 5 theo số
  lần tra. Rỗng cả hai thì `quickBox` trống. `pick()` gọi lại
  `renderQuick()` nên chọn xong lịch sử tự gấp gọn.
- `sw.js` cache v12. Zip chép đè không chứa dữ liệu, không quét lại.

## Thu gọn thẻ chi tiết + đưa xuống dưới tùy chọn (31/12/2026 20:30)
- Anh gửi ảnh thẻ Apple Watch SE 3 GPS + Cellular 40mm 8.190.000đ:
  "Anh thấy vẫn có mẫu nè", làm rõ: vừa mở trang đã thấy data mẫu
  này, trong khi phần tùy chọn trả góp ở dưới lại không được đưa lên.
- Bố cục mới trong `index.html`: tìm sản phẩm → **tùy chọn trả góp**
  (`#optionsCard`: trả trước, giá sửa được, phí thu hộ, kỳ hạn, thẻ
  gói đối tác, so sánh) → thẻ thay đổi đồng bộ + thẻ chi tiết sản
  phẩm → báo giá. Mở trang thấy ngay mục cần dùng; chọn sản phẩm
  xong `pick()` cuộn mượt tới `#optionsCard`.
- Thẻ chi tiết thu gọn: chỉ hiện **tên + giá** và 1 dòng
  **ℹ️ Thông tin thêm (🎁 N ưu đãi) — bấm để hiện** (`#infoFold`, gấp
  mặc định). Mọi dòng phụ gói vào trong: nguồn, đã gộp màu/biến thể
  + mã, giá màu khác, khuyến mại (3 nổi bật + xem thêm), web ghi trả
  chậm 0%, đối tác, gói đại diện + tất cả gói, trả trước tối thiểu,
  tồn kho, giá/ghi chú shop, xem nguồn trên web. Summary báo số ưu
  đãi và giá shop đã lưu (nếu có) để khỏi phải mở. Sửa giá giữ trạng
  thái mở của các fold (mục con đang mở thì `#infoFold` mở theo),
  chọn sản phẩm khác gấp lại như ban đầu.
- Đầu thẻ tùy chọn thêm 1 dòng nhỏ `#curLine` "📌 tên máy — giá"
  (cắt gọn 1 dòng, tên đầy đủ ở `title`, cập nhật trong `detail()`)
  để nhân viên không nhầm máy khi chỉnh trả trước/kỳ hạn, vì thẻ
  chi tiết đã xuống dưới.
- `sw.js` cache v13. Zip chép đè không chứa dữ liệu, không quét lại.

## Đủ bản bộ nhớ + đầy đủ chi tiết mỗi ngày (31/12/2026 20:37–20:39)
- Anh gửi ảnh Samsung Galaxy A57: web có 8GB/128GB, 8GB/256GB,
  12GB/256GB nhưng tool chỉ thấy 12GB/256GB Tím; nhấn mạnh hàng ngày
  lấy data phải đầy đủ chi tiết. Kiểm tra dữ liệu live
  `data-web.json`: đúng 1 dòng A57 (cả màu khác cũng thiếu) trong khi
  A56/S26 Ultra đủ mọi bản -> khâu mở rộng biến thể của mẫu này rỗng
  và giữ bản đại diện danh mục. Nguyên nhân trong code cũ:
  `fetch_popup()` dừng ngay khi lượt gọi đầu trả filter/lstFilter dù
  boxBuys rỗng, không thử cách gọi sellerId=0; `expand_variants()`
  bỏ mọi dòng danh mục không phải đại diện modelCode; quét danh mục
  dừng sớm sau 2 trang không có hàng mua được; gói lỗi/rỗng không
  thử lại; bản quét hụt vẫn ghi đè dữ liệu tốt.
- `sync.py`: `fetch_popup(site, model, code)` thử đủ cách gọi
  (thường, sellerId=0, kèm productCode), giữ bản nhiều boxBuys nhất,
  chỉ dừng sớm khi đủ mã biến thể filter liệt kê.
  `expand_variants()` thử lại tối đa 3 lượt khi rỗng/thiếu mã, lần
  theo modelCode bản bộ nhớ khác trong lstUrlMapProductCode/boxBuys,
  giữ thêm dòng danh mục GetPopup không trả, ghi lỗi
  `variant-missing`/`variant-popup-empty` kèm tên/mã thiếu.
  `scan_site()` quét tới hết trang thật (trần 100 trang/danh mục,
  chạm trần ghi lỗi), trang lỗi thử lại rồi bỏ trang đó quét tiếp,
  không dừng sớm vì trang không canBuy. `enrich_installment()` thử
  lại nhóm gói lỗi/rỗng bằng biến thể đại diện khác, vẫn chỉ gói tươi.
- Kiểm tra đầy đủ sau mỗi lần đồng bộ: `completeness_stats()` đếm
  tổng biến thể + có giá/khuyến mại/gói tươi/ảnh theo từng web, lỗi
  theo khâu, ví dụ còn thiếu; in ra log, ghi `kiem-tra-du-lieu.md`,
  lưu vào `data.json`/`data-web.json` mục `completeness`. Chốt chặn
  `partial_scan_reason()`: bản quét full hụt >15% tổng hoặc 1 web
  hụt >40% so với bản đang dùng thì KHÔNG ghi đè, giữ bản cũ, trả
  mã lỗi để lịch 07:30/15:00 tự thử lại sau 15 phút (tối đa 2 lần);
  muốn ghi đè bất chấp: `python sync.py --force`.
- `index.html`: hàng **Phiên bản bộ nhớ (N bản)** ngay trong tùy
  chọn trả góp (`#versionBox`, `siblingVersions()`/`renderVersions()`):
  mỗi bản bộ nhớ 1 nút kèm giá, bấm chuyển bản; tìm kiếm vẫn mỗi bản
  1 dòng đại diện (gộp màu cùng giá). Thêm màu "xanh dương nhạt" vào
  nhận diện cấu hình. `sw.js` cache v14.
- Kiểm tra: mô phỏng Python 7 ca (popup filter-only rồi đủ boxBuys,
  giữ dòng danh mục thiếu, popup rỗng ghi lỗi, lần model bộ nhớ khác,
  completeness + chốt chặn, phân trang không dừng sớm/trang lỗi bỏ
  qua, gói thử lại) đều đạt; JS mô phỏng A57 3 bản x màu: gộp đúng
  3 dòng, hàng phiên bản đủ 8GB/128GB + 8GB/256GB + 12GB/256GB kèm
  giá, tìm "samsung a57" ra 3 dòng, mẫu 1 bản ẩn hàng phiên bản.
  Chưa kiểm chứng live bản mới.
- **Cần đồng bộ lại 1 lần** (bấm đúp `chay-dong-bo.bat` hoặc chờ lịch
  07:30/15:00) để dữ liệu có đủ bản bộ nhớ còn thiếu; chép đè zip
  giữ nguyên dữ liệu cũ, không tự thêm bản thiếu nếu chưa quét lại.

## Ẩn nút đồng bộ trên web (01/01/2027 00:30)
- Anh gửi ảnh nút Đồng bộ dữ liệu + dòng giải thích dài trên GitHub
  Pages: "Nếu không đồng bộ được thì ẩn hoặc bỏ đi cho đỡ tốn không
  gian hiển thị".
- `index.html`: `.sync-box` (`#syncBox`) có `hidden` ngay trong HTML
  (không nháy hiện rồi ẩn) + CSS `.sync-box[hidden]{display:none}`
  vì `display:flex` ghi đè thuộc tính `hidden`. Chỉ khi
  `IS_LOCAL_SERVER` (127.0.0.1/localhost qua `chay-may-chu.bat`) mới
  bỏ `hidden` và `pollSync()`; web/GitHub Pages/file:// ẩn hẳn nút,
  dòng trạng thái và log. Bỏ `syncGuideHtml()` (văn bản hướng dẫn dài
  trên web) và nhánh hiện nó ở `startSync()`/khởi tạo. Dòng giờ cập
  nhật (`#dataInfo`) và cảnh báo dữ liệu cũ (`#staleBox`) giữ nguyên.
- `sw.js` cache v15. Zip chép đè không chứa dữ liệu; riêng thay đổi
  này không phải quét lại (bước đồng bộ lại 1 lần của bản 20:37 cho
  đủ bản bộ nhớ vẫn giữ nguyên nếu chưa làm).

## Trải nghiệm điện thoại cho nhân viên (01/01/2027 00:31)
- Anh chốt: nhân viên dùng điện thoại là chủ yếu. Rà soát + cải thiện:
  đầu trang gọn lại trên điện thoại (tiêu đề/shop/dòng cập nhật nhỏ
  hơn, không chiếm màn hình đầu), thẻ/nút/chữ cân lại, vùng chạm tối
  thiểu khoảng 42–54px, `touch-action:manipulation` chống chạm đúp
  phóng to, safe-area cho máy tai thỏ.
- Tìm kiếm: `type=search` + `enterkeyhint`, tắt tự sửa/tự viết hoa,
  nút ✕ xóa chữ tìm, điện thoại hiện tối đa 40 gợi ý (máy tính 100),
  chọn sản phẩm xong tự ẩn bàn phím rồi cuộn tới tùy chọn trả góp.
- Tùy chọn: nút trả trước nhanh 0/10/20/30/50% cạnh thanh trượt;
  hàng phiên bản bộ nhớ + kỳ hạn vuốt ngang 1 hàng trên điện thoại.
- Thẻ gói gọn hơn (số tiền tháng vẫn nổi), nút tải ảnh mỗi gói giữ
  nhỏ nhưng đủ cao để chạm; bảng so sánh vuốt ngang khi hẹp.
- Gửi khách: thanh cố định dưới màn hình điện thoại (Sao chép báo
  giá / Xuất hình ảnh / Chia sẻ ảnh) luôn trong tầm ngón tay cái;
  nút **Chia sẻ ảnh (Zalo…)** dùng bảng chia sẻ của máy để gửi thẳng
  Zalo/room, máy không hỗ trợ thì tự tải ảnh về. Thông báo kết quả
  hiện dạng toast nổi, không phải cuộn xuống tìm dòng trạng thái.
  Nút báo giá xếp lưới 2 cột trên điện thoại.
- Thêm vào màn hình chính: `icon-192.png`/`icon-512.png` + manifest
  đủ icon/maskable, theme-color, apple-touch-icon; `day-len-github.py`
  và `server.py` đã thêm 2 file icon vào danh sách đẩy/phục vụ.
  `sw.js` cache v16.
- Kiểm tra: `node --check` index/sw, Python biên dịch, mô phỏng DOM
  điện thoại (tìm + xóa tìm, nút % nhanh, sao chép + toast, chia sẻ
  file ảnh, bảng so sánh vuốt ngang) đều đạt. Chưa kiểm chứng live.
- Zip chép đè không chứa dữ liệu, không phải quét lại.


## Học ý tưởng trình bày, tự thiết kế lại (01/01/2027 08:03)
- Anh gửi 3 ảnh tham khảo từ web bạn anh (bảng trả góp nhiều iPhone,
  ảnh báo giá 1 sản phẩm, poster khai xuân) và chốt: "Học tập tham
  khảo thôi, em thấy cái nào ok thì lấy chứ đừng bê nguyên sang tool
  của mình nhé". Chỉ lấy ý phân cấp thị giác, không sao chép bố cục,
  màu sắc hay chữ của ảnh mẫu; không thêm dữ liệu/chương trình nào
  từ ảnh mẫu vào tool.
- `index.html` phần gói: thêm dải **⭐ Dễ chốt nhất** ngay trên lưới
  thẻ (tiền mỗi tháng thấp nhất + đối tác + trả trước chính xác/% +
  kỳ hạn + lãi, ghi rõ nếu ước tính). Thẻ gói tự sắp xếp tiền mỗi
  tháng thấp lên trước, thẻ thấp nhất viền xanh + nhãn "Tiền mỗi
  tháng thấp nhất"; tiền mỗi tháng nằm trong khung riêng nổi nhất,
  chip gọn gồm trả trước rút gọn/kỳ hạn/lãi, bảng chi tiết giữ trả
  trước chính xác, tổng trả chậm, tổng tiền, phí thu hộ, chênh lệch.
  Bảng so sánh thêm cột **Chênh lệch**, tiền mỗi tháng dạng viên
  (pill) nổi bật, vẫn vuốt ngang trên điện thoại.
- Ảnh xuất/báo giá/ảnh mỗi gói tự thiết kế lại theo màu tool mình:
  tiêu đề có vạch nhấn vàng, giá trong khung vàng nhạt, đối tác/trả
  trước khung xanh nhạt, tiền mỗi tháng là dải xanh lá–teal chữ
  trắng lớn, khuyến mại có thanh tiêu đề và từng ưu đãi dấu ✓ trên
  nền nhạt, chân ảnh là thẻ liên hệ xanh đậm gồm cửa hàng/địa chỉ/
  số điện thoại vàng lớn. Vẫn vẽ từ đúng text hiện tại: khuyến mại
  đầy đủ, bản sửa tay, số điện thoại lưu trên trình duyệt, chèn ảnh
  sản phẩm tùy chọn (mặc định tắt) và chiều cao tự giãn giữ nguyên.
- `sw.js` cache v17. Kiểm tra: `node --check` đạt; mô phỏng DOM/
  canvas điện thoại: dải tóm tắt, gói 0% lên trước gói có lãi, nhãn
  thấp nhất, cột chênh lệch/viên tiền tháng, đủ loại khối ảnh
  (tiêu đề/sản phẩm/giá/đối tác/trả trước/mỗi tháng/khuyến mại/chân
  liên hệ/ghi chú), canvas vẽ 18 khung và đủ số điện thoại. Chưa
  kiểm chứng live/hình thật trên điện thoại.
- Zip chép đè không chứa dữ liệu, **không phải quét lại**; chỉ cần
  chép đè + đẩy GitHub như các bản giao diện trước.


## Đồng bộ 1 lần/ngày lúc 07:30 (01/01/2027 08:41)
Anh chốt giảm lịch từ 07:30 + 15:00 xuống **1 lần/ngày lúc 07:30**
vì mỗi lần quét đầy đủ + lấy gói tươi toàn bộ sản phẩm khá lâu.
`cai-lich-dong-bo.ps1` nay tạo task “Tool Tra Gop - Dong Bo 0730”
với đúng 1 CalendarTrigger 07:30 hằng ngày, tự xóa task cũ
“Tool Tra Gop - Dong Bo 0730 1500” và “Dong bo gia tra gop” nếu có
(tạm hạ ErrorActionPreference khi hỏi/xóa lịch cũ để lịch cũ không
tồn tại không còn in lỗi đỏ/dừng script như ảnh anh gửi; xóa không
được thì báo lỗi rõ thay vì báo thành công). Giữ nguyên StartWhenAvailable
(chạy bù sau khi mở máy + đăng nhập), WakeToRun, IgnoreNew,
RestartOnFailure 2 lần cách 15 phút, log `dong-bo.log` và tự đẩy
GitHub sau khi quét. Cài sau 07:30 thì lần chạy đầu là 07:30 hôm sau.
`xoa-lich-dong-bo.bat` xóa cả tên lịch mới lẫn cũ. Cảnh báo dữ liệu
cũ trong `index.html` chỉ còn mốc 07:30; `sw.js` cache v18. Các mục
phía trên ghi 07:30/15:00 là lịch sử trước thay đổi này. Zip chép đè
không chứa dữ liệu; anh chép đè rồi bấm đúp `cai-lich-dong-bo.bat`
một lần để lịch trên máy shop đổi thật, không phải quét lại chỉ vì
thay đổi lịch.


## Biến thể cùng họ dùng chung chương trình gói (01/01/2027)
Anh hỏi biến thể có cùng gói, chỉ khác giá không. Kết luận kiểm tra:
không bảo đảm giống hệt mọi trường hợp — `saleProgramId` có thể khác
theo biến thể và kỳ hạn/% trả trước có thể đổi theo mức giá
(`list-month-by-price`). `sync.py` nay gom theo `familyCode` (mẫu gốc
của mọi bản bộ nhớ/màu, kể cả model bộ nhớ khác GetPopup nhắc tới) +
`saleProgramId`; mỗi mức giá probe tươi feature/prepaid/months, chữ ký
chương trình (`_program_signature`: gói nổi bật + % + kỳ hạn) giống hệt
đại diện thì `_recalc_packages` tính lại tiền theo giá và bỏ qua lưới
kỳ hạn x %, khác chữ ký thì `fetch_packages` lấy riêng. Gói tươi mỗi
ngày giữ nguyên, không dùng gói cũ. Log cuối in số lần lấy lưới đầy
đủ/dùng chung/lấy riêng. Đã test mô phỏng: cùng giá dùng chung, khác
giá cùng chữ ký tính lại đúng tiền, khác chữ ký và khác
`saleProgramId` đều lấy riêng.


## Tạm bỏ Điện Máy Xanh (01/01/2027 10:48)
Anh chốt: "Tạm bỏ mảng điện máy xanh luôn giúp anh" để đồng bộ nhanh
hơn, vì kiểm tra gói trả góp chi tiết cho từng mẫu/mức giá là phần
chậm nhất. Phạm vi hiện tại chỉ còn **TopZone + Thế Giới Di Động**:

- `sync.py`: `ENABLED_SITES = ("tz", "tgdd")`, `DISABLED_SITES =
  ("dmx",)`. Cấu hình API/danh mục DMX vẫn giữ nguyên trong `SITES`
  để sau bật lại được; `--only` chỉ còn `tz|tgdd`, test/probe gói cũng
  chỉ chạy 2 web đang bật. Dữ liệu mới ghi `sources` là
  topzone.vn/thegioididong.com và `disabledSources:
  ["dienmayxanh.com"]`.
- Chốt chặn dữ liệu hụt và báo cáo thay đổi chỉ so các nguồn đang
  bật, nên dữ liệu cũ còn DMX không làm lần quét đầu tiên theo phạm
  vi mới bị chặn nhầm, cũng không báo hàng loạt sản phẩm DMX là
  "ngừng/hết".
- `index.html` lọc `dienmayxanh.com` ngay khi nạp dữ liệu và lịch sử
  trình duyệt chỉ hiện sản phẩm còn trong dữ liệu đang hiển thị, nên
  dữ liệu cũ còn DMX cũng không hiện/tìm thấy. Đầu trang ghi rõ Điện
  Máy Xanh đang tạm bỏ. `webdata.py` lọc DMX khi đóng gói bản web;
  bản rút gọn cũ còn DMX sẽ được đóng gói lại từ `data.json` khi đẩy
  GitHub, không phải quét lại. `sw.js` cache v19.
- Muốn bật lại sau này: thêm `"dmx"` vào `ENABLED_SITES`, bỏ khỏi
  `DISABLED_SITES`, đồng thời gỡ bộ lọc `dienmayxanh.com` trong
  `index.html`/`webdata.py`, rồi đồng bộ lại.
- Zip chép đè không chứa dữ liệu. Anh chép đè + bấm
  `day-len-github.bat` là web ẩn DMX ngay cả trước lần quét mới;
  lần đồng bộ 07:30 tiếp theo chỉ quét TopZone + TGDD. Không cần cài
  lại lịch 07:30 chỉ vì thay đổi này.


## Đổi tên hiển thị + dòng nguồn (01/01/2027 11:06)
Anh dặn bỏ `dienmayxanh.com` khỏi dòng nguồn ở đầu trang và sửa tên
hiển thị "Tool tính trả góp" thành **Tính Trả Chậm ICT**:

- `index.html`: tiêu đề tab, tên khi thêm vào màn hình chính
  (apple-mobile-web-app-title) và dòng chữ lớn đầu trang đều là
  **Tính Trả Chậm ICT**; dòng Nguồn chỉ hiện đúng
  `topzone.vn • thegioididong.com` theo danh sách trắng
  `DISPLAY_SOURCES`, kể cả khi dữ liệu cũ còn ghi
  `dienmayxanh.com`, và bỏ dòng ghi chú Điện Máy Xanh trong khung
  thông tin đầu trang. Bộ lọc sản phẩm Điện Máy Xanh giữ nguyên.
- `manifest.webmanifest`: `name` là "Tính Trả Chậm ICT — 351 Nguyễn
  Hữu Thọ", `short_name` là "Trả Chậm ICT" (nhân viên đã thêm icon
  vào màn hình chính có thể cần xóa icon cũ, thêm lại để thấy tên
  mới). `server.py` in tên mới khi chạy máy chủ cục bộ. `sw.js`
  cache v20 để trình duyệt bỏ bản trang cũ.
- Chỉ đổi tên hiển thị: thư mục `D:\Tool Trả Góp`, tên lịch Windows,
  repo `tinhtracham` và địa chỉ web giữ nguyên, không phải cài lại
  lịch hay đồng bộ lại chỉ vì thay đổi này.
- Zip chép đè không chứa dữ liệu. Anh chép đè + bấm
  `day-len-github.bat`, chờ khoảng 1 phút, tải lại trang là thấy tên
  mới và dòng nguồn 2 web.


## Chỉ giữ sản phẩm có gói trả góp (01/01/2027 11:09)
Anh hỏi có cách nào cho tool chỉ lấy data những sản phẩm CÓ GÓI
TRẢ GÓP không:

- Cách an toàn đã triển khai: đồng bộ vẫn kiểm tra tươi gói cho
  toàn bộ sản phẩm chính TopZone + Thế Giới Di Động như cũ (kể cả
  thử lại nhóm lỗi/rỗng), kiểm tra xong mới bỏ sản phẩm không có
  gói khỏi `data.json` ghi ra (`ONLY_WITH_PACKAGES` trong
  `sync.py`). Lọc trước theo nhãn/trường trả chậm 0% ở danh mục
  KHÔNG an toàn: tín hiệu đó chỉ nói chương trình 0%, sản phẩm
  không có nhãn vẫn có thể có gói lãi thường, lọc trước sẽ sót
  gói. Báo cáo `kiem-tra-du-lieu.md` ghi đối chiếu tín hiệu 0% với
  gói thật (đặc biệt số "không tín hiệu nhưng có gói") để sau này
  có số liệu thật mới xét lọc trước.
- Tốc độ: bước lọc không làm giảm thời gian kiểm tra gói (vẫn
  phải kiểm tra từng mẫu/mức giá mới biết có gói hay không); lợi
  ích là dữ liệu nhẹ hơn, tải/tìm kiếm nhanh hơn và nhân viên chỉ
  thấy sản phẩm bán trả góp được. Riêng trường hợp web xác nhận
  không có chương trình (feature + prepaid + months đều trả 200
  và đều rỗng) thì `fetch_packages()` bỏ qua lưới kỳ hạn x %
  (`skip-no-program`); chỉ cần 1 lượt lỗi hoặc còn %/kỳ hạn là
  vẫn gọi lưới như cũ.
- `webdata.py` và `index.html` lọc sản phẩm không gói ngay khi
  đóng gói/nạp dữ liệu, nên dữ liệu cũ còn sản phẩm không gói cũng
  ẩn ngay khi đẩy bản mới, không phải quét lại. Bản web rút gọn
  cũ chưa có dấu `onlyWithPackages` sẽ được đóng gói lại từ
  `data.json` khi đẩy GitHub.
- Chốt chặn hụt dữ liệu và báo cáo thay đổi chỉ đếm/so biến thể
  có gói, nên lần đồng bộ đầu tiên theo phạm vi mới không bị chặn
  nhầm hay báo hàng loạt sản phẩm không gói là "ngừng/hết"; nếu
  web lỗi làm số sản phẩm có gói hụt >15% tổng hoặc >40% một web
  thì vẫn giữ dữ liệu cũ, lịch tự thử lại.
- Sản phẩm lỗi API sau thử lại bị bỏ trong lần dữ liệu đó (không
  đắp gói cũ). Muốn hiện lại sản phẩm không gói: gỡ
  `ONLY_WITH_PACKAGES` trong `sync.py`/`webdata.py`/`index.html`
  rồi đồng bộ lại. `sw.js` cache v21.
- Zip chép đè không chứa dữ liệu. Anh chép đè + bấm
  `day-len-github.bat` là web chỉ còn sản phẩm có gói ngay cả
  trước lần quét mới; không cần cài lại lịch 07:30.


## Chỉ giữ gói 0% lãi suất (01/01/2027 11:13)
Anh chốt bỏ các sản phẩm có lãi, chỉ lấy sản phẩm có gói 0% lãi
suất (thay phạm vi 11:09 chỉ giữ sản phẩm có gói):

- `sync.py` vẫn kiểm tra tươi gói cho toàn bộ sản phẩm chính
  TopZone + Thế Giới Di Động, kiểm tra xong mới bỏ mọi gói lãi
  >0 và sản phẩm không còn gói 0% khỏi `data.json`
  (`ONLY_ZERO_INTEREST_PACKAGES`). Gói thiếu lãi suất không được
  coi là 0% (không suy đoán). Đối tác/kỳ hạn/trả trước tối thiểu
  tính lại chỉ từ gói 0% còn lại. Báo cáo `kiem-tra-du-lieu.md`
  ghi số sản phẩm có gói, có gói 0%, số bị bỏ và đối chiếu tín
  hiệu trả chậm 0% ở danh mục với gói 0% thật; không lọc trước
  theo nhãn ở danh mục. Thời gian kiểm tra gói không giảm nhờ
  bước lọc; dữ liệu nhẹ hơn và nhân viên chỉ thấy gói 0%.
- `webdata.py` lọc gói có lãi/sản phẩm không còn gói 0% ngay khi
  đóng gói bản web và ghi `onlyZeroInterestPackages: true`; bản
  web cũ chưa có dấu này sẽ được đóng gói lại từ `data.json` khi
  đẩy GitHub, không phải quét lại. Không lưu extras
  partners/terms cũ có thể còn đối tác/kỳ hạn chỉ có gói có lãi.
- `index.html` lọc gói có lãi ngay khi nạp dữ liệu cũ, chỉ hiện
  sản phẩm có ít nhất 1 gói 0%; kỳ hạn, đối tác, thẻ gói, bảng so
  sánh, báo giá sao chép/in, ảnh xuất/chia sẻ và ảnh tải ở mỗi
  gói chỉ dùng gói 0% thật của đúng đối tác/kỳ hạn đang chọn,
  không còn gói ước tính 0% cho đối tác/kỳ hạn web chưa trả gói.
  Kỳ hạn chưa có gói 0% thì báo rõ chưa có gói 0%.
- Chốt chặn hụt dữ liệu và báo cáo thay đổi chỉ đếm/so biến thể
  có gói 0%, nên lần đồng bộ đầu tiên theo phạm vi mới không bị
  chặn nhầm hay báo hàng loạt sản phẩm chỉ có gói lãi là
  "ngừng/hết"; web lỗi làm số sản phẩm có gói 0% hụt >15% tổng
  hoặc >40% một web thì vẫn giữ dữ liệu cũ, lịch tự thử lại.
  `sw.js` cache v22.
- Zip chép đè không chứa dữ liệu. Anh chép đè + bấm
  `day-len-github.bat` là web chỉ còn sản phẩm/gói 0% ngay cả
  trước lần quét mới; không cần cài lại lịch 07:30. Muốn hiện lại
  gói có lãi: gỡ `ONLY_ZERO_INTEREST_PACKAGES` trong
  `sync.py`/`webdata.py`/`index.html` rồi đồng bộ lại.


## Thông tin thêm hiện tất cả (01/01/2027 11:29)
Anh chốt: bấm "Thông tin thêm" thì hiện tất cả trong mục đó ra.
`index.html`: mở `infoFold` là tự mở luôn mọi mục con bên trong
(khuyến mại đầy đủ gồm phần "xem thêm", gói 0% đại diện + tất cả
gói 0%, giá/ghi chú tại cửa hàng), không phải bấm thêm từng mục.
Đóng rồi mở lại "Thông tin thêm" cũng hiện tất cả như vậy; nhân
viên vẫn tự gấp từng mục con được nếu muốn. `sw.js` cache v23.
Zip chép đè không chứa dữ liệu; chép đè + `day-len-github.bat`,
không cần đồng bộ lại hay cài lại lịch 07:30.

## Chạy song song kiểm tra gói (01/01/2027 11:53)
Anh hỏi có cho nhiều agent cùng chạy chia việc cho nhanh không,
ví dụ 10 agent. Thực tế bản trước đã chạy 8 họ sản phẩm song song,
nhưng báo tiến độ theo thứ tự danh sách (`ex.map`) nên màn hình
trông như đứng im, và lưới kỳ hạn x % của từng sản phẩm còn gọi
tuần tự. Bản này: 10 họ sản phẩm kiểm tra gói cùng lúc
(`SYNC_PACKAGE_WORKERS`, mặc định 10, kẹp 1-16), lưới của mỗi sản
phẩm tối đa 3 luồng con (`SYNC_GRID_WORKERS`, kẹp 1-4) với phiên
clone riêng của cùng sản phẩm/cùng deviceId, tổng lượt gọi giỏ
đang bay tối đa 16 (`SYNC_MAX_CART_REQUESTS`, kẹp 4-24), giãn nhịp
bắt đầu lượt gọi tối thiểu 40 ms, gặp HTTP 429/503 thì nghỉ chung
theo Retry-After/backoff rồi thử lại. Tiến độ biến thể/gói dùng
`as_completed` (xong trước báo trước, mỗi 250 sản phẩm). Đây là
luồng trong cùng tiến trình trên máy shop, không phải agent/máy
ngoài và không lách chặn của web; vẫn kiểm tra tươi từng mức giá,
chỉ giữ gói 0%, không dùng lại gói cũ. Zip chép đè không chứa dữ
liệu; chép đè xong lần đồng bộ đang chạy dở vẫn là bản cũ, bản
song song áp dụng từ lần đồng bộ sau, không cần cài lại lịch 07:30.

## Chống đồng bộ đứng lâu + checkpoint (01/01/2027 16:30)
Anh báo lần chạy từ 11:45 đến 16:28 mới 254/5.835 sản phẩm
(3.167 mẫu, 3.774 mức giá) và bảo sửa. Nguyên nhân: mỗi mức giá
phải gọi init+feature+prepaid+months rồi lưới kỳ hạn x % trả trước
(hơn trăm nghìn lượt gọi giỏ), bản 11:53 chạy 10 họ x lưới 3 luồng
con/tổng 16 lượt cùng lúc, timeout 20s x 3 lần thử/lượt, web báo
429/503 là nghỉ chung tăng dần 5-60s (Retry-After tới 120s) mà
luồng đang nghỉ vẫn giữ chỗ, mỗi lượt 429 lại cộng dồn thời gian
nghỉ -> web chỉ cần chậm/quá tải là tốc độ sụp; màn hình chỉ báo
mỗi 250 sản phẩm nên trông như đứng im, tắt là mất phần đã chạy.
Bản này (`sync.py`):
- Bộ giới hạn thích ứng AIMD cho lượt gọi giỏ: bắt đầu 6 cùng lúc
  (`SYNC_CART_START`), web khỏe tăng dần tới 12
  (`SYNC_MAX_CART_REQUESTS`, kẹp 4-16), gặp 429/503 giảm một nửa
  mức song song + nghỉ chung có trần (Retry-After của web tôn
  trọng, trần 120s; backoff tự đặt trần 30s), các lượt 429 trong
  cùng đợt nghỉ không cộng dồn thêm; luồng chờ nghỉ không giữ chỗ
  gọi; chờ quá 180s thì họ đó vào danh sách thử lại cuối lần.
- 8 họ sản phẩm cùng lúc (`SYNC_PACKAGE_WORKERS`), lưới mỗi sản
  phẩm tối đa 2 luồng con (`SYNC_GRID_WORKERS`), timeout giỏ 12s
  (`SYNC_CART_TIMEOUT`), tối đa 2 lần thử/lượt
  (`SYNC_CART_ATTEMPTS`) — nhóm lỗi/rỗng vẫn thử lại cuối lần bằng
  biến thể đại diện khác như cũ.
- Nhớ cách gọi `getlistcompanyresult` đã thành công theo từng web
  trong cùng lần đồng bộ, khỏi dò "-1/tất cả ID/từng đối tác" cho
  từng sản phẩm; cách đã nhớ trả rỗng thì vẫn dò lại đầy đủ, và tổ
  hợp kỳ hạn/% đầu rỗng thì thử thêm 1 tổ hợp nữa trước khi kết
  luận lưới rỗng. Danh sách đối tác chỉ 1 luồng lấy/web, kết quả
  rỗng do lỗi chỉ nhớ 60s.
- Báo tiến độ mỗi 30 giây (`SYNC_HEARTBEAT_SECONDS`): mức giá/sản
  phẩm đã xong, %, tốc độ mức giá/phút, thời gian dự kiến còn lại,
  số lượt gọi giỏ ok/quá tải/timeout/lỗi, thời gian trung bình/
  lượt, mức song song hiện tại, đang nghỉ quá tải hay không và họ
  sản phẩm chạy lâu nhất — nhìn là biết đang chạy, chậm do web hay
  do quá tải, không còn trông như đứng im.
- Checkpoint `dong-bo-checkpoint.jsonl` cạnh `sync.py`: họ/mức giá
  nào lấy gói xong ghi ngay; tắt giữa chừng rồi chạy lại trong
  cùng ngày thì tiếp tục phần còn lại (chỉ dùng lại khi mã + giá +
  chương trình bán khớp bản quét mới, giá đổi là lấy lại). Sang
  ngày mới tự bỏ checkpoint, lấy gói tươi từ đầu; ghi dữ liệu mới
  thành công thì checkpoint tự xóa. Muốn kiểm tra lại toàn bộ
  trong ngày: `python sync.py --no-resume`. Không xóa
  `data.json`/`data.js`/`data-web.json`/`device-id.txt` như cũ.
Vẫn kiểm tra tươi từng mức giá, chỉ giữ sản phẩm/gói 0% lãi suất,
không dùng lại gói cũ của ngày trước, không lách chặn của web.
Zip chép đè không chứa dữ liệu/checkpoint; chép đè vào
`D:\Tool Trả Góp`, chọn Replace, rồi bấm đúp `chay-dong-bo.bat`
chạy lại và xem các dòng tiến độ 30 giây/lần; không cần cài lại
lịch 07:30. Chưa đo thời gian thật trên máy shop: tốc độ thật phụ
thuộc web phản hồi, dòng tiến độ sẽ cho số mức giá/phút và thời
gian dự kiến ngay trong lần chạy đầu.

## Đồng bộ thứ 2 + thứ 6 hoặc thủ công (01/01/2027 17:03)
Anh chốt: "Đồng bộ thứ 2 và thứ 6 hàng tuần hoặc thủ công đi em,
chứ mỗi lần chạy lâu quá" — bỏ lịch 1 lần/ngày 07:30.
- `cai-lich-dong-bo.ps1` tạo task "Tool Tra Gop - Dong Bo Thu 2
  Thu 6 0730" với 1 CalendarTrigger `ScheduleByWeek`
  (WeeksInterval 1, DaysOfWeek Monday + Friday) lúc 07:30;
  StartBoundary là mốc thứ 2/thứ 6 07:30 tiếp theo trong tương
  lai nên cài xong không tự quét ngay. Giữ StartWhenAvailable
  (máy tắt đúng giờ thì mở máy + đăng nhập Windows xong chạy bù),
  WakeToRun, không chạy chồng, lỗi thử lại tối đa 2 lần cách
  15 phút, giới hạn 1 lần chạy nâng PT6H -> PT12H vì lần chạy
  thật đã kéo dài nhiều giờ. File cài tự xóa lịch cũ
  "Tool Tra Gop - Dong Bo 0730" (1 lần/ngày), bản 07:30+15:00 và
  "Dong bo gia tra gop" nếu có, để không còn chạy hằng ngày.
  `xoa-lich-dong-bo.bat` xóa cả tên lịch mới lẫn các tên cũ.
- Chạy tay giữ nguyên: bấm đúp `chay-dong-bo.bat` (hoặc nút Đồng
  bộ khi mở qua máy chủ cục bộ) bất kỳ lúc nào; quét xong tự đẩy
  GitHub như cũ nếu đã bật.
- `index.html` `renderStale`: cảnh báo dữ liệu cũ chỉ theo mốc
  thứ 2/thứ 6 07:30 gần nhất đã qua (quá mốc hơn 1 giờ và dữ
  liệu cũ hơn mốc trừ 30 phút), ghi rõ "mốc đồng bộ thứ 2/thứ 6
  07:30 (lịch thứ 2 + thứ 6, hoặc chạy tay...)". Dữ liệu thứ 6
  không bị báo cũ oan suốt cuối tuần; chạy tay ngày bất kỳ làm
  dữ liệu mới hơn mốc lịch gần nhất nên hết cảnh báo. `sw.js`
  cache v24.
- Hệ quả anh đã chấp nhận khi đổi lịch: giá/gói giữa hai lần
  đồng bộ có thể cũ tối đa vài ngày (thứ 2 -> thứ 6 là 4 ngày,
  thứ 6 -> thứ 2 là 3 ngày) nếu không chạy tay; đầu trang luôn
  hiện thời gian cập nhật để nhân viên xác nhận lại khi chốt.
Zip chép đè không chứa dữ liệu/checkpoint/device-id. Anh chép đè
vào `D:\Tool Trả Góp`, chọn Replace, rồi **bấm đúp
`cai-lich-dong-bo.bat` một lần** để thay lịch hằng ngày bằng
lịch thứ 2 + thứ 6 (chép đè không tự đổi lịch Windows), thấy
dòng "Cai lich thanh cong: dong bo thu 2 va thu 6 hang tuan luc
07:30" và Next Run Time là mốc thứ 2/thứ 6 tới. Sau đó bấm đúp
`day-len-github.bat` đẩy bản trang mới (cảnh báo dữ liệu cũ theo
lịch mới) lên web. Không cần đồng bộ lại chỉ vì đổi lịch.

## Giữ máy luôn thức khi đồng bộ (01/01/2027 17:08)
Anh dặn: "cho anh cái tool bấm vào cho máy luôn thức, chứ để máy đó
k dùng nó tự tắt màn hình lại dừng đồng bộ mất".
- `giu-may-luon-thuc.bat` (bấm đúp) + `giu_may_thuc.py`: gọi
  `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED |
  ES_DISPLAY_REQUIRED)` — máy không tự ngủ, không tự tắt màn hình
  chừng nào cửa sổ còn mở; bấm Enter/đóng cửa sổ là máy trở lại
  bình thường. Không cần quyền admin, không đổi cài đặt nguồn.
  Không chặn được anh tự bấm Sleep/Lock, gập máy, hết pin hay
  chính sách quản trị ép ngủ. Muốn tiện: chuột phải file .bat ->
  Send to -> Desktop (create shortcut) để bấm ngay ngoài màn hình.
- Tự động kèm đồng bộ, anh không phải nhớ bấm thêm:
  `chay-dong-bo.bat` (tay) và `dong-bo-tu-dong.bat` (lịch thứ 2 +
  thứ 6) tự bật `giu_may_thuc.py --stop-file ... --max-hours 12
  --quiet` thu nhỏ kèm theo, đồng bộ xong tạo file tín hiệu để
  tiến trình giữ thức tự tắt; tối đa 12 giờ rồi tự tắt để không
  giữ thức quên. `server.py` bọc `GiuMayThuc()` quanh lần đồng bộ
  bấm từ trang web. `day-len-github.py` đẩy thêm 2 file giữ thức.
Zip chép đè không chứa dữ liệu/checkpoint/device-id; chép đè vào
`D:\Tool Trả Góp`, chọn Replace. Không cần cài lại lịch, không cần
đồng bộ lại chỉ vì thay đổi này; từ lần đồng bộ sau máy tự giữ thức.

## Lấy dữ liệu nhanh hơn, vẫn kiểm tra tươi (01/01/2027 17:04)
Anh dặn kiểm tra cách lấy data nhanh hơn vì từ sáng chưa lần nào
chạy đủ 100%; lịch giữ nguyên **thứ 2 + thứ 6 07:30 hoặc chạy
tay**. Rà soát cho thấy phần chậm không chỉ là số họ sản phẩm:
mỗi mức giá gọi init/feature/prepaid/months rồi lưới kỳ hạn x %
(hơn trăm nghìn lượt gọi), bản cũ mở kết nối TCP/TLS mới cho từng
lượt, một web quá tải làm cả hai web nghỉ chung, nhiều họ trùng
chương trình/giá vẫn lấy lại cùng một lưới, nhóm web đã xác nhận
không có chương trình vẫn bị thử lại, và probe khác chương trình
phải gọi lại 4 lượt đầu. Bản này sửa các điểm đó trong `sync.py`:

- **Kết nối HTTPS dùng lại (keep-alive) + gzip** cho API danh mục,
  biến thể và giỏ trả góp; cookie phiên giỏ giữ đúng từng sản
  phẩm, phiên clone lưới có kết nối riêng cùng cookie/deviceId.
  Bớt bắt tay TLS lặp lại và giảm tải phía web, không đổi dữ liệu.
- **Bộ giới hạn thích ứng tách theo từng web**: TGDD bắt đầu 6
  lượt gọi giỏ cùng lúc, khỏe tăng dần tới 12; TopZone bắt đầu 3,
  tăng dần tới 6; giãn nhịp bắt đầu 20 ms. Web nào trả 429/503
  thì chỉ web đó giảm song song/nghỉ theo Retry-After (trần
  120s) hoặc backoff có trần, không cộng dồn và không giữ chỗ khi
  nghỉ. 12 họ sản phẩm cùng lúc, lưới mỗi sản phẩm tối đa 2 luồng
  con. Đây vẫn là luồng trên máy shop, không lách chặn của web.
- **Danh mục/biến thể**: các danh mục của TopZone + TGDD quét song
  song tối đa 6 danh mục (trang trong một danh mục vẫn tuần tự tới
  hết trang thật, thứ tự gộp TopZone trước giữ nguyên), qua bộ
  giới hạn riêng của từng web. GetPopup đã đủ biến thể được
  cache/single-flight trong cùng lần đồng bộ để nhiều mẫu cùng
  nhắc một model bộ nhớ khác không gọi trùng; kết quả rỗng/thiếu
  không cache nên thử lại vẫn gọi web thật.
- **Lưới kỳ hạn x % dùng chung có điều kiện chặt**: chỉ sau khi
  sản phẩm đã kiểm tra tươi feature/prepaid/months trong lần đồng
  bộ này và cùng web + cùng `saleProgramId` + cùng chữ ký điều
  khoản feature tươi (đối tác/kỳ hạn/%/lãi) + cùng giá + cùng
  danh sách %/kỳ hạn. Nhiều họ cùng khóa thì single-flight một
  lượt lấy lưới; bản dùng chung bỏ `packageId/packageName` nội bộ
  của sản phẩm gốc. Lưới rỗng/lỗi không chia sẻ, luồng chờ tự lấy
  riêng. Chữ ký chương trình không còn gồm `packageId` nên biến
  thể khác giá nhưng cùng điều khoản được tính lại tiền theo giá
  thay vì lấy lưới riêng chỉ vì mã gói nội bộ khác.
- **Probe không gọi thừa**: mức giá khác đại diện được kiểm tra
  chương trình một lần; nếu phải lấy lưới riêng thì tiếp tục
  trong cùng phiên probe, không gọi lại
  init/feature/prepaid/months. Dò cách gọi lưới ở tổ hợp gần
  12 tháng/trả trước 20% trước, rồi mới thử hai đầu lưới.
- **Không thử lại nhóm chắc chắn rỗng**: feature/prepaid/months
  đều trả 200 và đều rỗng thì web đã xác nhận không có chương
  trình; nhóm này không gọi lưới, không vào vòng thử lại và được
  ghi checkpoint cùng ngày. Nhóm lỗi/rỗng chưa chắc chắn vẫn thử
  lại bằng biến thể đại diện khác như cũ. Checkpoint sang ngày
  mới vẫn bị bỏ, gói lấy tươi từ đầu.
- Log thêm thời gian từng khâu danh mục/biến thể/gói/ghi dữ liệu;
  dòng cuối khâu gói ghi số lần dùng chung lưới, số mức giá không
  có chương trình, số lượt gọi lưới/tổ hợp kỳ hạn-% và số liệu
  quá tải/timeout theo từng web ở dòng tiến độ 30 giây.
  `data.json` đầy đủ ghi JSON gọn một dòng dạng streaming thay vì
  `indent=2` để cuối lần đồng bộ nhẹ bộ nhớ/thời gian hơn; bản web
  rút gọn giữ nguyên.
- Không lọc trước theo nhãn trả chậm 0%, không dùng lại gói ngày
  trước, không bỏ kỳ hạn/%/đối tác và không suy đoán gói: giá và
  gói 0% vẫn kiểm tra tươi từng mức giá như anh chốt. Chưa đo
  thời gian thật trên máy shop nên không hứa nhanh hơn bao nhiêu
  phần trăm; lần chạy đầu xem dòng tiến độ 30 giây (mức giá/phút,
  thời gian dự kiến, quá tải/timeout, song song tz/tgdd) là biết
  tốc độ thật và web đang phản hồi thế nào.
Zip chép đè không chứa dữ liệu/checkpoint/device-id/log/test. Anh
chép đè vào `D:\Tool Trả Góp`, chọn Replace, không xóa dữ liệu.
Nếu chưa cài lịch mới thì bấm đúp `cai-lich-dong-bo.bat` một lần
để lịch là thứ 2 + thứ 6 07:30; muốn chạy ngay thì bấm đúp
`chay-dong-bo.bat`. Chạy lại cùng ngày sẽ tiếp tục từ checkpoint
hôm nay nếu còn; muốn kiểm tra lại toàn bộ trong ngày thì chạy
`python sync.py --no-resume`.

## Cập nhật 01/01/2027 17:41 — vì sao bấm vào nhanh mà đồng bộ lâu, tăng tốc thêm

Anh hỏi vì sao bấm vào 1 sản phẩm trên web thì nhanh mà đồng bộ
lâu (ảnh 17:39: 90 giây vẫn 0/3.770 mức giá, timeout/lỗi, song
song giảm còn 2). Bấm vào web chỉ kiểm tra 1 sản phẩm; đồng bộ
kiểm tra tươi 3.770 mức giá, mỗi mức 4 lượt đầu
(init/feature/prepaid/months) + lưới kỳ hạn x % trả trước, tổng
hơn trăm nghìn lượt gọi giỏ, mỗi lượt web trả trung bình khoảng
1,6 giây trong ảnh. Ba điểm nghẽn đã sửa, không bỏ kỳ hạn/%/đối
tác nào, không lọc trước theo nhãn 0%, không dùng lại gói cũ,
không lách chặn của web:

- Họ sản phẩm trước đây xếp TopZone trước nên các luồng đầu toàn
  họ TopZone, bộ giới hạn TopZone chậm là mọi luồng cùng chờ
  trong khi Thế Giới Di Động ngồi không. Nay xen kẽ họ hai web
  theo tỉ lệ để cả hai cùng chạy ngay từ đầu.
- Timeout/lỗi làm bộ giới hạn giảm mạnh mà hồi rất chậm nên kẹt
  ở mức song song 2 dù web không báo quá tải 429. Nay timeout/lỗi
  giảm nhẹ hơn, sàn song song TGDD là 4 và hồi nhanh hơn (25 lượt
  ok tăng 1); web báo 429/503 vẫn giảm một nửa + nghỉ theo web.
- Một tổ hợp kỳ hạn/% timeout trước đây làm hỏng cả họ, cuối lần
  phải lấy lại toàn bộ lưới. Nay lỗi cô lập theo tổ hợp: timeout
  lưới 8 giây, chỉ thử lại đúng tổ hợp lỗi tối đa 3 vòng; còn lỗi
  sau các vòng mới vào vòng thử lại cuối lần như cũ, không cache
  lưới thiếu. Đã nhớ cách gọi lưới đúng thì bỏ lượt lấy danh sách
  đối tác thừa cho từng sản phẩm.
- Tiến độ và checkpoint ghi ngay khi từng mức giá xong, không
  chờ cả họ nhiều mức giá chạy hết mới hiện số; tắt giữa chừng
  chạy lại cùng ngày tiếp tục đúng phần còn lại.

Chưa đo thời gian thật trên máy shop nên không hứa nhanh hơn bao
nhiêu phần trăm; dòng tiến độ 30 giây (mức giá/phút, thời gian dự
kiến, quá tải/timeout, song song tz/tgdd) là tốc độ thật. Muốn
nhanh hơn nữa về bản chất chỉ còn bỏ bớt nhóm hàng (laptop/máy
tính bảng/đồng hồ thông minh chiếm phần lớn họ) hoặc giảm số tổ
hợp kỳ hạn/% kiểm tra — hai việc đó đổi phạm vi/độ đầy đủ nên chờ
anh chốt, bản này không tự làm.

## Cập nhật 01/01/2027 20:39 — sửa chốt ghi đè chặn oan dữ liệu mới

Anh nói "Sửa đi e" sau khi lần đồng bộ 20:21 quét đủ 5.822 biến
thể (giá/ảnh 5.822/5.822, chỉ 8 lỗi khâu gói) nhưng số biến thể
có gói 0% giảm 3.523 -> 1.796 nên chốt cũ (>15% tổng hoặc >40%
một web là chặn) không ghi đè, trang live kẹt ở dữ liệu
31/12/2026 18:11. Nguyên nhân: qua tháng nhiều chương trình 0%
bị off/web xác nhận không còn chương trình, số gói 0% giảm thật
chứ bản quét không hụt.

- `sync.py`: thay `partial_scan_reason()` bằng
  `scan_overwrite_assessment()` xét chất lượng bản quét, không
  chỉ đếm gói 0%. Quét đủ danh mục hai web, giá >=90%, ảnh >=80%,
  lỗi gói sau thử lại không nhiều thì số gói 0% giảm được coi là
  chương trình thay đổi thật và vẫn ghi dữ liệu mới; log và
  `kiem-tra-du-lieu.md` ghi rõ lý do chấp nhận.
- Vẫn chặn ghi đè (giữ bản cũ, lịch tự thử lại, `--force` để ghi
  bất chấp) khi quét lỗi/hụt nghiêm trọng: tổng biến thể quét
  dưới 50% số biến thể có gói 0% của bản cũ hoặc giảm >30% so
  với tổng quét lần trước, một web mất/hụt danh mục, giá <90%,
  ảnh <80%, lỗi gói >50 và >5% tổng quét, gói 0% sụt >80% tổng
  thể/một web, hoặc >70% sản phẩm có tín hiệu trả chậm 0% mà
  không lấy được gói 0% thật. Bản quét không còn gói 0% nào cũng
  bị chặn (chốt cũ bỏ sót ca này).
- Đã test mô phỏng 13 ca: đúng số liệu 20:21 (3.523 -> 1.796,
  quét 5.822, giá/ảnh 100%, lỗi gói 8, tín hiệu 1.794 có gói +
  987 không gói) được ghi đè kèm ghi chú; các ca danh mục hụt,
  mất một web, lỗi gói hàng loạt, giá/ảnh thấp, gói 0% sụt >80%,
  tín hiệu không gói >70% đều bị chặn.

Zip chép đè không chứa dữ liệu/checkpoint/device-id. Anh chép đè
vào `D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`/
`dong-bo-checkpoint.jsonl`, rồi bấm đúp `chay-dong-bo.bat` chạy
lại — cùng ngày máy tiếp tục từ checkpoint hôm nay, ghi dữ liệu
mới và tự đẩy GitHub. Không cần cài lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:12 — chèn ảnh sản phẩm mặc định tích sẵn

Anh gửi ảnh mục **Chèn ảnh sản phẩm vào ảnh báo giá / ảnh mỗi gói**
và dặn "Để mặc định tích nhé em": ô tick trong `index.html` nay có
`checked` sẵn và chữ hướng dẫn đổi thành "Mặc định tích sẵn".
Người dùng vẫn bỏ tích/tích lại được; lựa chọn lưu trên trình duyệt
của máy đó qua `localStorage` khóa `tool_include_product_image`
(chưa từng chọn thì bật, đã bỏ tích thì lần mở sau vẫn tắt, đã tích
lại thì vẫn bật). `sw.js` nâng cache lên v25 để máy nhận bản mới.

Zip chép đè không chứa dữ liệu/checkpoint/device-id. Anh chép đè
vào `D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`/
`dong-bo-checkpoint.jsonl`, rồi bấm đúp `day-len-github.bat` để đẩy
bản giao diện mới lên GitHub (không cần đồng bộ lại dữ liệu chỉ vì
đổi mặc định này). Không cần cài lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:14 — Tải ảnh ở thẻ đối tác có 2 tùy chọn

Anh gửi ảnh thẻ HOME CREDIT và dặn: bấm **Tải ảnh** ở thẻ đối tác
thì có 2 tùy chọn — tải ảnh như hiện tại đang chạy, hoặc tải ảnh
y hệt thẻ đối tác đó đang hiển thị trên web. Anh bổ sung ngay:
tùy chọn 2 cũng chèn số điện thoại liên hệ.

- Bấm **⬇️ Tải ảnh** ở bất kỳ thẻ đối tác nào nay hiện bảng chọn
  trượt từ dưới lên (2 nút to, dễ bấm trên điện thoại, có nút Hủy;
  bấm ra ngoài hoặc phím Esc cũng đóng).
- **Tùy chọn 1 — Ảnh báo giá như hiện tại:** giữ nguyên như trước,
  đầy đủ sản phẩm, giá, khuyến mại đầy đủ, địa chỉ 351 Nguyễn Hữu
  Thọ, số điện thoại đang cài và chèn ảnh sản phẩm theo ô tích
  (mặc định tích sẵn từ bản 21:12).
- **Tùy chọn 2 — Ảnh y hệt thẻ đối tác đang hiển thị:** vẽ lại đúng
  thẻ gói đang xem bằng canvas (màu đầu thẻ theo đối tác, nhãn
  "Trả chậm 0%", nhãn "Tiền mỗi tháng thấp nhất" + viền xanh nếu là
  gói rẻ nhất, khung tiền mỗi tháng, 3 ô trả trước/kỳ hạn/lãi suất,
  5 dòng chi tiết), không dính nút Tải ảnh hay thanh nút đáy màn
  hình. Cuối thẻ chèn thêm dải số điện thoại liên hệ — đúng số đang
  cài trong tool (mặc định 0909936989) kèm 351 Nguyễn Hữu Thọ —
  nằm dưới nội dung thẻ, không che dòng nào. Thẻ trên web không có
  tên sản phẩm/khuyến mại/ảnh sản phẩm nên ảnh này cũng không có
  các mục đó; muốn đầy đủ thì chọn tùy chọn 1.
- `sw.js` nâng cache lên v26 để máy nhận bản mới. Bản này vẫn chứa
  bản sửa chốt ghi đè 20:39 và mặc định tích chèn ảnh 21:12.

Zip chép đè không chứa dữ liệu/checkpoint/device-id. Anh chép đè
vào `D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`/
`dong-bo-checkpoint.jsonl`. Nếu anh chưa chạy lại đồng bộ sau bản
sửa 20:39 thì bấm đúp `chay-dong-bo.bat` (máy vừa đồng bộ dữ liệu
mới vừa tự đẩy GitHub); nếu đã đồng bộ xong rồi thì chỉ cần bấm
đúp `day-len-github.bat` để đẩy bản giao diện mới. Không cần cài
lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:40 — giá trả chậm khác giá hiển thị (OPPO Find X10 Pro Max)

Anh gửi link OPPO Find X10 Pro Max 5G 16GB/512GB Trắng
(`modelCode=234421`, `productCode=0131491005561`,
`saleProgramId=302`) và hỏi sao không thấy trong data
tinhtracham, dù web có gói 0% Home Credit/Shinhan/FE Credit và dữ
liệu live đã cập nhật 01/01/2027 20:44 (925 phiên bản hiển thị).

Nguyên nhân: giá hiển thị/khuyến mại của mẫu này là 46.900.000đ,
nhưng web ghi giá/khuyến mại đó không áp dụng trả chậm lãi suất đặc
biệt; các gói 0% tính trên **giá trả chậm 49.900.000đ**
(`installmentPrice` trong gói). Bản cũ kiểm số tiền gói theo giá
hiển thị (`_valid_package` trong `sync.py`, `validPackage` trong
`index.html`) nên loại sạch gói 0% thật (trả trước/tiền tháng lệch
hơn ngưỡng 2%/4%), sản phẩm bị lọc khỏi dữ liệu chỉ-gói-0%. Bản web
rút gọn (`webdata.py`) cũng bỏ `installmentPrice` nên dù giữ được
sản phẩm, giao diện vẫn tính lại theo giá khuyến mại.

Bản sửa:

- `sync.py`: kiểm gói theo `installmentPrice` của chính gói, vẫn
  chặn gói lẫn từ máy khác bằng tỉ lệ hợp lý so với giá hiển
  thị/giá niêm yết; lưu `installmentPrice` riêng cạnh `price` (giá
  hiển thị). Họ biến thể tách theo giá hiển thị + giá niêm yết;
  dùng chung gói trong họ chỉ tính lại theo giá trả chậm tươi của
  biến thể đó, không biết thì lấy lưới riêng; khóa dùng chung lưới
  theo giá trả chậm. Báo cáo `kiem-tra-du-lieu.md` đếm thêm số biến
  thể giá trả chậm khác giá hiển thị, và lỗi khâu gói ghi rõ khi web
  có trả gói nhưng số tiền không khớp giá.
- `webdata.py`: giữ `installmentPrice` trong từng gói (phần tử thứ
  8) và từng dòng sản phẩm (vị trí 14), kèm dấu
  `installmentPriceVersion: 1` để bản rút gọn cũ tự đóng gói lại.
- `index.html`: kiểm/tính gói theo giá trả chậm; ô giá mặc định là
  giá tính trả chậm; tìm kiếm/chi tiết/báo giá hiện rõ cả giá hiển
  thị và giá trả chậm 0% khi hai giá khác nhau. `sw.js` nâng cache
  lên v27. Vẫn giữ chốt ghi đè 20:39, mặc định tích chèn ảnh 21:12
  và Tải ảnh 2 tùy chọn + số điện thoại 21:14.

Đã test mô phỏng đúng mẫu OPPO (46,9/49,9 triệu, Home Credit trả
trước 14.970.000đ, Shinhan 29.940.000đ, FE Credit 19.960.000đ):
sync giữ sản phẩm + gói, bản rút gọn giữ hai giá, giao diện gộp
đúng 1 dòng, tính Home Credit 6 tháng trả trước 14.970.000đ —
5.822.000đ/tháng chưa phí, báo giá ghi cả hai giá; gói lẫn từ máy
40,49 triệu sang máy 8,19 triệu vẫn bị loại. `py_compile` và
`node --check` đạt. Chưa kiểm chứng live trên máy shop: anh phải
đồng bộ lại thì mẫu này mới vào dữ liệu.

Zip chép đè không chứa dữ liệu/checkpoint/device-id. Anh chép đè
vào `D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`/
`dong-bo-checkpoint.jsonl`, rồi bấm đúp `chay-dong-bo.bat` chạy
lại (bắt buộc đồng bộ lại, chỉ đẩy giao diện thì sản phẩm vẫn chưa
có trong dữ liệu); xong máy tự đẩy GitHub. Không cần cài lại lịch
thứ 2 + thứ 6 07:30.

# Hướng dẫn cài đặt Tính Trả Chậm ICT trên máy Windows

Anh chỉ cần cài **một thứ duy nhất: Python** (miễn phí). Không cần cài thêm thư viện nào.

## Bước 1 — Cài Python (làm 1 lần)
1. Vào https://www.python.org/downloads/ bằng Chrome/Edge.
2. Bấm nút tải Python bản mới nhất cho Windows, mở file vừa tải.
3. Ở màn hình đầu tiên, **tick ô “Add python.exe to PATH”** (rất quan trọng).
4. Bấm **Install Now**, chờ cài xong rồi đóng cửa sổ.

> Máy đã có Python rồi thì bỏ qua bước này. Bấm đúp file ở bước 3, nếu máy báo chưa có Python thì quay lại bước 1.

## Bước 2 — Giải nén thư mục tool
1. Bấm chuột phải file `tool-tra-gop.zip` → **Extract All…** → **Extract**.
2. Để thư mục ở chỗ dễ tìm, ví dụ `Desktop\tool-tra-gop`.

## Bước 3 — Chạy đồng bộ lần đầu
1. Mở thư mục `tool-tra-gop`, **bấm đúp `chay-dong-bo.bat`**.
2. Cửa sổ đen hiện lên, máy tự quét **chỉ sản phẩm chính** trên TopZone (iPhone/iPad/Mac/Apple Watch) và Thế Giới Di Động (điện thoại, laptop, máy tính bảng, đồng hồ thông minh). **Điện Máy Xanh đang tạm bỏ khỏi tool từ 01/01/2027** để đồng bộ nhanh hơn; đã bỏ PC máy in, màn hình, máy lọc không khí, nồi cơm điện, bếp điện theo anh chốt 31/12/2026 — không quét phụ kiện/ốp lưng/sạc/tai nghe/loa/đồng hồ thường cho nhanh: giá, khuyến mại và **data trả góp toàn quốc** (không chỉ Đà Nẵng; tồn kho theo Đà Nẵng). Chờ đến khi hiện dòng `Đã ghi ... sản phẩm`.
3. Thấy 2 file `data.json` và `data.js` trong thư mục là thành công. Nếu báo lỗi, chụp màn hình gửi em xem.

> Muốn thử nhanh trước: mở Command Prompt trong thư mục tool và gõ `python sync.py --limit 1` (chỉ quét 1 danh mục đầu mỗi web).

## Bước 4 — Mở Tính Trả Chậm ICT
- Bấm đúp `index.html` để mở trực tiếp bằng trình duyệt (mở từ ổ đĩa cũng được, tool đọc data thật từ `data.js` cùng thư mục). **Quan trọng:** `index.html`, `data.js`, `data.json` phải nằm cùng một thư mục; đừng tách riêng file `index.html` ra chỗ khác. Gõ tên sản phẩm (gõ tắt như `ip18pm` cũng được), sửa giá theo cửa hàng, nhập số tiền trả trước, bật/tắt phí thu hộ 12.000đ/tháng.
- Dòng trên cùng của tool hiện thời gian đồng bộ. Nếu hiện “dữ liệu mẫu (demo)” nghĩa là chưa chạy bước 3 thành công, hoặc `index.html` đang không nằm cùng thư mục với `data.js` — anh chạy lại `chay-dong-bo.bat` rồi mở lại `index.html` trong đúng thư mục đó.

## Bước 5 — Hẹn giờ tự chạy thứ 2 và thứ 6 lúc 07:30
Bấm đúp **`cai-lich-dong-bo.bat`** trong thư mục tool là xong (chi tiết ở mục cập nhật 01/01/2027 17:03 cuối file này). Các ngày khác không tự đồng bộ; muốn cập nhật ngay thì bấm đúp **`chay-dong-bo.bat`** chạy tay. Máy tắt đúng giờ thứ 2/thứ 6 thì mở máy và đăng nhập Windows xong sẽ tự chạy bù.

## Bước 6 — Đưa lên GitHub (không bắt buộc)
Chỉ làm khi anh muốn nhân viên mở tool bằng link web:
1. Tạo tài khoản/repo trống trên https://github.com bằng trình duyệt.
2. Tải các file `index.html`, `data.js`, `data.json`, `sync.py`, `chay-dong-bo.bat`, `HUONG-DAN-CAI-DAT.md` lên repo.
3. Vào **Settings → Pages**, chọn nhánh `main`, thư mục `/ (root)`, Save. GitHub cho anh link dạng `https://<tên>.github.io/<repo>/`.
4. Lưu ý: máy chủ GitHub không gọi được các web bán hàng, nên vẫn chạy `chay-dong-bo.bat` trên máy ở Việt Nam rồi tải dữ liệu mới lên repo sau mỗi lần đồng bộ thứ 2/thứ 6 hoặc chạy tay.

## Gặp lỗi thường gặp
- **“python is not recognized”**: chưa tick “Add python.exe to PATH” khi cài. Cài lại Python và tick ô đó.
- **Quét ra 0 sản phẩm/lỗi kết nối**: kiểm tra mạng, tắt VPN/proxy nước ngoài nếu có, chạy lại. Tool giữ `data.json`/`data.js` cũ, không ghi đè dữ liệu tốt.
- **Mở tool vẫn hiện demo/tìm không thấy sản phẩm**: kiểm tra `data.js` có nằm cùng thư mục với `index.html` không; chạy lại `chay-dong-bo.bat` trong thư mục đó rồi mở lại `index.html` (bấm Ctrl+F5 nếu trình duyệt còn giữ bản cũ).
- **Giá trên tool khác giá cửa hàng**: sửa trực tiếp ô “Giá sản phẩm” trên tool khi tư vấn khách.


## Data trả góp chi tiết theo đối tác/kỳ hạn
- Lần đồng bộ thường đã lấy trường trả góp API trả kèm từng sản phẩm (trả chậm 0%, đối tác/kỳ hạn/% trả trước/lãi/phí nếu API nêu rõ).
- Để chốt gói chi tiết như trang trả chậm trên web, anh chạy thêm 1 lần lệnh dò endpoint trong thư mục tool:
  `python sync.py --probe-installment`
  Lệnh này tạo file `probe-tra-cham.json`; anh gửi file đó cho em, em chốt endpoint thật rồi cập nhật script. Không cần đăng nhập hay mua hàng.


## Gói trả góp chi tiết (đối tác/kỳ hạn)

Bản mới tự lấy gói chi tiết theo từng đối tác/kỳ hạn/% trả trước/lãi suất cho toàn bộ sản phẩm chính khi chạy `chay-dong-bo.bat` (endpoint `/installment/Financial/getlistcompanyresult` qua cart gateway của từng web). Trước khi quét full, anh chạy thử 1 sản phẩm mẫu mỗi web:

```
python sync.py --test-installment
```

Xem màn hình hiện số gói lấy được; nếu lỗi, gửi lại file `test-tra-gop.json` trong thư mục tool. Quét nhanh không lấy gói chi tiết: `python sync.py --no-installment`.

## Cập nhật 31/12/2026 — luồng giỏ trả góp
Bản mới tự khởi tạo giỏ trả góp cho từng sản phẩm (POST Financial/get với modelCode/productCode/saleProgramId, giữ cookie session) rồi mới lấy gói theo đối tác/kỳ hạn. Không đăng nhập, không điền thông tin khách, không đặt hàng.
Anh chạy thử: mở cmd trong thư mục tool, gõ `python sync.py --test-installment`. Xem dòng initCart và số gói mỗi web; nếu lỗi gửi lại `test-tra-gop.json`.

## Cập nhật 31/12/2026 14:47 — gói thật từ feature + lưới kỳ hạn/%
Init giỏ đã thành công cả 3 web, feature trả gói thật. Bản này dùng feature làm nguồn gói chính và gọi thêm getlistcompanyresult theo từng kỳ hạn/% trả trước cụ thể (Month/Percent như web; bản cũ gọi 0/0 nên 0 gói). Anh chạy `python sync.py --test-installment`, xem dòng TỔNG số gói mỗi web; gói > 0 cả 3 web thì bấm đúp `chay-dong-bo.bat` quét full (sẽ lâu hơn vì lấy gói từng sản phẩm, có cache gói dùng chung). Nếu lỗi gửi lại `test-tra-gop.json`.

## Cập nhật 31/12/2026 — bỏ 5 nhóm, quét nhanh hơn, chép đè giữ dữ liệu
- **Đã bỏ khỏi danh mục quét** theo anh chốt: PC máy in, màn hình máy tính, máy lọc không khí, nồi cơm điện, bếp điện. Các nhóm còn lại giữ như cũ: TopZone iPhone/iPad/Mac/iMac/Apple Watch; Thế Giới Di Động điện thoại, laptop, máy tính bảng, đồng hồ thông minh; Điện Máy Xanh tivi, tủ lạnh, máy giặt, máy lạnh, máy sấy quần áo, máy lọc nước, máy nước nóng, tủ đông, robot hút bụi. Ước còn khoảng 5.227 sản phẩm (từ 6.885, bỏ khoảng 1.658 sản phẩm của 5 nhóm trên).
- **Gói trả góp lấy tươi mỗi lần đồng bộ (chốt 31/12/2026 18:31):** không dùng lại gói cũ trong `data.json`, vì qua ngày/tháng gói có thể bị off 1-2 mức trả trước hoặc số tháng dù giá không đổi. Biến thể cùng mẫu, cùng giá và chương trình (khác màu/dung lượng) dùng chung một lần lấy gói tươi trong cùng lần quét.
- **Cập nhật bản mới kiểu chép đè, không mất dữ liệu:** file zip bản cập nhật **không chứa `data.json`/`data.js`** nên không ghi đè dữ liệu anh đã quét. Anh giải nén zip, chép các file chương trình (`sync.py`, `index.html`, `chay-dong-bo.bat`, hướng dẫn...) đè vào thư mục tool cũ (ví dụ `D:\Tool Trả Góp`), chọn Replace/thay thế khi Windows hỏi. **Không xóa thư mục cũ, không xóa `data.json`/`data.js`/`device-id.txt`.** Dữ liệu đã quét giữ nguyên, mở `index.html` dùng tiếp ngay; lần chạy đồng bộ sau lấy gói tươi đang chạy cho toàn bộ sản phẩm.

## Cập nhật 31/12/2026 — đủ biến thể dung lượng/màu + thêm/bớt nhóm hàng
- **Nguyên nhân thiếu bản bộ nhớ:** API danh mục của 3 web chỉ trả 1 biến thể đại diện cho mỗi mẫu (ví dụ S26 Ultra chỉ 12GB/256GB), dù trang chi tiết trên web có đủ dung lượng/màu. Bản này sau khi quét danh mục sẽ gọi chi tiết từng mẫu (`/Product/GetProductDetail`), lấy mọi mã biến thể dung lượng/màu rồi lấy giá/khuyến mại/chương trình riêng cho từng biến thể. Gói trả góp lấy theo từng biến thể; biến thể cùng mẫu + cùng giá + cùng chương trình dùng chung một lần lấy gói cho nhanh.
- **Thử trước 1 mẫu:** mở cmd trong thư mục tool, gõ `python sync.py --test-variants` — màn hình liệt kê mọi bản bộ nhớ/màu của S26 Ultra kèm giá. Đúng thì bấm đúp `chay-dong-bo.bat` quét full. Lần quét full đầu tiên sẽ lâu hơn vì phải lấy chi tiết từng biến thể; mỗi lần đồng bộ gói trả góp đều lấy tươi đang chạy.
- **Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`; chép đè file chương trình vào thư mục cũ, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`. Dữ liệu và gói đã quét giữ nguyên.
- **Thêm/bớt nhóm hàng sau này:** nhắn em tên nhóm muốn thêm/bỏ, em sửa và gửi gói chép đè như trên. Tự làm: mở `sync.py`, tìm khối `SITES` ở đầu file, mỗi web có danh sách `"cats"` là các nhóm đang quét — thêm mã nhóm vào danh sách của web đó (ví dụ thêm `"may-loc-khong-khi"` vào `"cats"` của `dmx` để quét lại máy lọc không khí), hoặc xóa mã nhóm khỏi danh sách để bỏ. Lưu file rồi chạy lại `chay-dong-bo.bat`; dữ liệu cũ vẫn giữ, nhóm mới tự được lấy thêm, nhóm đã bỏ sẽ không còn trong dữ liệu mới.

## Cập nhật 31/12/2026 18:12 — mỗi bản bộ nhớ 1 dòng + gói đại diện theo đối tác
- **Tìm kiếm gọn hơn:** các màu/biến thể cùng cấu hình (ví dụ cùng 12GB/256GB) và cùng giá chỉ hiện **1 dòng đại diện**, ghi rõ đã gộp bao nhiêu màu/biến thể. Nếu màu/biến thể khác giá, tool giữ dòng riêng theo từng giá và ghi rõ các mức giá còn lại. Gói trả góp, khuyến mại và đối tác của các màu được gộp chung, không mất gói.
- **Gói đại diện:** phần chi tiết chỉ hiện **mỗi đối tác 1 gói tốt nhất cho khách**, chọn theo tiêu chí: lãi thấp nhất (0% trước), chênh lệch/tổng trả thấp, tiền mỗi tháng thấp, kỳ hạn dài và trả trước thấp. Toàn bộ gói vẫn còn trong nút **“Xem tất cả … gói trả góp trên web”**, bấm vào mới mở danh sách đầy đủ.
- **Cập nhật kiểu chép đè, không quét lại:** zip không chứa `data.json`/`data.js`. Anh giải nén, chép đè file chương trình vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`, rồi tải lại trang `index.html` (Ctrl+F5 nếu trình duyệt còn giữ bản cũ). Dữ liệu đã quét giữ nguyên.

## Cập nhật 31/12/2026 — nút "Đồng bộ dữ liệu" trên tool (chay-may-chu.bat)
- Trình duyệt mở trực tiếp `index.html` (file://) hoặc mở trên GitHub Pages **không tự chạy được** `sync.py` trên máy shop — đó là giới hạn bảo mật của trình duyệt, không phải lỗi tool. Ở hai cách mở đó, nút **🔄 Đồng bộ dữ liệu** trên đầu trang sẽ hiện hướng dẫn này thay vì giả vờ đồng bộ.
- **Muốn bấm nút là đồng bộ thật:** vào thư mục tool, bấm đúp **`chay-may-chu.bat`**. Cửa sổ đen mở máy chủ cục bộ và trình duyệt tự mở tool tại `http://127.0.0.1:8765`. Bấm **🔄 Đồng bộ dữ liệu** trên trang: tool chạy `sync.py` ngay trên máy shop, hiện tiến độ và thời gian chạy ngay dưới nút (bấm "Xem tiến độ đồng bộ chi tiết" để xem log đầy đủ); đồng bộ xong trang tự tải dữ liệu mới, không cần mở lại. Trong lúc chờ, dữ liệu cũ vẫn dùng/tư vấn bình thường. Nếu đồng bộ lỗi, dữ liệu cũ vẫn giữ nguyên và log hiện rõ để chụp gửi em.
- **Giữ cửa sổ đen của `chay-may-chu.bat` mở** trong lúc dùng tool; đóng cửa sổ đó là tắt máy chủ, nút đồng bộ sẽ báo chưa nối được. Muốn dùng lại thì bấm đúp `chay-may-chu.bat` lần nữa. Máy chủ chỉ nghe ở `127.0.0.1` (chính máy shop), không mở ra mạng ngoài.
- Cách cũ vẫn dùng được: bấm đúp `chay-dong-bo.bat`, chờ hiện `Đã ghi ... sản phẩm`, rồi mở/tải lại `index.html`. Hẹn giờ 07:30 ở Bước 5 vẫn trỏ vào `chay-dong-bo.bat` như cũ.
- **Cập nhật kiểu chép đè:** zip bản này có thêm `server.py` + `chay-may-chu.bat`, không chứa `data.json`/`data.js`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`, không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 18:29 — tự đồng bộ 07:30 và 15:00 hằng ngày
Anh dặn máy chạy lấy data 2 lần/ngày: buổi sáng 07:30 và buổi chiều 15:00 để xem hệ thống có thay đổi gì không.

**Cài lịch (làm 1 lần):** vào thư mục tool, bấm đúp **`cai-lich-dong-bo.bat`**. Thấy dòng “Cai lich thanh cong: dong bo luc 07:30 va 15:00 hang ngay” là xong. Không cần mở Task Scheduler làm tay nữa; nếu anh đã tạo lịch tay “Dong bo gia tra gop” theo Bước 5 cũ, file cài sẽ tự xóa lịch cũ đó để không chạy trùng.

**Lịch chạy thế nào:**
- 07:30 và 15:00 hằng ngày máy tự chạy `dong-bo-tu-dong.bat` (quét như `chay-dong-bo.bat` nhưng không chờ bấm phím), ghi nhật ký vào file **`dong-bo.log`** trong thư mục tool — muốn xem lần chạy gần nhất có lỗi không thì mở file này, xem đoạn cuối.
- **Máy tắt đúng giờ:** khi anh mở máy và **đăng nhập Windows** xong, lịch tự chạy bù ngay (StartWhenAvailable). Máy đang ngủ (sleep) thì lịch đánh thức máy để chạy. Trong lúc chưa chạy bù, tool vẫn dùng dữ liệu lần quét trước, đầu trang có ghi rõ thời gian đồng bộ.
- Lần chạy trước chưa xong thì lần sau không chạy chồng lên; chạy lỗi (ví dụ mất mạng) thì tự thử lại tối đa 2 lần, cách nhau 15 phút.
- Lưu ý: lịch chỉ chạy khi đã đăng nhập Windows. Nếu anh đổi tên/di chuyển thư mục tool, bấm đúp lại `cai-lich-dong-bo.bat` ở thư mục mới để lịch trỏ đúng chỗ.
- **Muốn bỏ lịch:** bấm đúp **`xoa-lich-dong-bo.bat`**. Tool vẫn dùng bình thường, đồng bộ tay bằng `chay-dong-bo.bat` hoặc nút Đồng bộ dữ liệu qua `chay-may-chu.bat`.

**Cập nhật kiểu chép đè:** zip bản này có thêm `cai-lich-dong-bo.bat`, `cai-lich-dong-bo.ps1`, `dong-bo-tu-dong.bat`, `xoa-lich-dong-bo.bat`, không chứa `data.json`/`data.js`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`, rồi bấm đúp `cai-lich-dong-bo.bat` một lần. Dữ liệu đã quét giữ nguyên, không phải quét lại.

## Cập nhật 31/12/2026 18:31 — gói trả góp luôn lấy đúng gói đang chạy
Anh dặn: lấy đúng các gói đang chạy của sản phẩm; qua ngày/tháng gói trả góp có thể thay đổi, bị off 1-2 gói trả trước hoặc số tháng.

**Cơ chế bản này:**
- Mỗi lần đồng bộ (07:30, 15:00, bấm tay/nút Đồng bộ) đều **lấy gói tươi từ web cho toàn bộ sản phẩm**, không dùng lại gói cũ trong `data.json`. Bản trước dùng lại gói khi giá/khuyến mại không đổi — đã bỏ, vì gói bị off có thể xảy ra mà giá không đổi.
- Sản phẩm dựng mới mỗi lần quét; web trả rỗng/lỗi cho mẫu nào thì mẫu đó để trống gói trong lần này và ghi lỗi vào log/`errors`, **không đắp gói cũ** đã có thể bị off.
- Tối ưu còn giữ chỉ trong cùng một lần quét: biến thể cùng mẫu + cùng giá + cùng chương trình dùng chung một lần lấy gói tươi; cache lưới kỳ hạn x % trả trước chỉ dùng sau khi đã gọi tươi feature/prepaid/months của mẫu, khóa cache gồm bộ mã gói + % trả trước + kỳ hạn hiện tại nên gói/%/tháng bị off là cache tự hết hiệu lực.
- Đánh đổi: mỗi lần đồng bộ lâu hơn bản dùng lại gói cũ, đổi lại gói luôn đúng hiện tại. Trong lúc quét, tool vẫn dùng dữ liệu lần trước; quét xong dữ liệu mới thay vào, đầu trang ghi rõ thời gian đồng bộ.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`. Giải nén, chép đè file chương trình vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`. Dữ liệu hiện tại giữ nguyên để dùng ngay; lần đồng bộ kế tiếp sẽ lấy gói tươi toàn bộ.

## Cập nhật 31/12/2026 18:33 — bộ tính năng hoàn thiện + xuất hình báo giá
Anh chốt làm tất cả các mục đề xuất, thêm xuất hình ảnh gửi room/khách:

- **Báo giá gửi khách/room:** dưới phần tùy chọn trả góp có thẻ **Báo giá** với 4 nút: **Sao chép báo giá (Zalo)** (dán vào Zalo/room), **Xuất hình ảnh báo giá** (tải file `bao-gia-tra-gop.png` đẹp, gửi room/gửi khách), **Sao chép hình ảnh** (dán thẳng vào Zalo nếu trình duyệt hỗ trợ), **In thẻ báo giá**. Nội dung gồm sản phẩm, giá, khuyến mại, gói tốt nhất, trả trước, tiền mỗi tháng, so sánh đối tác, địa chỉ + số điện thoại shop.
- **So sánh 2-3 gói cạnh nhau:** bảng so sánh các đối tác cùng kỳ hạn đang chọn, trả trước gần nhất với mức anh nhập, gói tốt nhất đánh dấu ⭐.
- **Cảnh báo dữ liệu cũ:** đầu trang hiện khung vàng nếu đã qua mốc đồng bộ 07:30/15:00 hơn 1 giờ mà dữ liệu vẫn là bản trước — nhắc kiểm tra máy shop và xác nhận lại giá/gói.
- **Tồn kho:** hiện số tồn/có thể mua nếu API trả; API hiện **không trả tồn chi tiết theo từng shop/shop gần**, tool ghi rõ điều này, không tự bịa tồn — anh kiểm tra tồn trên hệ thống shop.
- **Báo cáo thay đổi mỗi lần quét:** sau đồng bộ, tool hiện thẻ **Thay đổi ở lần đồng bộ gần nhất** (bao nhiêu sản phẩm đổi giá, đổi gói, mới, ngừng/hết + ví dụ gói mới mở/bị tắt). Chi tiết đầy đủ trong file `thay-doi-gan-nhat.md` cạnh tool.
- **Vừa xem / hay tra cứu:** dưới ô tìm kiếm hiện sản phẩm vừa xem và hay tra nhất trên máy đó, bấm là mở lại.
- **Giá/ghi chú tại cửa hàng:** trong chi tiết sản phẩm, lưu giá tại shop + ghi chú (ví dụ còn mấy máy); lần sau chọn lại sản phẩm tool tự áp giá shop, không phải sửa tay mỗi lần. Lưu trên trình duyệt của máy đó.
- **Mất mạng:** khi mở qua GitHub Pages/localhost, tool lưu bản gần nhất; mất mạng vẫn mở và tư vấn bằng dữ liệu lần đồng bộ gần nhất (đầu trang ghi rõ thời gian).
- **GitHub dùng chung (repo `tinhtracham`, tài khoản `lebangdinh`):** máy chủ GitHub không quét được 3 web nên máy shop quét rồi tự đẩy lên. Làm 1 lần: (1) tạo repo **Public** tên `tinhtracham` trên github.com; (2) cài Git for Windows nếu máy chưa có (https://git-scm.com/download/win); (3) bấm đúp **`day-len-github.bat`**, đăng nhập GitHub khi Git hỏi; (4) vào repo → Settings → Pages → Branch `main`, thư mục `/ (root)` → Save. Link cho nhân viên: `https://lebangdinh.github.io/tinhtracham/`. Từ đó mỗi lần đồng bộ 07:30/15:00 máy tự đẩy dữ liệu mới lên GitHub. Không đẩy `device-id.txt`/log/file test.

**Cập nhật kiểu chép đè:** zip có thêm `day-len-github.py`, `day-len-github.bat`, `sw.js`, `manifest.webmanifest`, không chứa `data.json`/`data.js`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`, tải lại trang. Không phải quét lại.

## Cập nhật 31/12/2026 18:44 — nén dữ liệu đẩy GitHub (sửa lỗi file 445 MB)
Lần đẩy đầu GitHub từ chối vì `data.json` và `data.js` mỗi file 445,64 MB, vượt giới hạn 100 MB/file.

**Cơ chế bản này:**
- `data.json` đầy đủ vẫn giữ nguyên trên máy shop (mọi trường API trả), **không đẩy lên GitHub nữa**.
- Thêm `webdata.py`: tạo bản web rút gọn `data-web.json` + `data.js` từ dữ liệu hiện có — bỏ trường thừa tool không dùng, gộp bộ gói trả góp/khuyến mại trùng giữa các biến thể dùng chung. Mọi thông tin tool hiển thị/tính toán (giá, khuyến mại, gói theo đối tác/kỳ hạn/trả trước/lãi/tiền tháng, tồn kho) giữ đúng như cũ, file nhỏ hơn giới hạn GitHub rất nhiều nên nhân viên tải nhanh.
- Anh **không phải quét lại**: chép đè bản mới rồi bấm đúp lại **`day-len-github.bat`**, script tự nén từ `data.json` sẵn có rồi đẩy. Bản clone cũ trong thư mục `github-repo` chứa commit file 445 MB đã bị GitHub từ chối sẽ tự được tải lại sạch (chỉ thư mục clone đó, dữ liệu/tool chính giữ nguyên). File trong `.git` trên Windows có thể ở trạng thái chỉ đọc khiến việc xóa báo lỗi quyền truy cập; script tự bỏ chỉ đọc để xóa, nếu vẫn không xóa được thì đổi tên thư mục clone cũ thành `github-repo-cu-...` rồi clone sạch vào chỗ cũ (thư mục cũ anh xóa tay sau cũng được).
- Từ đó mỗi lần đồng bộ 07:30/15:00, `sync.py` ghi `data.json` đầy đủ + bản rút gọn, rồi tự đẩy bản rút gọn lên GitHub. Đẩy xong anh bật Pages 1 lần: repo → Settings → Pages → Branch `main`, thư mục `/ (root)` → Save; link nhân viên `https://lebangdinh.github.io/tinhtracham/`.

**Cập nhật kiểu chép đè:** zip có thêm `webdata.py`, không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`**.
> Cập nhật 31/12/2026 tối: sửa lỗi trang GitHub Pages kẹt "Đang tải dữ liệu…" (script dừng trước khi tải dữ liệu thật). Chép đè gói mới, chạy day-len-github.bat đẩy lại, mở trang bấm Ctrl+F5 một lần.

## Cập nhật 31/12/2026 tối — sửa lẫn số tiền gói giữa các sản phẩm
- Lỗi đã thấy trên bản live: sản phẩm mặc định Apple Watch SE 3 giá 8.190.000đ nhưng bảng so sánh/gói đại diện/báo giá hiện trả trước 12.147.000đ/8.098.000đ của máy khoảng 40,49 triệu; đổi sản phẩm vẫn lẫn số cũ.
- Nguyên nhân: khi quét song song, các phiên lấy gói dùng chung một mã thiết bị nên giỏ trả góp phía server có thể lẫn giữa các sản phẩm; giao diện lại tin số tiền tuyệt đối lưu trong gói. Bản này sửa cả hai: mỗi sản phẩm một mã thiết bị riêng khi quét, cache lưới gói bắt buộc theo giá, gói không khớp giá sản phẩm bị loại; giao diện tính lại trả trước/tiền tháng từ giá hiện tại + % trả trước/kỳ hạn/lãi của gói, nên **dữ liệu đã quét hiển thị đúng ngay, không phải quét lại**.
- Bảng so sánh, gói đại diện, báo giá sao chép, hình ảnh xuất và thẻ in đều cập nhật ngay khi đổi sản phẩm, sửa giá, đổi số tiền/% trả trước, đổi kỳ hạn hoặc bật/tắt phí thu hộ.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào `D:\Tool Trả Góp`, chọn Replace, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 19:18 — khuyến mại chỉ để mấy cái đại diện hấp dẫn nhất
Anh gửi ảnh điện thoại phần **Khuyến mại** liệt kê rất dài nhiều phiếu mua hàng và dặn chỉ để mấy cái đại diện hấp dẫn nhất:

- **Chi tiết sản phẩm:** mục đổi thành **Khuyến mại nổi bật**, chỉ hiện **3 ưu đãi đại diện hấp dẫn nhất** kèm dòng ghi đã chọn 3 trong tổng số khuyến mại của web; phần còn lại nằm trong **Xem thêm … khuyến mại khác**, bấm mới mở ra. Sản phẩm có từ 3 khuyến mại trở xuống thì hiện hết như cũ, không có nút xem thêm.
- **Cách chọn:** ưu tiên giá trị tiền lớn và **giảm trực tiếp/hoàn tiền** (trọng số cao hơn phiếu mua hàng vì phiếu phải mua thêm món khác mới dùng được); thu cũ đổi mới, mua kèm là ưu đãi có điều kiện nên xếp sau giảm trực tiếp cùng giá trị; cùng một loại ưu đãi bị giảm điểm dần để 3 dòng đại diện không toàn phiếu mua hàng giống nhau. Số tiền ngưỡng kiểu "mua … từ 500.000đ" không bị tính nhầm thành giá trị ưu đãi. Chữ khuyến mại giữ nguyên của web, dữ liệu gốc không bị cắt — chỉ rút gọn cách hiển thị.
- **Báo giá sao chép/in:** dòng **Khuyến mại nổi bật** lấy đúng 3 ưu đãi trên, còn lại ghi "+… ưu đãi khác tại cửa hàng".
- **Hình ảnh xuất/sao chép hình:** chỉ để **2 khuyến mại đại diện hấp dẫn nhất**, mỗi ưu đãi một dòng cho dễ đọc trên điện thoại, kèm "+… ưu đãi khác tại cửa hàng" nếu còn.
- `sw.js` tăng cache v6 để trình duyệt bỏ bản trang cũ.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 19:22 — ảnh báo giá đầy đủ khuyến mại, sửa được text
Anh gửi ảnh báo giá iPhone 18 Pro Max 256GB (chỉ hiện 2 phiếu mua hàng,
phần dưới trống nhiều) và dặn hiển thị đầy đủ khuyến mại trong ảnh để
gửi khách, hoặc có tùy chọn sửa text, ảnh:

- **Báo giá và hình ảnh đầy đủ khuyến mại:** báo giá sao chép gửi
  Zalo/room, thẻ in và hình ảnh xuất/sao chép đều liệt kê **toàn bộ
  khuyến mại** của sản phẩm dưới mục "Khuyến mại đầy đủ (N ưu đãi)",
  mỗi ưu đãi một dòng, không còn rút gọn "+… ưu đãi khác tại cửa
  hàng". Phần chi tiết sản phẩm phía trên giữ nguyên **3 ưu đãi nổi
  bật** + "Xem thêm … khuyến mại khác" cho gọn như anh vừa chốt.
- **Ảnh tự giãn chiều cao:** bỏ khổ cố định 1080×1350 gây trống thừa;
  ảnh rộng 1080, cao theo đúng nội dung — ít khuyến mại thì thấp gọn,
  nhiều khuyến mại thì cao lên, thẻ trắng ôm sát chữ.
- **Sửa nội dung báo giá tự do:** bấm **Sửa nội dung báo giá** để mở ô
  text, chỉnh bất cứ dòng nào (thêm ghi chú, sửa khuyến mại, đổi lời
  chào…) trước khi gửi. Sao chép báo giá, xuất hình, sao chép hình và
  in đều dùng bản đã sửa; hình được vẽ lại từ text đã sửa. Nội dung đã
  sửa giữ nguyên khi anh đổi giá/trả trước/kỳ hạn/phí thu hộ; muốn quay
  về bản gốc bấm **Lấy lại nội dung tự động**, chọn sản phẩm khác thì
  tool tự lấy báo giá tự động của sản phẩm mới.
- `sw.js` tăng cache v7 để trình duyệt bỏ bản trang cũ.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 19:25–19:28 — tải ảnh mỗi gói, sửa sđt, chèn ảnh sản phẩm
Anh gửi ảnh thẻ gói FE Credit và dặn thêm mục tải ảnh ở mỗi gói, thêm địa chỉ và số điện thoại, có tùy chọn sửa số điện thoại lưu mặc định trên trình duyệt, áp dụng mọi mục gửi khách/tải về, và tùy chọn chèn thêm ảnh sản phẩm (mặc định không chèn, ảnh lấy từ nguồn 3 web):

- **Tải ảnh ở mỗi gói:** mỗi thẻ đối tác có nút **⬇️ Tải ảnh gói FE Credit / Home Credit…** ở cuối thẻ. Bấm là tải file PNG riêng của gói đó gồm sản phẩm, giá, đối tác, kỳ hạn, lãi suất, trả trước, tiền mỗi tháng, **khuyến mại đầy đủ**, **Thế Giới Di Động Topzone — 351 Nguyễn Hữu Thọ** và số điện thoại đang lưu, gửi khách/room ngay. Số trên thẻ, bảng so sánh, báo giá và ảnh luôn khớp nhau; gói nào web chưa trả chi tiết cho kỳ hạn đang chọn sẽ ghi rõ "ước tính".
- **Sửa số điện thoại:** trong thẻ **Báo giá gửi khách / room** có ô **Số điện thoại hiển thị khi gửi khách / tải về**, mặc định **0909936989**. Anh sửa số nào thì số đó tự **lưu mặc định trên trình duyệt của máy đang dùng**, lần sau mở tool tự hiện số đó, không phải nhập lại. Số đã sửa dùng cho **mọi mục**: ảnh tải ở mỗi gói, ảnh báo giá, sao chép báo giá gửi Zalo, sao chép hình và in thẻ. Muốn quay về số shop bấm **↺ Về 0909936989**. Lưu ý mỗi trình duyệt/máy lưu riêng một số (máy nhân viên nào sửa thì máy đó nhớ), xóa dữ liệu trình duyệt thì về 0909936989.
- **Chèn ảnh sản phẩm:** trong thẻ Báo giá có ô tick **Chèn ảnh sản phẩm vào ảnh báo giá / ảnh mỗi gói**, **mặc định không chèn**. Anh tick bật thì ảnh báo giá, sao chép hình, ảnh tải ở mỗi gói và bản xem trước/in đều có thêm ảnh sản phẩm, lấy từ dữ liệu đã quét của **topzone.vn / thegioididong.com / dienmayxanh.com**. Cần **đồng bộ 1 lần bằng bản mới** (07:30/15:00 hoặc bấm đồng bộ) để dữ liệu có ảnh sản phẩm; sản phẩm chưa có ảnh trong dữ liệu quét thì tool báo rõ và vẫn xuất ảnh bình thường, chỉ không có ảnh sản phẩm.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại để dùng nút tải ảnh/sửa số; riêng ảnh sản phẩm cần lần đồng bộ kế tiếp bằng bản mới mới có trong dữ liệu.

## Cập nhật 31/12/2026 19:37 — bỏ mã HTML thô lòi trong khuyến mại
Anh gửi ảnh báo giá Home Credit Samsung Galaxy S26 Ultra và hỏi "Cái gì thế này @@": dòng phiếu mua hàng thẻ nhớ lòi nguyên mã `<A href="https://www.thegioididong.com/tin-tuc/..." target=_blank>(Xem chi tiết tại đây)</EM></A></FONT>` vì web trả khuyến mại kèm thẻ link mà tool in nguyên văn.

- Bản này **làm sạch chữ khuyến mại ở mọi nơi**: chi tiết sản phẩm, báo giá sao chép gửi Zalo, xem trước/in thẻ, xuất hình, sao chép hình và ảnh tải ở mỗi gói đều bỏ hết thẻ HTML, link thô và dòng "(Xem chi tiết tại đây)" vô nghĩa trên ảnh; nội dung ưu đãi và số tiền giữ nguyên.
- **Không phải quét lại dữ liệu:** dữ liệu đã quét trên máy/GitHub hiển thị sạch ngay; lần đồng bộ sau dữ liệu mới cũng sạch từ nguồn.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần — xuất lại ảnh gói Home Credit sẽ không còn mã HTML nữa.

## Cập nhật 31/12/2026 19:40 — giao diện gọn, mục phụ ẩn mặc định
Anh dặn bỏ nút tải ảnh to tướng ở dưới mỗi gói, để nút tải nhỏ thôi;
ẩn khuyến mại, ẩn mẫu báo giá, ẩn danh sách mấy chục gói trả góp, bấm
hiện thì hiện; vào trang thấy ngay mục cần:

- **Nút tải ảnh mỗi gói nhỏ gọn:** cuối mỗi thẻ đối tác chỉ còn nút
  **⬇️ Tải ảnh** nhỏ ở góc phải, không còn nút to hết chiều ngang thẻ.
  Ảnh tải về giữ nguyên nội dung (khuyến mại đầy đủ, địa chỉ, số điện
  thoại đang lưu).
- **Khuyến mại ẩn mặc định:** chi tiết sản phẩm chỉ hiện dòng
  **🎁 Khuyến mại (N ưu đãi) — bấm để hiện**; bấm vào mới mở 3 ưu đãi
  nổi bật + "Xem thêm … khuyến mại khác". Báo giá/ảnh gửi khách vẫn
  đầy đủ khuyến mại như cũ.
- **Mẫu báo giá ẩn mặc định:** thẻ **Báo giá gửi khách / room** chỉ
  hiện dòng **👀 Hiện mẫu báo giá** và các nút sao chép/xuất hình/in
  dùng ngay; bấm hiện mới mở bản xem trước, ô sửa nội dung, sửa số
  điện thoại và chèn ảnh sản phẩm. In thẻ vẫn in được mẫu báo giá dù
  đang ẩn (tool tự mở khi in, in xong gấp lại như cũ).
- **Danh sách gói ẩn mặc định:** gói đại diện theo đối tác và tất cả
  mấy chục gói trả góp trên web nằm trong dòng **📦 Gói đại diện…
  — bấm để hiện**. Giá/ghi chú tại cửa hàng và thẻ thay đổi ở lần
  đồng bộ gần nhất cũng gấp lại tương tự.
- Vào trang thấy ngay: tìm sản phẩm → tên/giá sản phẩm → tùy chọn trả
  góp → thẻ gói từng đối tác + so sánh → nút gửi khách. Mục phụ nào
  đã bấm mở thì sửa giá vẫn giữ mở; chọn sản phẩm khác thì gấp lại
  gọn như ban đầu. `sw.js` tăng cache v11.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 20:11 — thu nhỏ lịch sử vừa xem / hay tra cứu
Anh gửi ảnh điện thoại: phần **Vừa xem** và **Hay tra cứu trên máy này**
chiếm nhiều chỗ (mỗi sản phẩm một nút to 2 dòng, 2 mục còn trùng nhau),
dặn "Cái lịch sử này thu nhỏ lại e":

- Lịch sử mặc định **gấp còn đúng 1 dòng** nhỏ
  **🕘 Lịch sử (vừa xem N • hay tra cứu M) — bấm để hiện** ngay dưới ô
  tìm sản phẩm; bấm vào mới mở danh sách, chọn sản phẩm xong tự gấp lại.
- Chip sản phẩm **nhỏ, 1 dòng** (chữ 13,5px), tên dài tự cắt gọn, vuốt
  ngang để xem tiếp; bỏ tiền tố "Điện thoại" cho ngắn (tên đầy đủ vẫn
  hiện khi giữ/chạm lâu vào chip).
- **Hay tra cứu không lặp lại** sản phẩm đã có ở Vừa xem nữa.
- Chưa có lịch sử thì không hiện gì. `sw.js` tăng cache v12.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 20:30 — mở trang thấy ngay tùy chọn trả góp
Anh gửi ảnh thẻ sản phẩm Apple Watch SE 3 và nói "Anh thấy vẫn có mẫu
nè": vừa mở trang đã thấy thẻ chi tiết (data mẫu) chiếm màn hình đầu,
trong khi phần tùy chọn trả góp ở dưới lại không được đưa lên.

- **Bố cục mới:** tìm sản phẩm → **tùy chọn trả góp** (trả trước, giá,
  phí thu hộ, kỳ hạn, thẻ gói từng đối tác, so sánh) → thẻ chi tiết
  sản phẩm → báo giá gửi khách. Vừa mở trang là thấy ngay mục cần
  dùng; chọn sản phẩm xong trang tự cuộn tới phần tùy chọn.
- **Thẻ chi tiết thu gọn và đưa xuống dưới:** chỉ còn **tên + giá** và
  1 dòng **ℹ️ Thông tin thêm — bấm để hiện**. Bấm vào mới thấy nguồn,
  số màu/biến thể đã gộp, khuyến mại, đối tác trả góp, trả trước tối
  thiểu, tồn kho, giá/ghi chú tại cửa hàng và link xem nguồn. Dòng
  tóm tắt vẫn báo số ưu đãi (vd "🎁 1 ưu đãi") để anh biết mà không
  cần mở.
- Đầu phần tùy chọn có 1 dòng nhỏ ghi sản phẩm đang tính kèm giá, để
  không nhầm máy khi chỉnh trả trước/kỳ hạn.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần. Không phải quét lại dữ liệu.

## Cập nhật 31/12/2026 20:37–20:39 — đủ bản bộ nhớ, đầy đủ chi tiết mỗi ngày
Anh thấy Samsung Galaxy A57 trên web có 3 bản 8GB/128GB, 8GB/256GB,
12GB/256GB mà tool chỉ hiện 1 bản, và nhấn mạnh hàng ngày lấy data
phải đầy đủ chi tiết:

- **Nguyên nhân:** lần quét trước khâu lấy biến thể của mẫu này bị
  rỗng nên tool chỉ giữ 1 bản đại diện; các mẫu khác như A56, S26
  Ultra vẫn đủ mọi bản bộ nhớ.
- **Đã sửa khâu đồng bộ:** thử đủ cách lấy biến thể và thử lại khi
  thiếu, lần theo bản bộ nhớ khác, không bỏ sót dòng nào danh mục đã
  liệt kê, quét danh mục tới hết trang, gói trả góp lỗi/rỗng thử lại
  bằng biến thể khác. Giá, khuyến mại, gói tươi, ảnh sản phẩm lấy
  cùng lúc như cũ.
- **Kiểm tra đầy đủ mỗi lần đồng bộ 07:30/15:00:** log và file
  `kiem-tra-du-lieu.md` ghi rõ tổng biến thể, số có giá/khuyến mại/
  gói/ảnh theo từng web và ví dụ còn thiếu. Nếu bản quét mới hụt hẳn
  so với bản đang dùng, tool **giữ nguyên dữ liệu cũ** cho nhân viên
  và tự thử lại sau 15 phút, không ghi đè bằng dữ liệu thiếu.
- **Hiển thị:** trong tùy chọn trả góp có hàng **Phiên bản bộ nhớ**
  liệt kê đủ các bản kèm giá, bấm là chuyển bản; tìm kiếm mỗi bản
  một dòng đại diện.

**Anh cập nhật:** giải nén zip, chép đè vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi **bấm đúp `chay-dong-bo.bat` đồng bộ lại 1 lần**
(hoặc chờ lịch 07:30/15:00) để lấy đủ bản bộ nhớ còn thiếu, xong bấm
đúp **`day-len-github.bat`** đẩy lên GitHub. Chờ khoảng 1 phút, mở
https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần
— tìm Samsung A57 sẽ thấy đủ 3 bản bộ nhớ.

## Cập nhật 01/01/2027 00:30 — ẩn nút đồng bộ trên web
Anh gửi ảnh nút **Đồng bộ dữ liệu** kèm dòng giải thích dài trên trang
web và nói: "Nếu không đồng bộ được thì ẩn hoặc bỏ đi cho đỡ tốn
không gian hiển thị".

- Trên **web/GitHub Pages** (và khi mở trực tiếp file) nút đồng bộ và
  dòng giải thích **ẩn hẳn**, đầu trang gọn lại, vào là thấy ngay tìm
  sản phẩm và tùy chọn trả góp. Dòng giờ cập nhật dữ liệu và cảnh báo
  dữ liệu cũ vẫn hiện như cũ.
- Nút chỉ hiện khi mở tool qua **máy chủ trên máy shop**
  (`chay-may-chu.bat` → 127.0.0.1:8765), nơi bấm là đồng bộ thật.
  Dữ liệu mới vẫn do máy shop đồng bộ 07:30/15:00 rồi tự đẩy lên web,
  nhân viên tải lại trang là thấy bản mới.

**Cập nhật kiểu chép đè:** zip không chứa `data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào thư mục cũ `D:\Tool Trả Góp`, chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy bản mới lên GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và bấm **Ctrl+F5** một lần — nút đồng bộ sẽ biến mất khỏi trang web. Riêng thay đổi này không phải quét lại dữ liệu (nếu chưa đồng bộ lại theo bản 20:37 để lấy đủ bản bộ nhớ A57 thì vẫn làm bước đó như hướng dẫn ở trên).

## Cập nhật trải nghiệm điện thoại (01/01/2027)
Nhân viên dùng điện thoại là chủ yếu: đầu trang gọn hơn, nút đủ to
để chạm, tìm kiếm có nút ✕ xóa chữ, nút trả trước nhanh
0/10/20/30/50%, phiên bản/kỳ hạn vuốt ngang, thanh cố định dưới màn
hình (Sao chép báo giá / Xuất hình ảnh / Chia sẻ ảnh) và nút Chia sẻ
ảnh gửi thẳng Zalo/room từ điện thoại. Có icon để thêm tool vào màn
hình chính như ứng dụng.

**Cập nhật kiểu chép đè:** zip không chứa
`data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào
`D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp
**`day-len-github.bat`** đẩy lên GitHub. Chờ khoảng 1 phút, mở
https://lebangdinh.github.io/tinhtracham/ trên điện thoại và tải lại
trang một lần. Không phải quét lại dữ liệu.


## Cập nhật 01/01/2027 08:03 — trình bày gói và ảnh báo giá dễ chốt hơn
Anh gửi ảnh tham khảo và dặn chỉ học tập ý hay, không bê nguyên sang
tool. Bản này tự thiết kế lại theo tool mình:

- Trên lưới thẻ gói có dải **⭐ Dễ chốt nhất**: tiền mỗi tháng thấp
  nhất, đối tác, trả trước, kỳ hạn và lãi suất nhìn một dòng là rõ.
- Thẻ gói tiền mỗi tháng thấp nhất tự lên đầu, có viền xanh và nhãn
  riêng; tiền mỗi tháng nằm trong khung nổi bật, các số còn lại gọn
  hơn nhưng vẫn đủ trả trước chính xác, tổng tiền, phí và chênh lệch.
- Bảng so sánh thêm cột **Chênh lệch**, tiền mỗi tháng nổi bật hơn.
- Ảnh báo giá/ảnh mỗi gói: giá và tiền mỗi tháng nổi bật, khuyến mại
  từng dòng dấu ✓ dễ quét, cuối ảnh có thẻ liên hệ cửa hàng/địa chỉ/
  số điện thoại rõ ràng. Khuyến mại đầy đủ, sửa nội dung, sửa/lưu số
  điện thoại và chèn ảnh sản phẩm tùy chọn vẫn như cũ.

**Cập nhật kiểu chép đè:** zip không chứa
`data.json`/`data.js`/`data-web.json`. Giải nén, chép đè vào
`D:\Tool Trả Góp`, chọn Replace, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp
**`day-len-github.bat`** đẩy lên GitHub. Chờ khoảng 1 phút, mở
https://lebangdinh.github.io/tinhtracham/ trên điện thoại và tải lại
trang một lần. Không phải quét lại dữ liệu.


## Cập nhật 01/01/2027 08:41 — đồng bộ 1 lần/ngày lúc 07:30
Anh dặn cài lại lịch đồng bộ **1 ngày 1 lần thôi** vì mỗi lần quét đầy
đủ biến thể và lấy gói tươi cho toàn bộ sản phẩm khá lâu.

- Lịch mới chỉ chạy **07:30 mỗi ngày**, không còn lần 15:00. Quét xong
  máy vẫn tự đẩy dữ liệu mới lên GitHub như cũ.
- **Anh cần làm 1 lần:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
  **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
  `device-id.txt`, rồi bấm đúp **`cai-lich-dong-bo.bat`**. File cài tự
  xóa lịch cũ 07:30 + 15:00 và tạo lịch mới chỉ 07:30; thấy dòng
  “Cai lich thanh cong: dong bo 1 lan/ngay luc 07:30” là xong.
- Nếu cài sau 07:30, lịch bắt đầu từ 07:30 ngày hôm sau để không tự
  quét ngay lúc vừa cài. Máy tắt đúng 07:30 thì khi mở máy và đăng
  nhập Windows, lịch tự chạy bù; máy sleep thì lịch đánh thức máy.
  Lỗi/mất mạng vẫn tự thử lại tối đa 2 lần, cách nhau 15 phút.
- Cảnh báo dữ liệu cũ trên tool nay chỉ theo mốc 07:30. Muốn cập nhật
  thêm trong ngày, anh vẫn bấm đồng bộ tay bằng `chay-dong-bo.bat`
  hoặc nút Đồng bộ qua `chay-may-chu.bat` như cũ.
- Các mục lịch sử phía trên ghi 07:30/15:00 là cách chạy cũ trước
  01/01/2027 08:41, không còn áp dụng sau khi cài lại lịch này.

**Cập nhật kiểu chép đè:** zip không chứa
`data.json`/`data.js`/`data-web.json`. Riêng thay đổi lịch không phải
quét lại dữ liệu; sau khi cài lại lịch, bấm đúp
**`day-len-github.bat`** nếu muốn đưa ngay giao diện/cảnh báo dữ liệu
cũ theo mốc 07:30 lên web.


## Cập nhật 01/01/2027 — biến thể cùng họ dùng chung chương trình gói
Anh hỏi các biến thể có cùng gói trả góp, chỉ khác giá không. Kiểm tra
logic/dữ liệu cho thấy **không phải lúc nào cũng giống hệt**: biến thể
có thể khác chương trình bán (`saleProgramId`), và kỳ hạn/% trả trước
có thể thay đổi theo mức giá. Vì vậy bản này tối ưu an toàn:

- Gom biến thể theo họ (cùng mẫu gốc, gồm các bản bộ nhớ/màu) và cùng
  chương trình bán. Mỗi mức giá vẫn được kiểm tra tươi chương trình
  gói đang chạy hôm đó.
- Nếu chương trình giống hệt biến thể đại diện, tool dùng chung bộ gói
  tươi và tính lại tiền trả trước/tiền tháng theo giá của biến thể,
  không lấy lại lưới kỳ hạn x % trả trước (phần tốn thời gian nhất).
- Nếu chương trình khác theo giá, tool lấy gói riêng cho mức giá đó,
  không suy đoán. Gói vẫn lấy tươi mỗi ngày lúc 07:30, không dùng gói
  của ngày trước.
- Cuối lần đồng bộ, màn hình ghi rõ số lần lấy lưới đầy đủ, số mức giá
  dùng chung chương trình và số mức giá phải lấy riêng.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa dữ liệu. Lần đồng bộ đang chạy dở cứ để chạy
xong; từ lần đồng bộ sau bản tối ưu mới áp dụng. Không cần cài lại
lịch 07:30 chỉ vì thay đổi này.


## Cập nhật 01/01/2027 10:48 — tạm bỏ mảng Điện Máy Xanh
Anh dặn tạm bỏ Điện Máy Xanh khỏi tool để đồng bộ nhanh hơn. Từ bản
này tool chỉ còn **TopZone + Thế Giới Di Động**:

- Đồng bộ 07:30 mỗi ngày (và đồng bộ tay) không quét tivi, tủ lạnh,
  máy giặt, máy lạnh, máy sấy, máy lọc nước, máy nước nóng, tủ đông,
  robot hút bụi của Điện Máy Xanh nữa. Giá, khuyến mại, tồn kho Đà
  Nẵng và gói trả góp tươi của TopZone/Thế Giới Di Động vẫn lấy đầy
  đủ như cũ, không suy đoán.
- Dữ liệu cũ còn Điện Máy Xanh cũng không hiện/tìm thấy trên tool,
  kể cả lịch sử vừa xem/hay tra cứu trên trình duyệt. Đầu trang ghi
  rõ Điện Máy Xanh đang tạm bỏ.
- Đây là **tạm bỏ**, không xóa cấu hình: sau này anh muốn bật lại
  Điện Máy Xanh thì nhắn em, em gửi gói chép đè bật lại rồi đồng bộ
  một lần là có dữ liệu DMX trở lại.
- Các mục lịch sử phía trên nhắc Điện Máy Xanh/3 web là cách chạy cũ
  trước 01/01/2027 10:48.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy lên GitHub.
Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và
tải lại trang một lần là Điện Máy Xanh ẩn ngay, không phải chờ quét
lại. Lần đồng bộ 07:30 tiếp theo máy chỉ quét TopZone + Thế Giới Di
Động nên nhanh hơn. Không cần cài lại lịch 07:30.


## Cập nhật 01/01/2027 11:06 — tên mới Tính Trả Chậm ICT, nguồn 2 web
Anh dặn bỏ `dienmayxanh.com` khỏi dòng nguồn ở đầu trang và sửa tên
hiển thị thành **Tính Trả Chậm ICT**:

- Đầu trang hiện **Tính Trả Chậm ICT**, dòng Nguồn chỉ còn
  **topzone.vn • thegioididong.com**, kể cả khi dữ liệu cũ còn ghi
  Điện Máy Xanh. Tên trên tab trình duyệt và khi thêm vào màn hình
  chính điện thoại cũng đổi theo (icon cũ trên màn hình chính có thể
  cần xóa, thêm lại mới thấy tên mới).
- Chỉ đổi tên hiển thị: thư mục `D:\Tool Trả Góp`, lịch đồng bộ
  07:30 và địa chỉ web giữ nguyên, không phải cài lại lịch hay đồng
  bộ lại chỉ vì thay đổi này.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy lên GitHub.
Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/ và
tải lại trang một lần là thấy tên mới.


## Cập nhật 01/01/2027 11:09 — chỉ giữ sản phẩm có gói trả góp
Anh hỏi có cách nào cho tool chỉ lấy data những sản phẩm có gói
trả góp không:

- Có, và em đã làm theo cách an toàn: máy vẫn kiểm tra tươi gói
  cho toàn bộ sản phẩm chính như cũ để không sót gói, kiểm tra
  xong mới bỏ sản phẩm không có gói khỏi dữ liệu. Em không lọc
  trước theo nhãn trả chậm 0% vì sản phẩm không có nhãn vẫn có
  thể có gói lãi thường, lọc trước sẽ sót.
- Nhân viên tìm kiếm sẽ chỉ thấy sản phẩm bán trả góp được, dữ
  liệu nhẹ và tải nhanh hơn. Thời gian đồng bộ không giảm nhờ
  bước lọc này vì vẫn phải kiểm tra từng sản phẩm mới biết có
  gói hay không; phần chậm vẫn là kiểm tra gói chi tiết.
- Dữ liệu cũ còn sản phẩm không gói cũng ẩn ngay khi đẩy bản
  mới, không phải chờ quét lại. Nếu web lỗi làm số sản phẩm có
  gói hụt hẳn, tool giữ dữ liệu cũ cho nhân viên dùng và lịch tự
  thử lại, không ghi bản thiếu.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy lên
GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/
và tải lại trang một lần là chỉ còn sản phẩm có gói trả góp.
Không cần cài lại lịch 07:30.


## Cập nhật 01/01/2027 11:13 — chỉ giữ gói 0% lãi suất
Anh chốt bỏ các sản phẩm có lãi, chỉ lấy sản phẩm có gói 0% lãi
suất:

- Máy vẫn kiểm tra tươi gói cho toàn bộ sản phẩm chính để biết
  gói nào thật sự 0%, kiểm tra xong mới bỏ gói có lãi và sản
  phẩm không còn gói 0% khỏi dữ liệu. Gói thiếu lãi suất không
  được coi là 0%. Nhân viên tìm kiếm, xem thẻ gói, so sánh và
  gửi báo giá/ảnh cho khách sẽ chỉ thấy gói 0% thật; kỳ hạn chưa
  có gói 0% thì tool báo rõ, không ước tính gói.
- Dữ liệu cũ còn gói có lãi cũng ẩn ngay khi đẩy bản mới, không
  phải chờ quét lại. Thời gian đồng bộ không giảm nhờ bước lọc
  này vì vẫn phải kiểm tra từng sản phẩm; dữ liệu nhẹ và tải
  nhanh hơn. Nếu web lỗi làm số sản phẩm có gói 0% hụt hẳn,
  tool giữ dữ liệu cũ cho nhân viên dùng và lịch tự thử lại.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy lên
GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/
và tải lại trang một lần là chỉ còn sản phẩm có gói 0% lãi suất.
Không cần cài lại lịch 07:30.


## Cập nhật 01/01/2027 11:29 — Thông tin thêm hiện tất cả
Bấm "Thông tin thêm" ở thẻ sản phẩm là hiện tất cả trong mục đó
luôn: khuyến mại đầy đủ, gói 0% đại diện và tất cả gói 0%, tồn
kho, giá/ghi chú tại cửa hàng, không phải bấm mở thêm từng mục con.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`, rồi bấm đúp **`day-len-github.bat`** đẩy lên
GitHub. Chờ khoảng 1 phút, mở https://lebangdinh.github.io/tinhtracham/
và tải lại trang một lần. Không cần đồng bộ lại hay cài lại lịch
07:30.

## Cập nhật 01/01/2027 11:53 — chạy song song kiểm tra gói
Anh hỏi cho nhiều agent cùng chạy chia việc, ví dụ 10 agent. Bản
mới cho 10 họ sản phẩm kiểm tra gói cùng lúc trên máy shop, lưới
kỳ hạn x % của từng sản phẩm chạy thêm tối đa 3 luồng con, nhưng
tổng lượt gọi đang bay bị chặn ở 16 và có giãn nhịp/nghỉ khi web
báo quá tải (429/503) để tránh bị chặn. Màn hình báo tiến độ theo
sản phẩm xong trước nên không còn trông như đứng im. Vẫn kiểm tra
tươi giá/gói 0% từng mức giá như cũ, không dùng lại gói cũ.

**Anh cập nhật:** chép đè gói mới vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`. Lần đồng bộ đang chạy dở cứ để chạy xong hoặc
tắt rồi chạy lại bằng `chay-dong-bo.bat` để dùng bản song song;
không cần cài lại lịch 07:30. Quét xong máy tự đẩy GitHub như cũ
(nếu đã bật), hoặc anh bấm `day-len-github.bat`.

## Cập nhật 01/01/2027 16:30 — chống đồng bộ đứng lâu, có checkpoint
Lần chạy 11:45-16:28 mới 254/5.835 sản phẩm nên bản này sửa khâu
kiểm tra gói: chạy song song thích ứng (bắt đầu 6 lượt gọi giỏ
cùng lúc, web khỏe tăng tới 12, web báo quá tải tự giảm mức song
song và nghỉ có trần, không cộng dồn thời gian nghỉ), timeout
ngắn hơn, nhớ cách gọi lưới gói đã thành công theo từng web, và
báo tiến độ mỗi 30 giây (đã xong bao nhiêu mức giá/sản phẩm, tốc
độ, thời gian dự kiến còn lại, số lượt gọi lỗi/quá tải, sản phẩm
chạy lâu nhất). Họ nào lấy gói xong được ghi vào file
`dong-bo-checkpoint.jsonl`: tắt giữa chừng rồi chạy lại trong
cùng ngày máy tiếp tục phần còn lại, không mất phần đã chạy; sang
ngày mới máy tự lấy gói tươi từ đầu. Vẫn chỉ giữ sản phẩm/gói 0%
lãi suất, giá và gói kiểm tra tươi như cũ.
Anh chép đè zip vào `D:\Tool Trả Góp`, chọn **Replace**, không xóa
`data.json`/`data.js`/`data-web.json`/`device-id.txt`, rồi bấm đúp
`chay-dong-bo.bat`. Xem các dòng tiến độ hiện mỗi 30 giây: nếu số
mức giá/phút thấp kèm nhiều "quá tải/timeout" là web đang chậm/
giới hạn, máy sẽ tự giảm tốc độ gọi và chạy tiếp, anh cứ để máy
chạy nền; cần tắt thì tắt, chạy lại cùng ngày sẽ tiếp tục từ
checkpoint. Không cần cài lại lịch 07:30.


## Cập nhật 01/01/2027 17:03 — đồng bộ thứ 2 và thứ 6, hoặc chạy tay
Anh chốt đổi lịch vì mỗi lần đồng bộ chạy lâu: **chỉ tự đồng bộ
thứ 2 và thứ 6 hàng tuần lúc 07:30**, các ngày khác không tự
chạy. Muốn cập nhật ngay bất kỳ lúc nào thì bấm đúp
**`chay-dong-bo.bat`** chạy tay như cũ, quét xong máy tự đẩy
GitHub nếu đã bật.

**Anh cập nhật (làm 1 lần):** chép đè zip vào `D:\Tool Trả Góp`,
chọn **Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`. Chép đè xong **bấm đúp `cai-lich-dong-bo.bat`**
để cài lại lịch — bước này bắt buộc, vì lịch cũ 1 lần/ngày nằm
trong Windows, chép đè file không tự đổi được. Thấy dòng
“Cai lich thanh cong: dong bo thu 2 va thu 6 hang tuan luc
07:30” và dòng **Next Run Time** là thứ 2 hoặc thứ 6 tới lúc
07:30 là xong; file cài tự xóa lịch hằng ngày cũ để không chạy
trùng. Sau đó bấm đúp **`day-len-github.bat`** đẩy bản mới lên
web. Không cần đồng bộ lại chỉ vì đổi lịch.

- Máy tắt đúng 07:30 thứ 2/thứ 6: mở máy và đăng nhập Windows
  xong máy tự chạy bù. Máy đang ngủ (sleep) lịch sẽ đánh thức.
  Lần chạy trước chưa xong thì không chạy chồng; lỗi tự thử lại
  tối đa 2 lần, cách nhau 15 phút; nhật ký ở `dong-bo.log`.
- Cảnh báo dữ liệu cũ trên tool nay chỉ tính theo mốc thứ 2/thứ 6
  07:30: dữ liệu đồng bộ thứ 6 dùng suốt cuối tuần không bị báo
  cũ oan, chỉ khi qua mốc thứ 2/thứ 6 tiếp theo mà chưa có dữ
  liệu mới tool mới nhắc kiểm tra máy shop. Chạy tay ngày bất kỳ
  cũng hết cảnh báo.
- Lưu ý: giữa hai lần đồng bộ giá/gói có thể thay đổi mà tool
  chưa cập nhật (thứ 2 -> thứ 6 cách 4 ngày). Đầu trang luôn hiện
  thời gian cập nhật; hôm nào có chương trình mới quan trọng anh
  bấm `chay-dong-bo.bat` chạy tay bổ sung.

## Cập nhật 01/01/2027 17:08 — giữ máy luôn thức khi đồng bộ
Anh dặn cho cái tool bấm vào cho máy luôn thức, để máy không dùng
thì tự tắt màn hình/ngủ làm dừng đồng bộ:

- **Bấm tay:** bấm đúp **`giu-may-luon-thuc.bat`** trong thư mục
  tool là máy không tự ngủ, không tự tắt màn hình nữa. Cứ để cửa
  sổ đó mở trong lúc đồng bộ; xong bấm **Enter** trong cửa sổ đó
  (hoặc đóng cửa sổ) là máy trở lại bình thường. Muốn bấm nhanh
  ngoài màn hình chính: chuột phải file -> **Send to -> Desktop
  (create shortcut)**.
- **Tự động:** từ bản này anh không phải nhớ bấm thêm nữa —
  `chay-dong-bo.bat` (đồng bộ tay), lịch thứ 2 + thứ 6
  (`dong-bo-tu-dong.bat`) và nút Đồng bộ trên trang qua
  `chay-may-chu.bat` đều **tự bật giữ thức trong lúc đồng bộ,
  đồng bộ xong tự tắt** (tối đa 12 giờ rồi tự tắt để không quên).
  Màn hình đồng bộ tay sẽ hiện dòng "Da bat giu may thuc trong luc
  dong bo"; nhật ký `dong-bo.log` cũng ghi dòng tương tự.
- Giữ thức không đổi cài đặt nguồn của máy và không cần quyền
  admin. Nó chỉ chống máy **tự** ngủ/tắt màn hình vì không dùng;
  anh tự bấm Sleep/Lock, gập máy, máy hết pin hoặc chính sách
  quản trị ép ngủ thì đồng bộ vẫn dừng — lúc đó chạy lại, máy sẽ
  tiếp tục từ checkpoint trong cùng ngày như bản 16:30.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`. Không cần cài lại lịch, không cần đồng bộ lại chỉ
vì thay đổi này.

## Cập nhật 01/01/2027 17:04 — lấy dữ liệu nhanh hơn
Anh dặn kiểm tra cách lấy data nhanh hơn vì từ sáng chưa lần nào
chạy đủ 100%. Lịch giữ nguyên **thứ 2 và thứ 6 lúc 07:30, hoặc
chạy tay** bằng `chay-dong-bo.bat`.

Bản này giảm lượt gọi thừa và thời gian chờ mà vẫn kiểm tra tươi
giá/gói 0% từng mức giá:

- Máy dùng lại kết nối HTTPS và nén gzip thay vì mở kết nối mới
  cho từng lượt trong hơn trăm nghìn lượt gọi gói.
- TopZone và Thế Giới Di Động có bộ giới hạn tốc độ riêng: web
  nào quá tải thì web đó tự giảm tốc/nghỉ, web còn lại vẫn chạy.
- Các danh mục quét song song có giới hạn; model biến thể đã lấy
  đủ không bị gọi trùng trong cùng lần đồng bộ.
- Nhiều sản phẩm cùng chương trình bán, cùng điều khoản gói tươi,
  cùng giá và cùng kỳ hạn/% trả trước thì dùng chung một lượt lấy
  lưới kỳ hạn x % trong lần đồng bộ đó. Khác chương trình/giá/
  điều khoản thì vẫn lấy riêng, không suy đoán.
- Sản phẩm web xác nhận không có chương trình trả góp sẽ không
  bị kiểm tra/thử lại vô ích; sản phẩm lỗi hoặc rỗng chưa chắc
  chắn vẫn được thử lại như cũ.
- Tắt giữa chừng rồi chạy lại cùng ngày vẫn tiếp tục từ
  checkpoint; sang ngày mới máy lấy gói tươi từ đầu.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`. Nếu chưa cài lịch thứ 2 + thứ 6 thì bấm đúp
**`cai-lich-dong-bo.bat`** một lần. Muốn đồng bộ ngay thì bấm đúp
**`chay-dong-bo.bat`** và xem dòng tiến độ hiện mỗi 30 giây: số
mức giá/phút và thời gian dự kiến còn lại là tốc độ thật; nếu
nhiều "quá tải/timeout" thì web đang chậm/giới hạn, máy sẽ tự
giảm tốc độ gọi và chạy tiếp, anh cứ để máy chạy nền. Em chưa hứa
nhanh hơn bao nhiêu phần trăm vì chưa đo trên máy shop; anh gửi
em ảnh vài dòng tiến độ đầu tiên là em nhìn số liệu thật giúp anh.

## Cập nhật 01/01/2027 17:41 — đồng bộ nhanh hơn, tiến độ nhảy số sớm hơn

Bấm vào 1 sản phẩm trên web nhanh vì web chỉ kiểm tra 1 sản phẩm;
đồng bộ kiểm tra tươi hàng nghìn mức giá nên lâu hơn là đúng bản
chất. Bản này sửa ba điểm nghẽn: xen kẽ họ TopZone/Thế Giới Di
Động để hai web cùng chạy (trước đây luồng đầu toàn TopZone),
bộ giới hạn không còn kẹt ở song song 2 sau timeout, và một tổ
hợp kỳ hạn/% lỗi chỉ thử lại đúng tổ hợp đó thay vì lấy lại cả
họ. Tiến độ/checkpoint cập nhật ngay khi từng mức giá xong.

Anh chép đè zip vào `D:\Tool Trả Góp`, chọn **Replace**, không xóa
dữ liệu/checkpoint, rồi bấm đúp `chay-dong-bo.bat` chạy lại — chạy
cùng ngày máy tiếp tục từ checkpoint hôm nay. Không cần cài lại
lịch thứ 2 + thứ 6 07:30. Anh xem vài dòng tiến độ đầu tiên và gửi
em ảnh: mức giá/phút, thời gian dự kiến, quá tải/timeout và song
song tz/tgdd cho biết tốc độ thật.

## Cập nhật 01/01/2027 20:39 — sửa lỗi đồng bộ xong mà dữ liệu không lên

Lần đồng bộ 20:21 quét đủ 5.822 biến thể nhưng số sản phẩm có
gói 0% giảm từ 3.523 xuống 1.796 (qua tháng nhiều chương trình
0% bị tắt thật), chốt an toàn cũ hiểu nhầm là quét hụt nên không
ghi dữ liệu mới, trang web vẫn hiện dữ liệu 31/12/2026 18:11.

Bản này sửa chốt an toàn: máy xét chất lượng bản quét (quét đủ
danh mục hai web, đủ giá/ảnh, ít lỗi gói) thay vì chỉ đếm số gói
0%. Quét đủ mà gói 0% giảm thì vẫn ghi dữ liệu mới và ghi rõ lý
do trong `kiem-tra-du-lieu.md`. Chỉ khi quét lỗi/hụt nghiêm
trọng (mất một web, danh mục hụt hẳn, lỗi gói hàng loạt, gói 0%
sụt trên 80%...) máy mới giữ dữ liệu cũ và tự thử lại như trước.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`/`dong-bo-checkpoint.jsonl`, rồi bấm đúp
**`chay-dong-bo.bat`** chạy lại. Chạy cùng ngày máy tiếp tục từ
checkpoint hôm nay nên nhanh hơn chạy từ đầu; xong máy tự ghi dữ
liệu mới và tự đẩy GitHub, cửa sổ dừng ở cuối để anh xem/chụp.
Không cần cài lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:12 — chèn ảnh sản phẩm mặc định tích sẵn

Mục **Chèn ảnh sản phẩm vào ảnh báo giá / ảnh mỗi gói** trong thẻ
Báo giá nay **mặc định tích sẵn**, không còn mặc định không chèn.
Anh/chị vẫn bỏ tích được nếu không muốn chèn ảnh; lựa chọn đó được
lưu trên trình duyệt của máy đang dùng nên lần mở sau tool giữ
nguyên. Máy/trình duyệt chưa từng chọn thì tự tích sẵn.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`/`dong-bo-checkpoint.jsonl`, rồi bấm đúp
**`day-len-github.bat`** để đẩy bản mới lên GitHub. Chỉ đổi mặc định
giao diện nên không cần chạy đồng bộ lại dữ liệu và không cần cài
lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:14 — Tải ảnh ở thẻ đối tác có 2 tùy chọn

Bấm **⬇️ Tải ảnh** ở thẻ đối tác (vd HOME CREDIT) nay hiện bảng
chọn 2 kiểu ảnh, nút to dễ bấm trên điện thoại:

1. **Ảnh báo giá như hiện tại** — đầy đủ sản phẩm, giá, khuyến mại,
   địa chỉ, số điện thoại, chèn ảnh sản phẩm nếu đang tích (mặc
   định tích sẵn).
2. **Ảnh y hệt thẻ đối tác đang hiển thị** — đúng thẻ gói đang xem
   trên web, chèn thêm số điện thoại liên hệ (số đang cài trong
   tool, mặc định 0909936989) ở cuối thẻ, không che nội dung.
   Ảnh này không có tên sản phẩm/khuyến mại/ảnh sản phẩm như thẻ
   trên web; cần đầy đủ thì chọn kiểu 1.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`/`dong-bo-checkpoint.jsonl`. Chưa chạy lại đồng bộ
sau bản sửa 20:39 thì bấm đúp **`chay-dong-bo.bat`**; đã đồng bộ
xong rồi thì chỉ cần bấm đúp **`day-len-github.bat`** để đẩy bản
mới lên GitHub. Không cần cài lại lịch thứ 2 + thứ 6 07:30.


## Cập nhật 01/01/2027 21:40 — sản phẩm giá trả chậm khác giá hiển thị

Anh báo OPPO Find X10 Pro Max 16GB/512GB có gói 0% trên web mà
không thấy trong tool. Mẫu này giá hiển thị/khuyến mại
46.900.000đ, nhưng web không áp dụng giá đó cho trả chậm đặc biệt;
gói 0% tính trên giá trả chậm 49.900.000đ. Tool cũ kiểm gói theo
giá hiển thị nên loại nhầm toàn bộ gói và sản phẩm bị mất khỏi dữ
liệu.

Bản này giữ riêng **giá hiển thị** và **giá trả chậm 0%**: tìm
kiếm, chi tiết và báo giá hiện rõ cả hai giá khi khác nhau, tiền
trả trước/tiền mỗi tháng tính theo giá trả chậm đúng như web. Sản
phẩm tương tự (khuyến mại không áp dụng trả chậm) cũng được giữ
lại thay vì bị lọc mất.

**Anh cập nhật:** chép đè zip vào `D:\Tool Trả Góp`, chọn
**Replace**, không xóa `data.json`/`data.js`/`data-web.json`/
`device-id.txt`/`dong-bo-checkpoint.jsonl`, rồi bấm đúp
**`chay-dong-bo.bat`** chạy lại để lấy dữ liệu mới (chỉ bấm
`day-len-github.bat` thì chưa đủ vì sản phẩm chưa có trong dữ liệu
cũ). Đồng bộ xong máy tự đẩy GitHub; anh tìm lại "OPPO Find X10
Pro Max" trên trang live để kiểm tra. Không cần cài lại lịch thứ
2 + thứ 6 07:30.

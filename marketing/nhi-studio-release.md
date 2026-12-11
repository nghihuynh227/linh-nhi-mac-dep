# NHI STUDIO — checkpoint phát hành

Cập nhật 10/12/2026 (giờ Việt Nam).

- Production cũ: https://linh-nhi-mac-dep.onrender.com/ — main `f071cc0` đã được Render xác nhận live khi tiếp quản. Không xóa, không chuyển hướng hoặc ghi đè trước khi production mới vượt qua kiểm thử.
- Astra đã tạo `backup/pre-nhi-studio-20261210`, `nhi-studio-dev`, danh mục Showcase và hướng dẫn vận hành. Hai nhánh website trùng main khi bàn giao. Không tìm thấy bản NHI STUDIO chưa commit trong checkout được chia sẻ; không ghi đè các thay đổi cục bộ cũ.
- Release candidate: [nhi-studio-dev @ 7dc5111](https://github.com/nghihuynh227/linh-nhi-mac-dep/commit/7dc51116765a3c6c32177ed36c4183786c2ac30e). Bản build tĩnh tạo homepage, Shop, Lookbook, Saved, URL chi tiết theo danh mục, sitemap và canonical. Giữ đường dẫn bài viết/video cũ. Chưa thay main.
- Kiểm tra trước khi phát hành: `python3 -m unittest discover -s scripts`; `python3 scripts/sync_studio_catalog.py`; `NHI_STUDIO=1 RENDER_EXTERNAL_URL=https://nhistudio.onrender.com python3 build.py`. Render static publish path: `dist`. Không dùng thay đổi thanh toán để vượt giới hạn 0đ; xác minh workspace không có khả năng thu phụ phí trước khi mở production mới. Nếu Render cấp hostname khác, rebuild canonical và kiểm tra lại.
- Danh mục công bố: chưa có SKU đủ chuẩn. Kho Showcase đã có 138 bản ghi, không có link riêng đã được xác nhận hoàn chỉnh trong danh mục chuẩn. Link mở đúng sản phẩm không đủ chứng minh hoa hồng ghi về đúng Creator theo cơ chế được phép. Không gắn ảnh, clip, đánh giá hay giá cho SKU nếu chưa có nguồn chính xác và quyền công bố.
- Đồng bộ: khi ca Growth Ops xác minh SKU, dùng snapshot đầy đủ đã duyệt chỉ ở nơi riêng tư. Chạy `python3 scripts/sync_studio_catalog.py --reviewed-input PATH --write` trên nhánh storefront; chỉ commit `studio-catalog.json` đã lọc và tài nguyên có quyền dùng. Không commit snapshot/tài khoản/đơn hàng/hoa hồng. Script kiểm tra trùng, link, độ mới, quyền và trạng thái duyệt; không tự thu thập từ TikTok/RioHub.
- Đo lường: Search Console đo Google → web; xác minh hostname mới sau phát hành. TikTok Link Performance/Orders đo đơn/GMV và hoa hồng theo kỳ, không suy diễn từ lượt mở thử. Chưa có bộ thu lượt nhấp website được xác minh; không ghi 0 thay cho thiếu số liệu.
- Vận hành: 00/03h Market Intel, 06/09h Content Growth, 12/15/21h Growth Ops, 17h Growth KPI, giờ Việt Nam. Bốn Automation cũ đang bật khi đối chiếu; không tạo thêm, không thay KPI hay giờ. Ca hiện có đọc checkpoint trước khi dùng URL mới; chỉ một người/ca phụ trách deploy cùng lúc. Chỉ đưa khách đến URL production đã kiểm tra và cập nhật checkpoint sau khi test.

### Kết quả QA release candidate

- Chromium preview ở 390px và 1440px: homepage, ảnh hero, Shop, Saved và Lookbook; không lỗi tải nội bộ. Xác minh 20 URL trong sitemap cùng canonical đều trả HTTP 200 ở preview. Không đưa Shop rỗng hoặc Saved vào chỉ mục.
- 6 bài kiểm thử kiểm soát danh mục đạt. Hai SKU dữ liệu giả lập chỉ dùng trong kiểm thử cục bộ cho tìm kiếm tiếng Việt không dấu, lọc, lưu qua trang, đường dẫn chi tiết và CTA chính xác. Mạng đến TikTok được chặn trong test; không tính lượt mua, click hoặc traffic. Dữ liệu giả lập đã dọn, không đưa lên GitHub.
- Chưa deploy mới. Render connector nhận ra site cũ nhưng không có dữ liệu Billing; Cloud Browser đang ở trang đăng nhập Render. Không thay thanh toán, cấu hình hay điều khoản. Tiếp tục xác minh 0đ sau khi chủ tài khoản đăng nhập.

## 11/12/2026, giờ Việt Nam

- Render xác nhận commit `73c54489372781cb35952c94420f6e4ebef4fa31` live lúc 06:56. [Bản xem trước NHI STUDIO](https://linh-nhi-mac-dep.onrender.com/nhi-studio/) chạy trên dịch vụ hiện có, dùng noindex và nằm ngoài sitemap. Trang chủ và nội dung cũ tiếp tục hoạt động. Nhánh sao lưu đã kiểm tra.
- [Bài phối đồ Noel, Tết Dương lịch và Tết 2027](https://linh-nhi-mac-dep.onrender.com/phoi-do-le-tet/) đã xuất bản và có trong sitemap. Cloud Browser tải ảnh hero, mở bài lễ Tết và đi tới trang video váy nữ. Chưa đo được lượng khách, click, đơn và hoa hồng.
- Cả hai chế độ build đã qua kiểm tra canonical, sitemap và liên kết nội bộ. Sáu bài kiểm thử danh mục đã chạy lại. Bản mới có trang sản phẩm hỗ trợ chia sẻ, mở ảnh lớn và gợi ý sản phẩm liên quan. Chưa có SKU công khai đủ bằng chứng nguồn hoa hồng và quyền dùng ảnh.
- `nhistudio.onrender.com` chưa được cấp. Cần đăng nhập Render Dashboard để tạo Static Site riêng và kiểm tra hạn mức miễn phí. Bốn Automation hiện có vẫn bật, giữ báo cáo 17h giờ Việt Nam. Dùng bài lễ Tết công khai cho chiến dịch editorial sau khi xác minh quyền đăng; tránh phân phối URL preview.

## Production 11/12/2026, giờ Việt Nam

- [NHI STUDIO](https://nhistudio.onrender.com/) chạy trên Render Static Site trong workspace Hobby hiện có. Service `srv-dcdjvhd9fdbs739t4lh0`, deploy `dep-dcdjvhl9fdbs739t4md0`, nhánh `nhi-studio-dev`, build `NHI_STUDIO=1 python3 build.py`, thư mục `dist`. Nguồn Public Git Repository cần kiểm tra trạng thái và deploy thủ công sau khi cập nhật nhánh.
- Cloud Browser đã mở homepage, ảnh hero tải thành công, Lookbook có 16 phần tử video. Canonical và sitemap trỏ về hostname mới. [Bài phối đồ lễ Tết](https://nhistudio.onrender.com/phoi-do-le-tet/) và trang Shop mở được. Danh mục công khai vẫn có 0 SKU đủ điều kiện công bố. Lượt mở này là kiểm thử.
- Dùng hostname mới cho chiến dịch NHI STUDIO. Website cũ còn phục vụ nội dung, chưa áp dụng 301. Chưa có dữ liệu về chỉ mục Google, khách truy cập hoặc hoa hồng trên hostname mới.

# NHI STUDIO — Style Your Everyday

## Bàn giao ngày 10/12/2026 (giờ Việt Nam)

Đọc `marketing/state.json` và `marketing/showcase-products.json` trên nhánh `marketing-ops` trước khi thay đổi danh mục. Đối chiếu phiên bản production thực tế qua Render và kiểm tra canonical trước khi phân phối một URL. Một lần xuất bản hoặc cập nhật lịch là hoạt động vận hành. Doanh thu và lượt nhấp cần số liệu riêng từ nguồn tương ứng.

| Giờ Việt Nam | Ca phụ trách | Kết quả cần bàn giao |
| --- | --- | --- |
| 00h, 03h | Market Intel | 30–50 ID mới trong cả ngày, đã loại trùng, nguồn giá/tồn/đánh giá/quyền dùng ảnh, giả thuyết nhu cầu và danh sách đủ điều kiện |
| 06h, 09h | Content Growth | Bài hướng dẫn phối đồ hoặc nội dung phân phối đúng sản phẩm trên kênh chính chủ. Ghi vị trí công khai, URL, thời điểm và cách đo |
| 12h, 15h, 21h | Growth Ops | Xác minh Creator, điều kiện hoa hồng, cập nhật danh mục, thử đường dẫn và kiểm tra production. Gắn trạng thái pending nếu thiếu bằng chứng |
| 17h | Growth KPI | Đối soát traffic theo nguồn, outbound click, TikTok product click, đơn và hoa hồng. Ghi kỳ đo và độ phủ, bảo vệ số liệu riêng tư |

### Cơ hội sản phẩm theo mùa

Dân trí dẫn số liệu TikTok Shop ngày 26/11/2026 cho biết truy vấn “áo dài Tết 2027” đã xuất hiện. Ưu tiên nghiên cứu nhóm áo dài, đối chiếu SKU thật, giá và quyền affiliate. Từ khóa “váy đi tiệc Noel” và “phối cardigan đi chơi Tết Dương lịch” là ý tưởng thử nghiệm; cần số liệu nhu cầu trước khi xếp sản phẩm là trending.

- [Số liệu thị trường và thời điểm bắt đầu tìm kiếm](https://dantri.com.vn/kinh-doanh/thuong-mai-dien-tu-mua-tet-ao-dai-hoa-canh-ban-chay-20261126204052281.htm)
- [TikTok Việt Nam — Creator Search Insights](https://newsroom.tiktok.com/gioi-thieu-creator-search-insights?lang=vi-VN)
- [Google Search Central — Product snippets cho trang giới thiệu sản phẩm](https://developers.google.com/search/docs/appearance/structured-data/product-snippet)

### Công bố và đo lường

Chỉ bật nút mua khi có đủ bằng chứng link thuộc đúng Creator, đi đúng sản phẩm và điều kiện hoa hồng phù hợp. Kiểm tra quyền sử dụng từng ảnh trước khi hiển thị. Trang danh mục, giá và dữ liệu cấu trúc dựa trên dữ liệu hiện hành đã xác minh. Với nội dung phối đồ, chỉ gắn sản phẩm với video khi xác minh được đúng SKU. Đối chiếu lượt truy cập từ Google qua Search Console nếu đã có quyền. Đánh giá tỷ lệ chuyển đổi trong cùng khoảng thời gian và nguồn dữ liệu. Ghi “chưa đo được” khi dữ liệu chưa có.

Giữ ngân sách 0 đồng, dùng tài khoản hiện có, giữ phạm vi phê duyệt, không đăng nội dung sai sự thật, không mua thử, không xóa sản phẩm cũ. Không công khai cookie, token, thu nhập tài khoản, chi tiết đơn hàng hay dữ liệu người mua. Bốn Automation hiện có đã được cập nhật và đọc lại lịch; cần đối soát kết quả thực tế sau khi ca chạy.

### Checkpoint phát hành

Đọc [checkpoint NHI STUDIO](./nhi-studio-release.md) trước khi đổi đích chiến dịch, cập nhật danh mục hoặc deploy. Giữ cửa hàng cũ hoạt động cho đến khi production mới được kiểm tra; không quảng bá URL nhánh dev.

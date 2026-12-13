# NHI STUDIO · Bản nháp riêng tư

Chạy từ gốc nhánh kỹ thuật trên Linux với Python 3.10+, NumPy, Pillow, FFmpeg, ffprobe và DejaVu. Không dùng API trả phí. Dùng thư mục riêng ngoài Git, không dùng thư mục web. Lần đầu tạo hai bản đọc từ repo đã fetch.

```sh
git worktree add --detach ../source origin/nhi-studio-dev
git worktree add --detach ../market origin/marketing-ops
snapshot=$(find ../market/marketing -name 'nhi-market-priority-????-??-??.csv' | sort | tail -1)
python3 ops/campaign.py ../source "$snapshot" ../private-draft
python3 ops/release_gate.py ../private-draft/manifest.json
```

Mỗi lần chạy dùng thư mục đích mới. Thêm --rank-only để chỉ ghép dữ liệu. Ảnh chụp thị trường có thể cũ. Xác minh tồn, quyền gắn sản phẩm, hoa hồng và biến thể trực tiếp. Ưu tiên theo hạng đầu vào, xếp dòng trống cuối. Không suy ra tốc độ bán từ tổng lịch sử. Có thể tham khảo [Creative Center VN](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en?region=VN) khi chọn góc nội dung.

Chỉ mẫu váy 1732160116215482094 có kịch bản và nguồn khóa SHA-256. Không ghép clip đó với áo đứng đầu danh sách. Mã ra 2 kèm review.json nghĩa là còn thiếu bằng chứng. Bản nháp có ảnh bìa, caption trong manifest và nhạc tổng hợp. Khi chuyển máy, cập nhật video_path và so SHA-256 trước khi duyệt. Đối chiếu bằng chứng theo marketing-ops/marketing/skills/nhi-studio-operations/references/release.md. Không tự điền pass. Chỉ đăng qua kênh đã được cấp quyền sau duyệt, kiểm tra nhãn AI, quảng cáo, giỏ hàng đúng SKU và bài công khai. [Direct Post](https://developers.tiktok.com/doc/content-sharing-guidelines/) loại trừ tiện ích đăng nội bộ. [Upload](https://developers.tiktok.com/doc/content-posting-api-get-started-upload-content/) cần quyền ứng dụng và người dùng hoàn tất. [MCP](https://github.com/modelcontextprotocol/python-sdk) có thể gọi lệnh cục bộ nhưng không cấp quyền TikTok.

Workflow chỉ hiển thị 5 ID cần kiểm tra và báo lỗi nếu thiếu nguồn. Dựng từ xa chỉ qua dispatch ở repo private nếu còn hạn mức miễn phí. Artifact tồn tại một ngày, người có quyền đọc repo có thể tải. Ưu tiên chạy cục bộ. Không tự bật lịch mới.

## Đo chuyển đổi

Theo từng video lưu lượt nhấp sản phẩm và đơn từ báo cáo Affiliate cùng kỳ, loại lượt thử. [Video API](https://developers.tiktok.com/doc/tiktok-api-v2-video-object/) không cung cấp đủ các trường này. Tỷ lệ mua chỉ tính khi có lượt nhấp dương và đơn cùng nguồn phân bổ. Dữ liệu chưa có giữ null.

```sh
python3 ops/revenue/reconcile.py --riohub-json ../private/rows.json --since 2026-12-01T00:00:00+07:00 --until 2026-12-13T00:00:00+07:00
```

Chuẩn hóa theo đầu tệp reconcile.py. Không đưa dữ liệu thật vào Git. Tách hoa hồng dự kiến và đã quyết toán. Tính lại cả kỳ, không cộng chồng các lần chạy.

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

## Kích hoạt danh mục 11/12/2026

- [Shop production](https://nhistudio.onrender.com/cua-hang/) có 109 SKU Live có hàng hoặc còn ít hàng từ bản kiểm kê Creator ngày 10/12. SKU còn nguyên mã TikTok; giá có ngày kiểm tra và được ẩn sau 7 ngày nếu audit chưa cập nhật. 5 trang ưu tiên có hướng dẫn theo sản phẩm, 3 trang có thêm phân loại/lượt bán đã đối chiếu trên TikTok Shop. MIMI có điểm đánh giá và số lượng đánh giá hiển thị. Ảnh sản phẩm cần nguồn cấp quyền rõ ràng trước khi xuất bản.
- Render xác nhận commit `cbed485433253cf8420ac74568a41eeedd002a5a` live lúc 07:43 VN, deploy `dep-dcdke48u01pc73aovsa0`. Cloud Browser xác minh số lượng danh mục, tìm MIMI, lưu và mở lại, 5 trang chi tiết và URL CTA Showcase do chủ tài khoản cung cấp. Khi mở short link Showcase, trình duyệt báo `ERR_BLOCKED_BY_ADMINISTRATOR` ở bước đích. Chưa xác minh hành vi TikTok app trong phiên này.
- Chỉ dùng `Open TikTok Showcase` cho SKU chưa đủ bằng chứng. Hướng dẫn [Affiliate Links Guide](https://seller-vn.tiktok.com/university/essay?knowledge_id=1679024774448913) xác nhận màn hình preview hoa hồng trong luồng chia sẻ của Creator là bằng chứng phù hợp trước khi có giao dịch. Tách đích SKU, creator, điều kiện hoa hồng, tuyến quyết toán và hoa hồng thực nhận. Ảnh là điều kiện riêng cho việc công bố ảnh. SKU có link đủ bằng chứng có thể công bố dạng văn bản. Bảy test kiểm soát danh mục đã qua.
- Đã tạo miễn phí qua giao diện RioHub và mở đúng TikTok SKU DELIZ AL69 `1733457601077151497` và Bèo Béo V052 `1737418395297416335`. Lịch sử có hai link, mục kết nối có @linhnhi.2k04 là Creator mặc định và RioMCN đã onboarding từ trước. Trang trợ giúp nói hoa hồng affiliate tiêu chuẩn về TikTok. Developer API có trường chia sẻ với partner, cùng hạn mức khác nhau theo loại kết nối. Chưa xác minh tuyến quyết toán và tỷ lệ link riêng cho hai SKU trên. Chưa kích hoạt link riêng trên web. Bằng chứng và URL lưu trong showcase-products.json. API batch tạo nhiều Sub ID cho một SKU, không trực tiếp tạo nhiều SKU; trang Developer báo chưa có API key nên chưa chạy thử API batch. Không phát sinh phí và không thay đổi kết nối.
- [Bài lễ Tết trên website cũ](https://linh-nhi-mac-dep.onrender.com/phoi-do-le-tet/) đã có CTA công khai dẫn sang Shop NHI STUDIO. Đã mở bài và xác nhận đích. Không có 301. Theo [tài liệu Render](https://render.com/docs/redirects-rewrites), rule chỉ áp dụng khi đường dẫn không có tài nguyên tĩnh. Chuyển tên miền toàn bộ cần kiểm tra URL tương ứng và cách gỡ tài nguyên khỏi thư mục publish cũ mà vẫn giữ bản sao.
- Script `scripts/sync_showcase.py` đã chạy hai lần cho ra dữ liệu giống nhau. Bốn Automation hiện có đã đọc lại, đang bật và giữ 8 ca theo giờ VN, gồm 17h tổng hợp. Growth Ops lấy audit mới, chạy script, kiểm tra diff và triển khai commit khi dữ liệu thay đổi. Chưa quan sát một ca định kỳ hoàn tất triển khai sau thay đổi.
- Render metrics cho homepage và Shop trả chuỗi HTTP request rỗng. Render không xuất request logs cho Static Site. Website có nhãn đích CTA theo SKU để tích hợp với một nguồn đo hiện có, hiện chưa có số liệu outbound thực. Không ghi click kiểm thử, số đơn hoặc hoa hồng vào KPI.

## Cập nhật nút mua và thông tin dành cho khách 11/12/2026

- Commit `bea6dc164e98e8f1fb35ba41d20b80167790bfc4`, Render deploy `dep-dcdki07lot8c738q0sd0`. Cloud Browser đã thấy ba nút riêng trong [Shop](https://nhistudio.onrender.com/cua-hang/) và nút đúng link trong trang chi tiết DELIZ. Ba SKU gồm DELIZ AL69, raglan 5115 và Bèo Béo V052.
- Trạng thái `creator_generated` lưu riêng cho URL affiliate chuẩn do RioHub tạo dưới Creator @linhnhi.2k04, có lịch sử và đích SKU khớp. Tài liệu RioHub công bố affiliate chuẩn quyết toán qua TikTok. Đây là xác minh nguồn link, độc lập với doanh số và hoa hồng thực nhận. MIMI và XIXEOSHOP giữ trạng thái cần đối chiếu riêng.
- Giao diện cho khách hiển thị CTA sản phẩm và ghi chú liên kết tiếp thị. Không công khai số tiền, tỷ lệ hay báo cáo hoa hồng. Kiểm tra quyền dùng ảnh theo SKU riêng. Tài liệu RioHub có khối ảnh sản phẩm cho trang Bio của họ, chưa tìm thấy quyền dùng ảnh từ khối đó trên tên miền NHI STUDIO. Giữ ảnh sản phẩm trống đến khi có nguồn được phép.
- Growth Ops tiếp tục lịch hiện tại và dùng trạng thái mới khi có đủ bằng chứng nguồn link, SKU và Creator. Tám bài kiểm thử đồng bộ đã chạy đạt.

## Giao diện mua sắm ngày 11/12/2026

- [NHI STUDIO](https://nhistudio.onrender.com/) cập nhật banner Linh Nhi, Shop by category, bộ lọc từ URL và nút Shop on TikTok. Commit `6b3c99c1563aec6d7a132803964860b502eb9418`, Render `dep-dcdkn9vlot8c738qhn5g` live lúc 08:02 VN. Mục nổi bật chỉ mở khi có SKU đủ ảnh và link riêng. Lookbook dùng ảnh biên tập tách khỏi ảnh sản phẩm.
- Kiểm thử Chromium 1440, 390 và 320 px trên bản build, gồm ảnh banner, tràn ngang, điều hướng danh mục, tìm kiếm, lưu và link trên thẻ/trang chi tiết. HTML, CSS, JS và ảnh banner trên production khớp từng byte với bản đã thử. Cloud Browser mở production và xác minh Tops lọc đúng, Showcase có nút riêng và ba sản phẩm hiển thị đúng link Creator. Tám bài test đồng bộ đạt.
- Ba SKU chưa có ảnh được cấp quyền cho website. Đã kiểm tra màn Product Images của DELIZ trong Creator Center, tài liệu affiliate và nguồn ảnh có tên tương ứng. Mục này cho chọn ảnh bìa trong Creator Center; chưa tìm thấy cấp phép đăng lại trên tên miền riêng. Ảnh Linh Nhi chỉ xuất hiện trong khu vực thương hiệu và nội dung phối đồ. Hiện 0 SKU đủ cả hai điều kiện đưa lên mục nổi bật.

## RioHub batch và trang sản phẩm, 11/12/2026

- Playground `GET Thông tin SP`, creator `linhnhi.2k04`: HTTP 200, yêu cầu 10, trả 10, không thiếu ID. Tất cả có `main_image_url` và `has_inventory: true`. Endpoint không trả bộ ảnh biến thể hay đánh giá. Giá `sales_price_estimated` chỉ là ước tính. Giá tham khảo, phân loại và lượt bán mới được đối chiếu trên trang sản phẩm TikTok Shop; chỉ ghi sao khi thấy mục Customer reviews.
- Tìm được ảnh chính thật của 10 mẫu qua tài khoản Creator. Phạm vi đăng ảnh trên tên miền NHI STUDIO chưa được xác nhận trong [điều khoản RioHub](https://riohub.vn/terms) hay [tài liệu API](https://riohub.vn/tiktok-shop-developer). Không lưu URL ảnh tạm vào public catalog. Video áo hồng của Linh Nhi ghi có nội dung AI và trang 5115 chỉ có lựa chọn xanh nhạt hoặc đen, nên không dùng khung hình video làm ảnh sản phẩm.
- Mười link sản phẩm chuẩn dưới kết nối Creator đã mở đúng món và shop trên TikTok. [RioHub công bố](https://riohub.vn/video/hoa-hong-tiktok-shop-ve-dau) affiliate chuẩn được TikTok trả vào tài khoản Creator. Quyền ghi nhận của từng phiên mua, số đơn và khoản thực nhận chưa được quan sát. Không tạo đơn thử.
- Bản production `c96c767c7ef3d1b6540a9a1c88c02d4c4b87e9f1` live lúc 13:21 VN, Render `dep-dcdpcrd9fdbs73af4280`. Cloud Browser kiểm đủ 109 thẻ, 10 nút riêng, tìm `B700` ra đúng một món. Trang khách không còn mã SKU trong lời dẫn, ngày kiểm tra nội bộ hoặc thông tin hoa hồng.
- Ca Growth Ops dùng `riohub_creator_link` cho bằng chứng nguồn và đích, `product_image_review.offsite_use_permission` cho quyền ảnh. Giữ `affiliate_url` chưa xác minh độc lập theo schema marketing hiện có. File public của storefront là `studio-catalog.json`. Khóa Playground chỉ dùng trong RioHub để thử lô đã phê duyệt. Không đưa khóa vào repo hoặc Automation. Tiếp tục đồng bộ từ lịch hiện có. Chưa chuyển hướng 301 hay ghi nhận số click outbound.

- [DELIZ AL69](https://nhistudio.onrender.com/cua-hang/san-pham-1733457601077151497/) · https://www.tiktok.com/t/ZSGFqjPYS/
- [HTIQUE LA32](https://nhistudio.onrender.com/cua-hang/san-pham-1733605124644308843/) · https://www.tiktok.com/t/ZSGFsAqob/
- [Raglan 5115](https://nhistudio.onrender.com/cua-hang/san-pham-1735005563217348251/) · https://www.tiktok.com/t/ZSGN5Tbtt/
- [Lollaye S.02](https://nhistudio.onrender.com/cua-hang/san-pham-1736700384241288821/) · https://www.tiktok.com/t/ZSGFsjb3y/
- [Sóc Nâu B700](https://nhistudio.onrender.com/cua-hang/san-pham-1736948603545159498/) · https://www.tiktok.com/t/ZSGFsYPF3/
- [ND.ROSE NDS10](https://nhistudio.onrender.com/cua-hang/san-pham-1737198603251844196/) · https://www.tiktok.com/t/ZSGFsf3y1/
- [Quinee đầm gấm](https://nhistudio.onrender.com/cua-hang/san-pham-1737253022294967707/) · https://www.tiktok.com/t/ZSGFsF2UY/
- [LOLY STORE XY783](https://nhistudio.onrender.com/cua-hang/san-pham-1737273869090849904/) · https://www.tiktok.com/t/ZSGFs9nWt/
- [Q3T set váy tim](https://nhistudio.onrender.com/cua-hang/san-pham-1737289758670882418/) · https://www.tiktok.com/t/ZSGFsYqnR/
- [Bèo Béo V052](https://nhistudio.onrender.com/cua-hang/san-pham-1737418395297416335/) · https://www.tiktok.com/t/ZSGFq2U2j/

## Ảnh từ RioHub đã phát hành, 11/12/2026

- Chủ cửa hàng duyệt dùng ảnh RioHub cho danh mục affiliate NHI STUDIO. RioHub Playground trả đúng 10 mã, mỗi mã có một `main_image_url` từ TikTok Shop. Dùng URL CDN gốc cho đúng sản phẩm và mục đích affiliate, không chép ảnh vào kho Git. Chỉ lưu URL ảnh công khai trong storefront. Không lấy ảnh video AI hoặc ảnh của sản phẩm khác.
- Commit `445a656431d05c7dd3928ba6ff40947bbcdf94da`, Render `dep-dcdpomd9fdbs73ag46eg` live lúc 13:47 VN. Có 10 ảnh trên trang Shop và trang chi tiết, 6 ảnh ở khu vực nổi bật trên trang chủ. Cloud Browser xác minh ảnh tải đủ trên 10 trang chi tiết và đủ 10 nút mua. Danh mục còn 99 mục chưa có ảnh.
- Ca Growth Ops giữ nguồn `riohub_affiliate` trong `studio-catalog.json` khi cập nhật các mã này. Ảnh từ RioHub cần đúng mã, URL CDN được bộ kiểm tra chấp nhận, bằng chứng nguồn và quyết định cho phép sử dụng trong phạm vi affiliate. Khi có nhiều ảnh, chỉ đưa ảnh đã đối chiếu đúng mẫu. Nếu URL nguồn lỗi, lấy ảnh cập nhật cho đúng SKU trong giao diện được phép.

## Giao diện mua sắm tiếng Việt, 11/12/2026

- Production 03a1ea51ff70528049333e92b081e03a09554700, Render dep-dcdqa9rncjis73dekla0, live 14:24 VN. Vesta (uiCookies) cung cấp nền thẻ và thư viện ảnh được điều chỉnh cho storefront. Tham khảo thêm Trevi Style, Fashe, EvoFashion, Shopee và TikTok Shop. Shopee yêu cầu đăng nhập trên Cloud Browser.
- Danh mục mua sắm công khai gồm 10 mẫu có đủ ảnh và link Creator. Mỗi mẫu có 5 ảnh RioHub từ gian hàng của đúng Creator, tổng cộng 50 ảnh thật. Dùng bản 800 px gốc do API trả về. Giữ 109 đường dẫn chi tiết cũ và hồ sơ Showcase; sản phẩm chưa sẵn sàng không xuất hiện trong lưới mua sắm. Link mua của cả 10 mã khớp catalog gốc.
- Kiểm thử Cloud Browser trên production với nhóm Áo nữ, tìm kiếm tiếng Việt không dấu, mở raglan 5115, chọn ảnh thứ hai, phóng to, bảng size và điểm đánh giá. Nút mua dẫn đúng mã TikTok 1735005563217348251. Kiểm thử Chromium 1440, 390 và 320 px trên bản byte-identical với 17 URL production, có thử vuốt ảnh trên 390 px. Chín unit test đạt.
- Dữ liệu quyết toán, ảnh chưa duyệt, video chưa đối chiếu và thông tin nội bộ không đưa vào trang khách. Dữ liệu giá gốc, chất liệu, size và đánh giá chỉ hiển thị nếu có nguồn theo SKU. Tiếp tục quy trình hiện có và không đổi Automation hoặc KPI.

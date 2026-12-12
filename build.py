import csv
import re
from html import escape
from os import environ
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape
import hashlib

from studio import HOLIDAY_EDIT, SEASONAL, build_storefront

STUDIO = environ.get("NHI_STUDIO") == "1"
BASE = (environ.get("RENDER_EXTERNAL_URL") or ("https://nhistudio.onrender.com" if STUDIO else "https://linh-nhi-mac-dep.onrender.com")).rstrip("/")
CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
SHOWCASE = "https://vt.tiktok.com/ZS95GW4FkT9we-RwPFq/"
OUT = Path("dist")
STYLE_REV = hashlib.sha256((OUT / "style.css").read_bytes()).hexdigest()[:10]
SCRIPT_REV = hashlib.sha256((OUT / "site.js").read_bytes()).hexdigest()[:10]
VERIFIED_URLEBIRD = {
    "7691706191306607880": "https://urlebird.com/video/7691706191306607880/",
    "7691698859004693767": "https://urlebird.com/video/7691698859004693767/",
    "7691647235691498760": "https://urlebird.com/video/7691647235691498760/",
    "7691640307116543250": "https://urlebird.com/video/7691640307116543250/",
    "7691362180528147730": "https://urlebird.com/video/7691362180528147730/",
    "7691361147315850503": "https://urlebird.com/video/7691361147315850503/",
    "7691360656804695302": "https://urlebird.com/video/7691360656804695302/",
    "7691359116328963336": "https://urlebird.com/video/7691359116328963336/",
    "7691358548294438152": "https://urlebird.com/video/7691358548294438152/",
    "7691340945538731272": "https://urlebird.com/video/7691340945538731272/",
    "7691309652117638401": "https://urlebird.com/video/7691309652117638401/",
    "7691309038445006098": "https://urlebird.com/video/7691309038445006098/",
    "7687581792450170133": "https://urlebird.com/video/7687581792450170133/",
}
FEATURED = {
    "7691706191306607880": ("video-vay-nu", "Video váy nữ của Linh Nhi", "Khi xem váy, để ý vị trí đường eo, chiều dài gấu và độ rủ lúc di chuyển. Bạn có thể dùng một chiếc váy đang mặc vừa để ướm trước chiều dài mình muốn.", "vay-nu"),
    "7691647235691498760": ("video-ao-thun", "Video áo thun của Linh Nhi", "Khi xem áo thun, để ý đường may vai và độ dài tay. Nếu thích mặc rộng, hãy so chiều ngang áo với một chiếc áo đang mặc thoải mái.", "ao-thun"),
    "7687581792450170133": ("video-phoi-do-nu", "Video phối đồ nữ của Linh Nhi", "Nếu thích cách phối trong clip, thử chọn một món có sẵn trong tủ để phối cùng. Để ý tỷ lệ giữa vạt áo và cạp quần hoặc chân váy để chọn kiểu mặc phù hợp.", "set-do-nu"),
}
GROUPS = {
    "Áo thun": ("ao-thun", "Áo thun mặc hằng ngày", "Chọn áo thun theo vai, chiều dài và độ rộng", [
        ("So áo mới với áo bạn đang mặc vừa", "Trải phẳng một chiếc áo đang mặc vừa, đo ngang ngực từ nách đến nách và đo dài áo từ điểm cao nhất ở vai. Đối chiếu với số đo thành phẩm của shop. Nếu bảng ghi vòng ngực cơ thể, hãy dùng số đo cơ thể tương ứng."),
        ("Chọn dáng theo cách bạn phối", "Nếu thường sơ vin, xem vạt áo có đủ dài để giữ trong lưng quần khi ngồi. Nếu muốn mặc thả ngoài, chọn độ dài theo vị trí cạp quần và hình dáng bạn muốn tạo."),
        ("Nhìn vai và gấu trong clip", "Đường may vai cho biết dáng áo ôm vai hay trễ vai. Khi xem clip, để ý gấu áo lúc người mặc giơ tay để hình dung độ dài thực tế."),
    ]),
    "Áo nữ": ("ao-nu", "Áo nữ dễ phối", "Chọn áo nữ theo cổ áo, tay áo và phần vạt", [
        ("Xem dáng áo từ cả trước và bên", "Nhìn phần vai, nách và vạt khi người mặc di chuyển. Một chiếc áo trông vừa ở chính diện vẫn có thể rộng ở nách hoặc vướng khi giơ tay."),
        ("Phối áo với món bạn đã có", "Áo ngắn dễ thử với quần hoặc váy cạp cao. Nếu áo có chi tiết nổi bật quanh cổ, thử giữ phần dưới đơn giản để trang phục dễ phối với nhiều dịp."),
        ("Kiểm tra lớp lót và độ xuyên sáng", "Với áo sáng màu, xem clip có đoạn quay dưới ánh sáng tự nhiên. Nếu clip khó nhìn, kiểm tra mô tả và ảnh thực tế của shop trước khi chọn."),
    ]),
    "Váy nữ": ("vay-nu", "Váy nữ theo dáng", "Chọn váy nữ theo vòng eo và chiều dài", [
        ("Xem vòng eo trước khi chọn size", "Xác định eo váy ở ngang eo, trên eo hay dưới ngực. So số đo đúng vị trí với bảng của shop và xem phần eo co giãn hay có khóa kéo."),
        ("Vòng eo nằm giữa hai size thì chọn sao?", "Ví dụ: eo bạn 69 cm, bảng vòng eo người mặc ghi S 65–68 cm và M 69–72 cm. Với váy ôm eo ít co giãn, thử xét M trước rồi đối chiếu thêm ngực và hông. Nếu bảng ghi số đo của váy, hãy hỏi shop cần chừa bao nhiêu để cử động thoải mái. Bạn có thể hỏi: ‘Eo em 69 cm. Bảng ghi số đo người mặc hay của váy? Phần eo có co giãn không ạ?’"),
        ("Ướm chiều dài trước gương", "Dùng thước hoặc một chiếc váy đang có để ướm vị trí gấu. Nếu mẫu có xẻ tà, kiểm tra chiều cao đường xẻ khi ngồi và khi bước."),
        ("Xem chuyển động của vải", "Đoạn quay bước đi hoặc xoay người cho thấy độ rủ và độ bung của váy. Với chất liệu sáng màu, xem thêm thông tin về lót váy."),
    ]),
    "Áo khoác": ("ao-khoac", "Áo khoác phối nhiều lớp", "Chọn áo khoác khi mặc thêm áo bên trong", [
        ("Đo với lớp áo bạn thường mặc", "Mặc thử một lớp áo tương đương với lớp sẽ mặc bên trong. Khi đó, so chiều rộng vai, ngực và chiều dài tay của áo khoác với một mẫu đang mặc vừa."),
        ("Xem dáng áo khi cài và khi mở", "Nếu bạn muốn mặc khoác ngoài hằng ngày, để ý vai và gấu lúc mở áo. Nếu định mặc kín, xem thêm khả năng cử động khi kéo khóa hoặc cài cúc."),
        ("Kiểm tra túi, lớp lót và cổ tay", "Ba chi tiết này thường quyết định mức tiện dụng khi đi lại. Hãy xem mô tả của đúng phân loại shop trước khi đặt."),
    ]),
    "Set đồ nữ": ("set-do-nu", "Set đồ nữ và cách tách set", "Chọn set đồ nữ khi áo và quần cần size khác nhau", [
        ("Kiểm tra cả áo lẫn phần dưới", "So vai và ngực cho phần áo, sau đó so eo và hông cho quần hoặc chân váy. Nếu chỉ được chọn một size, kiểm tra xem shop có bán rời từng món hay không."),
        ("Xác nhận set bao gồm những gì", "Xem ảnh phân loại và tên biến thể trước khi đặt. Phụ kiện trong clip có thể chỉ dùng để phối, nên hãy kiểm tra số món ghi ở lựa chọn mua."),

    ]),
}
with open("videos.csv", encoding="utf-8-sig", newline="") as file:
    videos = list(csv.DictReader(file))

def video_id(item):
    url = urlparse(item["Link video TikTok"])
    match = re.fullmatch(r"/@linhnhi\.2k04/video/(\d{19})", url.path)
    assert url.scheme == "https" and url.netloc == "www.tiktok.com" and match
    return match.group(1)

videos_by_id = {video_id(item): item for item in videos}
assert len(videos) == len(videos_by_id)
assert FEATURED.keys() <= VERIFIED_URLEBIRD.keys() <= videos_by_id.keys()
assert all(
    urlparse(url).scheme == "https"
    and urlparse(url).netloc == "urlebird.com"
    and re.fullmatch(rf"/video/(?:[^/]+-)?{vid}/?", urlparse(url).path)
    for vid, url in VERIFIED_URLEBIRD.items()
)
inline_videos = {
    vid: item for vid, item in videos_by_id.items()
    if vid in VERIFIED_URLEBIRD and (OUT / "media" / f"{vid}.mp4").is_file()
}

WATCH_CANDIDATES = {
    "7691698859004693767": ("video-vay-den-co-trang", "Váy đen cổ trắng phối đồ đi chơi", "Nếu chọn váy đen có cổ sáng màu, thử giày và túi trơn để giữ điểm nhấn ở cổ. Khi xem clip, đối chiếu chiều dài váy và vị trí eo với dáng bạn thích.", "vay-nu"),
    "7691340945538731272": ("video-ao-do-do-tay-dai", "Áo đỏ đô tay dài phối chân váy trắng", "Đỏ đô và trắng là hai tông tương phản dễ thử cho dịp cuối năm. Nếu muốn phối tương tự, kiểm tra chiều dài áo với cạp váy và chọn phụ kiện trung tính.", "ao-nu"),
    "7691362180528147730": ("video-set-do-do-do", "Set đồ đỏ đô phong cách năng động", "Khi chọn set cùng màu, so riêng kích thước áo và quần; kiểm tra phần eo quần và độ rộng vai trước khi mua. Có thể phối thử với giày trắng có sẵn.", "set-do-nu"),
    "7691361147315850503": ("video-vay-ke-hong", "Váy kẻ hồng nữ đi cà phê", "Với váy họa tiết kẻ hồng, thử túi và giày màu trơn. Đối chiếu độ dài gấu và độ rộng phần thân với số đo thành phẩm của shop.", "vay-nu"),
    "7691309652117638401": ("video-ao-raglan-hong-meo", "Áo raglan hồng họa tiết mèo", "Nếu thích áo raglan, quan sát đường ráp tay và độ dài thân áo. So ngang áo với chiếc áo bạn mặc vừa thay vì chỉ dựa vào ký hiệu size.", "ao-thun"),
}
WATCH_FEATURED = {**FEATURED, **{
    vid: details for vid, details in WATCH_CANDIDATES.items()
    if vid in inline_videos and (OUT / "media" / f"{vid}.jpg").is_file()
}}
assert len({data[0] for data in WATCH_FEATURED.values()}) == len(WATCH_FEATURED)

def nav(path):
    links = [f'<a href="{"/lookbook/" if STUDIO else "/"}#video">{"Phối đồ" if STUDIO else "Lookbook"}</a>'] if inline_videos else []
    if not STUDIO:
        links.append('<a href="https://nhistudio.onrender.com/">NHI STUDIO</a>')
    for tag, (slug, *_rest) in GROUPS.items():
        current = ' aria-current="page"' if f'/{slug}/' == path else ''
        links.append(f'<a href="/{slug}/"{current}>{tag}</a>')
    return "".join(links)

def shell(path, title, desc, main, poster=None):
    canonical = BASE + path
    library = "/lookbook/" if STUDIO else "/"
    brand = ("<span class=\"wordmark\">NHI STUDIO</span>" if STUDIO else
             '<span class="wordmark">Linh Nhi<span aria-hidden="true">.</span></span><span class="brand-sub">Mặc Đẹp</span>')
    footer_brand = "NHI STUDIO" if STUDIO else "Linh Nhi <i>Mặc Đẹp</i>"
    share_image = f'<meta property="og:image" content="{BASE}/media/{poster}.jpg"><meta property="og:image:alt" content="{escape(title)}"><meta name="twitter:card" content="summary_large_image">' if poster else ''
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN"><meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canonical}">{share_image}
<meta name="theme-color" content="#eae6fc"><link rel="icon" href="/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v={STYLE_REV}"><script src="/site.js?v={SCRIPT_REV}" defer></script></head>
<body><a class="skip" href="#noi-dung">Đến nội dung</a>
<header class="top"><div class="wrap bar"><a class="brand" href="/">{brand}</a>
<nav aria-label="Danh mục">{nav(path)}</nav><a class="saved-link" href="{library}?da-luu=1#video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 1 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78Z"/></svg><span>Đã lưu</span></a></div></header>
<main id="noi-dung">{main}</main>
<footer class="footer"><div class="wrap foot"><div><a class="brand" href="/">{footer_brand}</a><p>Video phối đồ và mẹo chọn size.</p></div>
<a href="{CHANNEL}" target="_blank" rel="noopener">@linhnhi.2k04 trên TikTok</a></div></footer>
</body></html>"""

def purchase_button(item):
    if STUDIO:  # Legacy video records cannot establish creator attribution.
        return ""
    url = item["Link affiliate"].strip()
    if not url or not re.fullmatch(r"\d{19}", item.get("ID sản phẩm đã xác minh", "").strip()):
        return ""
    link = urlparse(url)
    assert link.scheme == "https" and link.hostname and link.hostname.endswith(".tiktok.com")
    return f'<a class="primary" href="{escape(url)}" rel="sponsored noopener" target="_blank">Xem sản phẩm trên TikTok Shop</a><p class="affiliate-note">Linh Nhi có thể nhận hoa hồng khi bạn mua qua liên kết này.</p>'

def cards(items, defer_posters=False):
    result = []
    for item in items:
        vid = video_id(item)
        featured = WATCH_FEATURED.get(vid)
        if featured:
            slug, name, *_ = featured
            title = f'<a href="/{slug}/">{escape(name)}</a>'
        else:
            title = escape(item["Nhóm theo caption"])
        result.append(f"""<li class="card" data-clip="{vid}" data-categories="{escape(item["Nhóm theo caption"])}"><div class="media">{video_player(vid, lazy=defer_posters)}{favorite_button(vid)}</div>
<div class="card-heading"><p class="eyebrow">{escape(item["Nhóm theo caption"])}</p><h3>{title}</h3><a class="text-link" href="{escape(item["Link video TikTok"])}" target="_blank" rel="noopener noreferrer">Xem video gốc trên TikTok</a>{purchase_button(item)}</div></li>""")
    return '<ul class="cards">' + "".join(result) + "</ul>"

def original_links(items):
    items = list(items)
    if not items:
        return ""
    links = "".join(
        f'<li><a href="{escape(item["Link video TikTok"])}" target="_blank" rel="noopener noreferrer">Xem video {i} trên TikTok – {escape(item["Nhóm theo caption"])}</a></li>'
        for i, item in enumerate(items, 1)
    )
    return f'<section class="wrap guide" aria-label="Video khác trên TikTok"><h2>{len(items)} video khác trên TikTok</h2><p>Các clip này chưa có bản phát trên web. Nhóm nội dung dựa theo caption, chưa xác minh sản phẩm hoặc giỏ hàng.</p><ul>{links}</ul></section>'

def purchase_panel(item):
    button = purchase_button(item)
    return button if button else f'<p class="product-pending">Chưa xác minh được sản phẩm cụ thể trong clip này.</p><a class="secondary" href="{SHOWCASE}" rel="sponsored noopener noreferrer" target="_blank">Khám phá trang trưng bày TikTok Shop của Nhi</a>'

def video_player(vid, lazy=False):
    item = inline_videos[vid]
    featured = WATCH_FEATURED.get(vid)
    name = featured[1] if featured else item["Nhóm theo caption"]
    poster = f' poster="/media/{vid}.jpg"' if (OUT / "media" / f"{vid}.jpg").is_file() else ""
    preload = "none" if poster else "metadata"
    lazy_attr = ' loading="lazy"' if lazy else ''
    return f"""<video class="inline-video" aria-label="{escape(name)}" controls playsinline preload="{preload}"{poster}{lazy_attr}>
<source src="/media/{vid}.mp4" type="video/mp4">
Trình duyệt hiện tại không hỗ trợ phát video MP4.</video>"""

def favorite_button(vid):
    return f"""<button type="button" class="favorite" aria-label="Yêu thích video" aria-pressed="false" data-favorite="{vid}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 1 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78Z"/></svg></button>"""

def write(path, title, desc, content, poster=None):
    target = OUT / path.lstrip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(shell(path, title, desc, content, poster), encoding="utf-8")

tiles = "".join(
    f'<a class="tile" href="/{slug}/">'
    f'<strong>{tag}</strong><span>{label}</span></a>'
    for tag, (slug, label, *_rest) in GROUPS.items()
)
featured = [(vid, *FEATURED[vid]) for vid in FEATURED if vid in inline_videos]
reel_labels = {"7691706191306607880": "Váy chấm bi", "7691647235691498760": "Áo thun đen", "7687581792450170133": "Gợi ý phối đồ"}
spotlights = "".join(
    f'<article class="spot"><div class="media">{video_player(vid, lazy=True)}{favorite_button(vid)}</div>'
    f'<a class="spot-title" href="/{slug}/">{escape(reel_labels[vid])}<span class="arrow-icon" aria-hidden="true"></span></a></article>'
    for vid, slug, title, tip, category in featured
)
count = len(inline_videos)
category_filters = "".join(
    f'<button type="button" data-feed="{escape(tag)}" aria-pressed="false">{escape(tag)}</button>'
    for tag in GROUPS
    if any(tag in item["Nhóm theo caption"].split(" / ") for item in inline_videos.values())
)
video_section = f'''<section id="video" class="wrap section" data-library><div class="section-head">
<div><p class="eyebrow">Thư viện</p><h2>Tìm theo món</h2></div><p class="feed-count" data-feed-count aria-live="polite">{count} video</p></div>
<div class="filter" hidden data-filters role="group" aria-label="Lọc video">
<button type="button" data-feed="all" aria-pressed="true">Tất cả</button>{category_filters}
<button type="button" data-feed="saved" aria-pressed="false">Đã lưu</button></div>
<div data-library-videos>{cards(inline_videos.values())}</div>
<p class="empty" data-empty hidden role="status">Chưa có video đã lưu. Bấm trái tim trên clip bạn thích để lưu lại.</p></section>''' if inline_videos else ""
CAMPAIGN_PATH = "/mac-dep-khong-doan-size/"
CAMPAIGN = [
    ("vay", "Váy đi tiệc", "Mua váy online mà sợ sai size?", "Nhìn vị trí đường eo, ướm chiều dài bằng chiếc váy đang mặc vừa, rồi xem độ rủ khi bước đi.", "7691706191306607880"),
    ("ao-thun", "Áo thun nữ", "Rộng vừa hay rộng quá?", "Đo ngang ngực chiếc áo đang mặc vừa, rồi đối chiếu bảng số đo thành phẩm. Độ trễ vai và chiều dài vạt cũng đổi phom.", "7691309652117638401"),
    ("set-do", "Set đồ nữ", "Một set, ba cách mặc", "Mặc nguyên set, phối riêng phần áo, rồi đổi sang áo trơn với phần dưới. Thử trước với những món bạn đã có.", "7687581792450170133"),
]
assert all(vid in inline_videos for _, _, _, _, vid in CAMPAIGN)

def tiktok_link(href, caption):
    return f'<a class="primary" href="{escape(href)}" rel="noopener noreferrer" target="_blank">{escape(caption)}</a>'

campaign_teaser = f'''<aside class="wrap campaign-teaser" aria-labelledby="series-heading">
<div><p class="eyebrow">Series mới</p><h2 id="series-heading">Mặc đẹp không đoán size</h2>
<p>Ba mẹo chọn váy, áo thun và set đồ trước khi mua.</p></div>
<a class="secondary" href="{CAMPAIGN_PATH}">Khám phá series</a></aside>'''
campaign_jumps = "".join(f'<a class="secondary" href="#{key}">{label}</a>' for key,label,*_ in CAMPAIGN)
campaign_guides = {
    "vay": ("/vay-nu/", "Cách đo eo và chọn chiều dài váy"),
    "ao-thun": ("/ao-thun/#ngang-nguc-50-cm", "Ngang ngực áo 50 cm nghĩa là gì?"),
    "set-do": ("/set-do-nu/", "Xem 3 cách phối set đồ"),
}
campaign_html = "".join(
    f'''<article class="campaign-card" id="{key}"><div class="media">{video_player(vid)}{favorite_button(vid)}</div>
    <div class="campaign-card-copy"><p class="eyebrow">{label}</p><h2>{title}</h2><p>{body}</p>
    <div class="guide-actions">{tiktok_link(CHANNEL + "/video/" + vid, "Xem clip gốc trên TikTok")}
    <a class="secondary" href="{campaign_guides[key][0]}">{campaign_guides[key][1]}</a></div></div></article>'''
    for key,label,title,body,vid in CAMPAIGN
)
write(CAMPAIGN_PATH, "Mặc đẹp không đoán size | Linh Nhi Mặc Đẹp",
      "Ba video phối đồ nữ với mẹo chọn size váy dự tiệc, áo thun và cách tách set. Xem clip gốc từ kênh Linh Nhi trên TikTok.",
      f'''<section class="wrap campaign-intro"><p class="eyebrow">Phối đồ nữ cùng Linh Nhi</p>
<h1>Mặc đẹp<br><i>không đoán size.</i></h1>
<p class="lede">Một mẹo dễ nhớ cho mỗi clip, để lần tới mua váy, áo thun hay set đồ, bạn biết mình cần nhìn gì trước.</p>
{tiktok_link(CHANNEL, "Mở kênh @linhnhi.2k04")}
<nav class="campaign-jumps" aria-label="Chọn chủ đề">{campaign_jumps}</nav></section>
<section class="wrap campaign-grid" aria-label="Ba clip phối đồ nữ">{campaign_html}</section>''', poster=CAMPAIGN[0][-1])

HOLIDAY_PATH = "/phoi-do-noel-nu/"
holiday_looks = [
    ("7691340945538731272", "Áo đỏ đô phối chân váy trắng", "Nếu đã có chân váy trắng, thử phối áo đỏ đô và túi kem. Giữ phụ kiện đơn giản để màu đỏ là điểm nhấn."),
    ("7691698859004693767", "Váy đen cổ trắng", "Cho buổi tối đi ăn hoặc hẹn bạn, phối cùng túi nhỏ màu đen và giày bệt nếu phải đi bộ nhiều."),
    ("7691706191306607880", "Váy chấm bi thắt nơ", "Cho buổi cà phê ban ngày, thử giày Mary Jane hoặc giày bệt trơn và một chiếc túi nhỏ.")
]
assert all(vid in videos_by_id for vid, _, _ in holiday_looks)
holiday_cards = "".join(
    f'''<section><h2>{escape(name)}</h2><p>{escape(tip)}</p>
<figure style="max-width:240px;margin:1rem 0"><img src="/media/{vid}.jpg" alt="{escape(name)}" loading="lazy" style="width:100%;height:auto"></figure>
<div class="guide-actions">{tiktok_link(CHANNEL + "/video/" + vid, "Xem video gốc trên TikTok")}</div></section>'''
    for vid,name,tip in holiday_looks if (OUT / "media" / f"{vid}.jpg").is_file()
)
write(HOLIDAY_PATH, "3 outfit đi chơi Noel nữ: đỏ đô, trắng và đen | Linh Nhi",
      "Gợi ý phối đồ đi chơi Noel nữ từ áo đỏ đô, váy đen cổ trắng và váy chấm bi. Xem từng outfit qua video gốc của Linh Nhi trên TikTok.",
      f'''<article class="wrap guide"><a class="back" href="/">Trang chủ</a>
<p class="eyebrow">Gợi ý phối đồ cuối năm</p><h1>3 outfit đi chơi Noel nữ dễ phối</h1>
<p>Chọn trang phục theo dịp: cà phê ban ngày, đi dạo hoặc ăn tối. Ưu tiên phối lại các món bạn đã có.</p>
<div class="tips">{holiday_cards}</div><p>Hình ảnh mang tính gợi ý phối đồ; kiểm tra hình ảnh, số đo, chất liệu và giá từ shop trước khi mua. Chưa xác minh giỏ hàng cho các clip này.</p>
<div class="guide-actions">{tiktok_link(CHANNEL,"Xem thêm outfit trên TikTok")}</div></article>''')
holiday_teaser = f'''<aside class="wrap campaign-teaser"><div><p class="eyebrow">Cuối năm</p><h2>Đi chơi Noel mặc gì?</h2><p>Ba cách phối đỏ đô, trắng và đen từ những video của Nhi.</p></div><a class="secondary" href="{HOLIDAY_PATH}">Xem outfit Noel</a></aside>'''

FLORAL_PATH = "/dam-sinh-nhat-trang-phoi-tui-mau-gi/"
write(FLORAL_PATH, "Đầm sinh nhật trắng phối túi màu gì? | Linh Nhi",
      "Gợi ý phối túi kem, hồng phấn và bạc với đầm cúp ngực đính hoa. Xem ảnh outfit và khám phá thêm váy dự tiệc cùng Linh Nhi trên TikTok.",
      f"""<article class="wrap guide"><a class="back" href="/vay-nu/">Cẩm nang váy nữ</a>
<h1>Đầm sinh nhật trắng phối túi màu gì?</h1>
<p>Với chiếc đầm trắng ngà có cánh hoa hồng nhạt như Nhi đang mặc, túi kem là lựa chọn dễ phối nhất. Nếu muốn màu hoa rõ hơn trong ảnh sinh nhật, thử túi hồng phấn cùng tông với cánh hoa.</p>
<figure style="max-width:30rem;margin:1.5rem 0"><img src="/media/linh-nhi-cover.webp" alt="Linh Nhi mặc đầm ngắn cúp ngực màu trắng ngà đính hoa nổi hồng nhạt" style="display:block;width:100%;height:auto"></figure>
<div class="tips"><section><h2>Túi kem cho tiệc ban ngày</h2><p>Chọn túi trơn dáng nhỏ, thử cạnh váy dưới ánh sáng cửa sổ. Màu kem ấm sẽ nối với nền váy, để phần hoa nổi ở thân áo là chi tiết đầu tiên người xem chú ý.</p></section>
<section><h2>Túi hồng phấn khi chụp ảnh sinh nhật</h2><p>So màu túi với một cánh hoa trên thân váy. Nếu thích vẻ nhẹ nhàng, chọn sắc hồng nhạt gần màu cánh hoa và giữ giày màu kem.</p></section>
<section><h2>Clutch bạc cho bữa tối</h2><p>Với bàn tiệc có ánh đèn, một chiếc clutch bạc bề mặt mờ tạo điểm sáng vừa đủ. Thử cầm túi thấp bên hông khi chụp để thấy rõ đường eo và lớp hoa trên váy.</p></section></div>
<div class="guide-actions">{tiktok_link(CHANNEL, "Xem thêm outfit của Linh Nhi trên TikTok")}</div></article>""")

MOODS = [
    ("floral", "Lãng mạn", "Váy hoa", "cho buổi hẹn.", "Cánh hoa nổi đã đủ làm điểm nhấn. Nhi gợi ý phối cùng túi màu kem và một đôi khuyên tai nhỏ.", "linh-nhi-cover.webp", "Linh Nhi mặc váy kem đính hoa nổi", "Cánh hoa nổi", FLORAL_PATH, "Chọn túi cho đầm hoa"),
    ("dots", "Cổ điển", "Chấm bi", "đi cà phê.", "Chiếc nơ đen bắt nhịp với họa tiết chấm bi. Thử thêm một đôi Mary Jane để hoàn thiện bộ đồ.", "7691706191306607880.jpg", "Linh Nhi mặc váy chấm bi thắt nơ đen", "Nơ cổ tương phản", "/video-vay-nu/", "Xem clip váy chấm bi"),
    ("minimal", "Tối giản", "Áo đen", "xuống phố.", "Áo đen gọn dáng đi cùng quần sáng màu. Thêm túi vai nhỏ cho một buổi dạo phố.", "7691647235691498760.jpg", "Linh Nhi phối áo đen và quần sáng màu", "Phom áo ôm", "/video-ao-thun/", "Xem clip áo thun đen"),
]

def mood_story(mood, index):
    key, label, title, subtitle, note, photo, alt, detail, href, action = mood
    return f'''<article class="mood-story" id="look-{key}" data-mood="{key}" {'hidden' if index else ''}>
    <div class="mood-copy"><p class="eyebrow">Linh Nhi Lookbook</p><h2>{title}<br><i>{subtitle}</i></h2>
    <p class="mood-note">{note}</p><a class="mood-action" href="{href}">{action}<span class="arrow-icon" aria-hidden="true"></span></a></div>
    <figure class="mood-portrait"><img src="/media/{photo}" alt="{alt}" width="720" height="1280" {'fetchpriority="high"' if index == 0 else 'loading="lazy"'}></figure>
    <figure class="mood-detail"><div><img src="/media/{photo}" alt="" loading="lazy"></div><figcaption>{detail}</figcaption></figure>
    </article>'''

mood_stories = "".join(mood_story(mood, index) for index, mood in enumerate(MOODS))
mood_buttons = "".join(
    f'<button type="button" aria-pressed="{str(index == 0).lower()}" aria-controls="look-{mood[0]}" data-select-look="{mood[0]}">'
    f'<img src="/media/{mood[5]}" alt="" width="38" height="44">{mood[1]}</button>'
    for index, mood in enumerate(MOODS)
)
write("/lookbook/" if STUDIO else "/", "Linh Nhi Mặc Đẹp | Video phối đồ và chọn size",
      "Xem video phối đồ của Linh Nhi ngay trên web. Tìm cảm hứng mặc đẹp và mẹo chọn size áo thun, áo nữ, váy, áo khoác và set đồ.",
      f'''<section class="moodbook" aria-labelledby="mood-heading"><h1 class="visually-hidden" id="mood-heading">Lookbook phối đồ cùng Linh Nhi</h1>
<div class="mood-pages">{mood_stories}</div><div class="mood-bar"><div class="wrap mood-bar-inner">
<div class="mood-picker" data-look-controls hidden><span id="mood-label">Chọn gu của bạn</span><div role="group" aria-labelledby="mood-label">{mood_buttons}</div></div>
<a class="mood-channel" href="{CHANNEL}" target="_blank" rel="noopener">TikTok của Nhi <span class="arrow-icon" aria-hidden="true"></span></a>
</div></div></section>
<section class="wrap edit section" id="video-noi-bat"><div class="section-head"><div><p class="eyebrow">Video phối đồ</p><h2>Look Nhi chọn</h2></div><a class="text-link" href="#video">Tất cả video</a></div><div class="spot-grid">{spotlights}</div></section>
<aside class="wrap campaign-teaser"><div><p class="eyebrow">TikTok Shop</p><h2>Khám phá tủ đồ của Linh Nhi</h2><p>Xem các sản phẩm trong trang trưng bày trên TikTok. Trang có liên kết tiếp thị.</p></div><a class="primary" href="{SHOWCASE}" rel="sponsored noopener noreferrer" target="_blank">Xem trang trưng bày</a></aside>
{holiday_teaser}
{campaign_teaser}
{video_section}
{original_links(item for item in videos if video_id(item) not in inline_videos)}
<section class="category-band" aria-labelledby="danh-muc"><div class="wrap section"><div class="section-head"><div><p class="eyebrow">Cẩm nang</p><h2 id="danh-muc">Chọn đồ vừa vặn</h2></div></div><div class="tiles">{tiles}</div></div></section>''')
GUIDE_SEO = {
 "ao-thun": ("Cách chọn size áo thun nữ online", "So ngang ngực và chiều dài với chiếc áo đang mặc vừa. Có công cụ tính chênh lệch ngang áo theo cm và clip xem phom.", CAMPAIGN[1]),
 "vay-nu": ("Cách chọn size váy nữ khi mua online", "Kiểm tra vòng eo, chiều dài và độ rủ trước khi chọn váy đi tiệc. Xem clip váy chấm bi của Linh Nhi để hình dung phom.", CAMPAIGN[0]),
 "set-do-nu": ("Cách phối set đồ nữ thành 3 kiểu mặc", "Mặc nguyên bộ hoặc tách phần trên và phần dưới để phối với đồ có sẵn. Xem clip phối đồ của Linh Nhi.", CAMPAIGN[2]),
}
flat_width_answer = f"""<section id="ngang-nguc-50-cm" class="fit-box">
<h2>Ngang ngực áo 50 cm là vòng ngực bao nhiêu?</h2>
<p>Nếu shop đo ngang áo đặt phẳng từ nách này sang nách kia, 50 cm tương đương khoảng 100 cm <strong>quanh thân áo</strong>. Đó không phải số đo cơ thể và không tự suy ra size M hay L.</p>
<figure style="margin:1rem 0;max-width:560px">
<img src="/media/cach-do-ngang-nguc-ao-50-cm.png" width="800" height="600" style="display:block;width:100%;height:auto;border-radius:1rem" decoding="async" alt="Áo thun trải phẳng, mũi tên đo ngang 50 cm giữa hai nách; tương đương khoảng 100 cm quanh thân áo.">
<figcaption>Đặt thước ngang thân áo, ngay dưới đường ráp tay. Không kéo giãn vải khi đo.</figcaption>
</figure>
<p>Trải chiếc áo đang mặc vừa, vuốt phẳng mà không kéo giãn rồi đo cùng vị trí. Nếu áo bạn ngang 48,5 cm và áo shop ngang 50 cm, áo shop rộng hơn 1,5 cm khi đặt phẳng.</p>
<p>Nếu shop ghi không rõ, hỏi: “50 cm là ngang áo đặt phẳng hay số đo người mặc? Áo dài bao nhiêu cm?” Không nhập số đo cơ thể vào công cụ so áo bên dưới. Hai áo cùng chiều ngang vẫn có thể mặc khác do độ co giãn và phom.</p>
<p>Muốn xem phom thật khi mặc? Nhìn đường vai và gấu trong clip áo raglan của Linh Nhi. Sơ đồ trên không phải số đo của áo trong clip.</p>
<div class="guide-actions">{tiktok_link(CHANNEL + "/video/" + CAMPAIGN[1][-1], "Xem phom áo raglan trên TikTok")}</div>
</section>"""
fit_tool = """<section class="fit-box"><h2>So ngang áo trước khi mua</h2>
<p>Đặt áo phẳng, đo từ nách này sang nách kia. Cả hai số nhập phải là <strong>ngang áo</strong>, không phải vòng ngực cơ thể.</p>
<form data-fit hidden>
<div class="fit-fields">
<label>Ngang áo đang mặc vừa (cm)<input name="current" inputmode="decimal" placeholder="Ví dụ: 48" required></label>
<label>Ngang áo shop công bố (cm)<input name="listed" inputmode="decimal" placeholder="Ví dụ: 52" required></label>
</div><button class="primary" type="submit">So kích thước</button><p data-fit-result role="status" aria-live="polite"></p>
</form></section>"""
for tag, (slug, label, headline, tips) in GROUPS.items():
    matching = [item for item in inline_videos.values() if tag in item["Nhóm theo caption"].split(" / ")]
    body = "".join(f'<section><h2>{title}</h2><p>{detail}</p></section>' for title, detail in tips)
    related_videos = f'<section class="wrap section"><h2>Video {tag.lower()}</h2>{cards(matching, defer_posters=True)}</section>' if matching else ""
    if slug == "set-do-nu":
        body = """<section><h2>Thử một set theo 3 cách</h2><ol>
<li><strong>Mặc nguyên set:</strong> Thử với giày trơn và túi nhỏ khi muốn lên đồ nhanh.</li>
<li><strong>Giữ áo, đổi phần dưới:</strong> Phối cùng quần jeans cạp cao có sẵn; nếu áo đủ dài, thử sơ vin nhẹ phía trước.</li>
<li><strong>Giữ phần dưới, đổi áo:</strong> Phối quần hoặc chân váy với áo thun trơn. Nếu phần dưới có họa tiết, thử áo cùng một màu trong họa tiết.</li>
</ol><p>Đây là gợi ý để thử với tủ đồ của bạn, không phải danh sách món trong clip.</p></section>""" + body
    description = f"{headline}. Tham khảo các điểm cần kiểm tra trước khi mua."
    if matching:
        description += f" Xem video {tag.lower()} của Linh Nhi."
    seo = GUIDE_SEO.get(slug)
    further = ""
    poster = None
    if seo:
        headline, description, (key, label, _, _, poster) = seo
        further = f'''<aside class="campaign-teaser guide-next" aria-label="Xem thêm trên TikTok">
<div><p class="eyebrow">Xem phom qua clip</p><h2>{label} của Linh Nhi</h2></div>
<div class="guide-actions">{tiktok_link(CHANNEL + "/video/" + poster, "Xem clip gốc trên TikTok")}
<a class="secondary" href="{CAMPAIGN_PATH}#{key}">Xem trên web</a></div></aside>'''
    write(f"/{slug}/", f"{headline} | Linh Nhi Mặc Đẹp", description,
          f"""<article class="wrap guide"><a class="back" href="/">Trang chủ</a><p class="eyebrow">{tag}</p><h1>{headline}</h1><div class="tips">{body}</div>
{flat_width_answer + fit_tool if slug=="ao-thun" else ""}{further}</article>{related_videos}{original_links(item for item in videos if video_id(item) not in inline_videos and tag in item["Nhóm theo caption"].split(" / "))}""",poster=poster)

video_entries = {}
holiday_clips = {"7691706191306607880", "7691309652117638401", "7691362180528147730"}
for vid, (slug, title, tip, category) in WATCH_FEATURED.items():
    poster = vid if vid in inline_videos and (OUT / "media" / f"{vid}.jpg").is_file() else None
    player = f'<div class="watch-video"><div class="media">{video_player(vid)}{favorite_button(vid)}</div></div>' if vid in inline_videos else '<p class="empty">Video chưa thể phát trên trang này.</p>'
    holiday_cta = ""
    if STUDIO and vid in holiday_clips:
        destination = f"{HOLIDAY_EDIT}?src_video={vid}"
        holiday_cta = (f'<section class="watch-tip"><h2>Mua sắm cuối năm</h2>'
                       f'<p>Chọn theo nhu cầu và xem ảnh từng mẫu. Các mẫu mua sắm có thể khác trang phục trong video.</p>'
                       f'<a class="primary" href="{escape(destination, quote=True)}">Xem đầm, áo và set đồ cuối năm</a></section>')
    write(f"/{slug}/", f"{title} | Linh Nhi Mặc Đẹp", f"{title}. {tip}",
          f"""<article class="wrap watch"><a class="back" href="/#video-noi-bat">Video nổi bật</a>
<div class="watch-layout">{player}<div class="watch-copy"><p class="eyebrow">Video phối đồ</p><h1>{escape(title)}</h1>
<div class="guide-actions">{tiktok_link(CHANNEL + "/video/" + vid, "Xem clip gốc trên TikTok")}</div>
{purchase_panel(videos_by_id[vid])}{holiday_cta}<section class="watch-tip"><h2>Gợi ý khi xem</h2><p>{tip}</p>
<a class="secondary" href="/{category}/">Xem hướng dẫn phối đồ</a></section>
<p class="credit">Nguồn video: @linhnhi.2k04</p><a class="secondary" href="{CAMPAIGN_PATH}">Xem series Mặc đẹp không đoán size</a></div></div></article>""", poster=poster)
    if poster:
        fields = {
            "thumbnail_loc": f"{BASE}/media/{vid}.jpg",
            "title": title,
            "description": tip,
            "content_loc": f"{BASE}/media/{vid}.mp4",
        }
        video_entries[f"/{slug}/"] = "<video:video>" + "".join(
            f"<video:{key}>{xml_escape(value)}</video:{key}>" for key, value in fields.items()
        ) + "</video:video>"
urls = ["/", FLORAL_PATH, CAMPAIGN_PATH, HOLIDAY_PATH, *(f"/{values[0]}/" for values in GROUPS.values()), *(f"/{values[0]}/" for values in WATCH_FEATURED.values())]
write(SEASONAL, "Phối đồ Noel, Tết Dương lịch và Tết 2027 | NHI STUDIO",
      "Ba cách phối đồ nữ cho Noel, tiệc cuối năm và Tết 2027. Tham khảo màu sắc, dáng váy và cách chọn size.",
      f"""<article class="wrap guide"><a class="back" href="{"/" if STUDIO else "/nhi-studio/"}">NHI STUDIO</a>
<h1>Phối đồ Noel, Tết Dương lịch và Tết 2027</h1>
<div class="tips">
<section><h2>Noel: đỏ đô, trắng ngà và đen</h2><p>Chọn một món đỏ đô làm điểm nhấn rồi phối với giày hoặc túi đen. Nếu muốn dùng váy trắng ngà có hoa, thử áo khoác trơn và túi nhỏ cùng tông.</p><a href="{HOLIDAY_PATH}">Xem ba cách phối đồ Noel</a></section>
<section><h2>Tiệc năm mới: váy chấm bi và phụ kiện trơn</h2><p>Chọn túi và giày trùng với một màu trong họa tiết. Ướm chiều dài váy bằng chiếc bạn đang mặc vừa và xem đường eo lúc bước đi.</p><a href="/video-vay-nu/">Xem clip để hình dung phom váy</a></section>
<section><h2>Tết 2027: set đồ để mặc lại</h2><p>Mặc nguyên set khi đi chúc Tết. Cho buổi cà phê hôm sau, giữ chân váy hoặc quần và thay bằng áo trơn. Thử ngồi và bước vài bước để kiểm tra độ thoải mái.</p><a href="/set-do-nu/">Xem ba cách phối một set đồ</a></section>
{f'<section><h2>Khám phá món đồ cho dịp lễ</h2><p>Xem giá tham khảo và ảnh của từng mẫu trước khi mở TikTok Shop.</p><a href="{HOLIDAY_EDIT}">Xem đầm, áo và set đồ cuối năm</a></section>' if STUDIO else '<section><h2>Danh mục NHI STUDIO</h2><a href="https://nhistudio.onrender.com/cua-hang/">Khám phá sản phẩm từ Showcase</a></section>'}
</div></article>""")
urls.append(SEASONAL)
guide_images = {}
if STUDIO:
    (OUT / "ef78465a03bd4ce3bc840144563bd61e.txt").write_text("ef78465a03bd4ce3bc840144563bd61e", encoding="ascii")
    urls += ["/lookbook/", *build_storefront(OUT, BASE, guide_images=guide_images)]
else:
    build_storefront(OUT, BASE, preview=True)
guide_image = f"<image:image><image:loc>{xml_escape(BASE + '/media/cach-do-ngang-nguc-ao-50-cm.png')}</image:loc></image:image>"
def image_entries(path):
    return "".join(f"<image:image><image:loc>{xml_escape(src)}</image:loc></image:image>" for src in guide_images.get(path, ()))

(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(
    f"<url><loc>{xml_escape(BASE + url)}</loc>{image_entries(url)}{video_entries.get(url, '')}{guide_image if url == '/ao-thun/' else ''}</url>" for url in urls
) + "</urlset>", encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")


import csv
import re
from html import escape
from os import environ
from pathlib import Path
from urllib.parse import urlparse

BASE = (environ.get("RENDER_EXTERNAL_URL") or "https://linh-nhi-mac-dep.onrender.com").rstrip("/")
CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
OUT = Path("dist")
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
        ("Thử tách set với tủ đồ sẵn có", "Chọn một chiếc áo trơn mặc cùng phần dưới và một chiếc quần hoặc váy có sẵn mặc cùng áo của set. Nếu cả hai cách đều hợp, bạn có nhiều dịp để mặc lại."),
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

def nav(path):
    links = ['<a href="/#video">Video</a>'] if inline_videos else []
    for tag, (slug, *_rest) in GROUPS.items():
        current = ' aria-current="page"' if f'/{slug}/' == path else ''
        links.append(f'<a href="/{slug}/"{current}>{tag}</a>')
    return "".join(links)

def shell(path, title, desc, main):
    canonical = BASE + path
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN"><meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="/style.css"><script src="/site.js" defer></script></head>
<body><a class="skip" href="#noi-dung">Đến nội dung</a>
<header class="top"><div class="wrap bar"><a class="brand" href="/">Linh Nhi <i>Mặc Đẹp</i></a>
<nav aria-label="Danh mục">{nav(path)}</nav></div></header>
<main id="noi-dung">{main}</main>
<footer class="wrap foot"><a class="brand" href="/">Linh Nhi <i>Mặc Đẹp</i></a>
<a href="{CHANNEL}" target="_blank" rel="noopener">Kênh @linhnhi.2k04</a></footer>
</body></html>"""

def purchase_button(item):
    url = item["Link affiliate"].strip()
    if not url or not re.fullmatch(r"\d{19}", item.get("ID sản phẩm đã xác minh", "").strip()):
        return ""
    link = urlparse(url)
    assert link.scheme == "https" and link.hostname and link.hostname.endswith(".tiktok.com")
    return f'<a class="primary" href="{escape(url)}" rel="sponsored noopener" target="_blank">Xem sản phẩm trên TikTok Shop</a><p class="affiliate-note">Linh Nhi có thể nhận hoa hồng khi bạn mua qua liên kết này.</p>'

def cards(items):
    result = []
    for item in items:
        vid = video_id(item)
        featured = FEATURED.get(vid)
        if featured:
            slug, name, *_ = featured
            title = f'<a href="/{slug}/">{escape(name)}</a>'
        else:
            title = escape(item["Nhóm theo caption"])
        result.append(f"""<li class="card">{video_player(vid)}
<div class="card-heading"><h3>{title}</h3>{favorite_button(vid)}</div>{purchase_button(item)}</li>""")
    return '<ul class="cards">' + "".join(result) + "</ul>"

def video_player(vid):
    item = inline_videos[vid]
    featured = FEATURED.get(vid)
    name = featured[1] if featured else item["Nhóm theo caption"]
    poster = f' poster="/media/{vid}.jpg"' if (OUT / "media" / f"{vid}.jpg").is_file() else ""
    preload = "none" if poster else "metadata"
    return f"""<video class="inline-video" aria-label="{escape(name)}" controls playsinline preload="{preload}"{poster}>
<source src="/media/{vid}.mp4" type="video/mp4">
Trình duyệt hiện tại không hỗ trợ phát video MP4.</video>"""

def favorite_button(vid):
    return f"""<button type="button" class="favorite" aria-label="Yêu thích video" aria-pressed="false" data-favorite="{vid}"><span aria-hidden="true">♥</span></button>"""

def write(path, title, desc, content):
    target = OUT / path.lstrip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(shell(path, title, desc, content), encoding="utf-8")

tiles = "".join(f'<a class="tile" href="/{slug}/"><strong>{tag}</strong><span>{label}</span></a>'
                for tag, (slug, label, *_rest) in GROUPS.items())
featured_tiles = "".join(f'<li class="card">{video_player(vid)}<div class="card-heading"><h3><a href="/{slug}/">{escape(title)}</a></h3>{favorite_button(vid)}</div></li>'
                         for vid, (slug, title, *_) in FEATURED.items() if vid in inline_videos)
hero_id = next(iter(inline_videos), None)
hero_video = f'<div class="watch-video">{video_player(hero_id)}{favorite_button(hero_id)}</div>' if hero_id else '<div class="feature-words" aria-hidden="true">Linh<br><i>Nhi</i></div>'
featured_section = f'<section class="wrap section" aria-labelledby="video-noi-bat"><h2 id="video-noi-bat">Video nổi bật</h2><ul class="cards">{featured_tiles}</ul></section>' if featured_tiles else ""
video_section = f'<section id="video" class="wrap section"><h2>Video phối đồ</h2>{cards(inline_videos.values())}</section>' if inline_videos else ""
write("/", "Linh Nhi Mặc Đẹp | Video phối đồ và chọn size",
      "Tham khảo cách chọn áo thun, áo nữ, váy, áo khoác và set đồ cùng Linh Nhi.",
      f"""<section class="wrap hero"><div><h1>Mặc đẹp<br><i>mỗi ngày.</i></h1>
<p>Khám phá video quần áo của Linh Nhi, xem cách phối và chọn size trước khi mua.</p>
<a class="primary" href="#danh-muc">Khám phá danh mục</a></div><div class="feature">
{hero_video}</div></section>
{featured_section}
<section class="wrap section" aria-labelledby="danh-muc"><h2 id="danh-muc">Bạn đang tìm gì?</h2><div class="tiles">{tiles}</div></section>
{video_section}""")
for tag, (slug, label, headline, tips) in GROUPS.items():
    matching = [item for item in inline_videos.values() if tag in item["Nhóm theo caption"].split(" / ")]
    body = "".join(f'<section><h2>{title}</h2><p>{detail}</p></section>' for title, detail in tips)
    related_videos = f'<section class="wrap section"><h2>Video {tag.lower()}</h2>{cards(matching)}</section>' if matching else ""
    description = f"{headline}. Tham khảo các điểm cần kiểm tra trước khi mua."
    if matching:
        description += f" Xem video {tag.lower()} của Linh Nhi."
    write(f"/{slug}/", f"{headline} | Linh Nhi Mặc Đẹp", description,
          f"""<article class="wrap guide"><a class="back" href="/">Trang chủ</a><h1>{headline}</h1>{body}</article>
{related_videos}""")

for vid, (slug, title, tip, category) in FEATURED.items():
    player = f'<div class="watch-video">{video_player(vid)}{favorite_button(vid)}</div>' if vid in inline_videos else ""
    write(f"/{slug}/", f"{title} | Linh Nhi Mặc Đẹp", f"{title}. {tip}",
          f"""<article class="wrap watch"><a href="/{category}/">Danh mục</a><h1>{escape(title)}</h1>
{player}
{purchase_button(videos_by_id[vid])}
<h2>Gợi ý khi xem</h2><p>{tip}</p><a href="/{category}/">Xem thêm hướng dẫn chọn và phối đồ</a></article>""")
urls = ["/", *(f"/{values[0]}/" for values in GROUPS.values()), *(f"/{values[0]}/" for values in FEATURED.values())]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}{url}</loc></url>" for url in urls) + "</urlset>", encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")

"""NHI STUDIO static storefront. Only curator-approved catalog rows are public."""
import json
from datetime import datetime
from html import escape
from pathlib import Path
from shutil import copytree, rmtree
from zoneinfo import ZoneInfo

from scripts.sync_studio_catalog import public_row

SHOP = "/cua-hang/"
CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
DISCLOSURE = ("NHI STUDIO tuyển chọn sản phẩm, không trực tiếp bán hàng. "
              "Bạn hoàn tất giao dịch trên TikTok Shop. Nhi có thể nhận hoa hồng qua liên kết tiếp thị.")
LOOKS = [
    ("01 · OCCASION", "Đầm hoa cho dịp đặc biệt", "Chọn màu túi để không lấn át phần hoa trên đầm.", "linh-nhi-cover.webp", "/dam-sinh-nhat-trang-phoi-tui-mau-gi/"),
    ("02 · CLASSIC", "Chấm bi cho buổi hẹn", "Xem phom váy và đường eo khi Linh Nhi di chuyển.", "7691706191306607880.jpg", "/video-vay-nu/"),
    ("03 · EVERYDAY", "Áo đen phối quần sáng", "Một công thức phối đồ đơn giản cho những ngày bận rộn.", "7691647235691498760.jpg", "/video-ao-thun/"),
]
GUIDES = [("Dresses", "Chọn dáng váy", "/vay-nu/"), ("Tops", "Chọn ngang áo", "/ao-thun/"),
          ("Sets", "Tách set để mặc lại", "/set-do-nu/")]


def e(value):
    return escape(str(value), quote=True)


def eligible(out, row):
    try:
        checked = public_row(row, datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date(), out.resolve().parent)
        return checked == row
    except (TypeError, ValueError, KeyError, AttributeError):
        return False


def catalog(out):
    source = Path("studio-catalog.json")
    if not source.is_file():
        return []
    data = json.loads(source.read_text(encoding="utf-8"))
    if data.get("version") != 1 or not isinstance(data.get("products"), list):
        raise ValueError("Expected catalog version 1 and a products array")
    rows = [row for row in data["products"] if eligible(out, row)]
    if any(len({r[key] for r in rows}) != len(rows) for key in ("slug", "id", "affiliate_url")):
        raise ValueError("Duplicate public SKU, slug, or link")
    return rows


def product_path(row):
    return SHOP + row["slug"] + "/"


def price(row):
    p = row.get("price_vnd")
    return f"{p:,}".replace(",", ".") + " ₫" if type(p) is int and p > 0 else ""


def image(src, alt="", attrs=""):
    return f'<img src="{e(src)}" alt="{e(alt)}" {attrs}>'


def tags(base, title, desc, path, picture="/studio/logo.svg"):
    return f"""<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(base + path)}"><link rel="icon" href="/studio/logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="NHI STUDIO">
<meta property="og:locale" content="vi_VN"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(base + path)}">
<meta property="og:image" content="{e(base + picture)}"><meta name="twitter:card" content="summary_large_image">"""


def page(base, title, desc, path, body, picture="/studio/logo.svg", noindex=False):
    meta = tags(base, title, desc, path, picture)
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{meta}{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<link rel="stylesheet" href="/studio/studio.css"><script src="/studio/studio.js" defer></script>
</head><body><a class="skip" href="#content" lang="en">Skip to content</a>
<div class="edition" lang="en">FASHION DISCOVERY <span> · </span> VIETNAM</div>
<header class="mast"><div class="frame mast-inner">
<a class="wordmark" href="/" aria-label="NHI STUDIO home" lang="en">NHI STUDIO<span>STYLE YOUR EVERYDAY</span></a>
<nav aria-label="Main navigation" lang="en"><a href="/cua-hang/">Shop</a><a href="/lookbook/">Lookbook</a><a href="/#style-guides">Style Guides</a><a href="/da-luu/">Saved <small data-save-count>0</small></a></nav>
</div></header><main id="content">{body}</main>
<footer class="foot"><div class="frame foot-grid"><div><a class="wordmark" href="/" lang="en">NHI STUDIO<span>STYLE YOUR EVERYDAY</span></a><p>Gợi ý phối đồ và chọn trang phục phù hợp hơn cho mỗi ngày.</p></div>
<div><a href="/cua-hang/" lang="en">Shop</a><a href="/lookbook/" lang="en">Lookbook</a><a href="{CHANNEL}" target="_blank" rel="noopener">TikTok @linhnhi.2k04</a></div>
<div><strong lang="en">Affiliate disclosure</strong><p>{DISCLOSURE}</p><p><a href="/about/" lang="en">About</a> · <a href="/privacy/" lang="en">Privacy</a></p></div>
</div></footer></body></html>"""


def store_page(out, path, content):
    dest = out / path.lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def look_cards():
    return "".join(f"""<article><a class="photo" href="{href}">{image('/media/'+img,title,'loading="lazy" decoding="async" width="720" height="1280"')}</a>
<span class="kicker" lang="en">{label}</span><h3><a href="{href}">{title}</a></h3><p>{desc}</p></article>"""
                   for label, title, desc, img, href in LOOKS)


def product_cards(rows):
    result = []
    for row in rows:
        primary = row["images"][0]
        p = price(row)
        link = product_path(row)
        search = " ".join([row["title"], row["category"], row["shop"], row["description"]])
        result.append(f"""<article class="product" data-product="{e(row['slug'])}" data-search="{e(search)}" data-category="{e(row['category'])}" data-price="{row.get('price_vnd') if p else ''}" data-date="{row['verified_at']}">
<a class="photo" href="{link}">{image(primary['src'],primary['alt'],'loading="lazy" decoding="async"')}</a>
<p class="kicker">{e(row['shop'])}</p><h3><a href="{link}">{e(row['title'])}</a></h3>
{f'<p class="price">{p}</p>' if p else ''}
<button type="button" data-save="{e(row['slug'])}" aria-pressed="false" lang="en" hidden>Save</button></article>""")
    return "".join(result)


def build_storefront(out, base):
    copytree("studio-assets", out / "studio", dirs_exist_ok=True)
    rows = catalog(out)
    shop_output = out / SHOP.strip("/")
    if shop_output.is_dir():
        rmtree(shop_output)  # Only generated storefront pages, never source media.
    saves = "/da-luu/"
    heroimg = '/media/linh-nhi-cover.webp'
    guides = "".join(f'<a href="{href}"><span class="kicker" lang="en">{kind}</span><strong>{title}</strong><span class="arrow-ne" aria-hidden="true"></span></a>'
                     for kind, title, href in GUIDES)
    featured = (f'<div class="tiles">{product_cards(rows[:6])}</div>' if rows else
                 '<p>Chưa có sản phẩm nào đủ dữ liệu và liên kết đã xác minh để giới thiệu. Bạn có thể xem phom từ lookbook và tham khảo cách chọn size trước.</p>')
    home = f"""<section class="hero frame">
<div class="hero-copy"><p class="kicker" lang="en">THE EVERYDAY EDIT · VOL. 01</p>
<h1 lang="en">Style your<br><em>everyday.</em></h1><p>Chọn đồ theo dịp, xem phom qua clip thật và tìm cảm hứng từ những món bạn đã có.</p>
<div class="actions"><a class="pill solid" href="{SHOP}" lang="en">Explore the shop <span class="arrow-ne" aria-hidden="true"></span></a><a class="line" href="/lookbook/" lang="en">View lookbook</a></div></div>
<figure class="hero-photo">{image(heroimg, 'Linh Nhi mặc đầm trắng ngà đính hoa hồng nhạt', 'width="720" height="1280" fetchpriority="high"')}
<figcaption lang="en">LOOKBOOK / 01 <span>STYLE INSPIRATION</span></figcaption></figure></section>
<section class="frame block" id="video-noi-bat"><div class="section-head"><div><p class="kicker" lang="en">THE LOOKBOOK</p><h2>Ba cách lên đồ</h2></div><a class="line" href="/lookbook/#video" lang="en">All videos</a></div><div class="tiles" id="video">{look_cards()}</div></section>
<section class="frame block" id="featured"><div class="section-head"><div><p class="kicker" lang="en">THE STUDIO SHOP</p><h2>Chọn lọc từ TikTok Shop</h2></div><a class="line" href="{SHOP}" lang="en">Shop directory</a></div>{featured}</section>
<section class="guide-band" id="style-guides"><div class="frame block"><p class="kicker" lang="en">THE FIT NOTES</p><h2>Chọn đồ theo cách bạn mặc</h2><div class="guide-grid">{guides}</div></div></section>"""
    store_page(out, "/", page(base, "NHI STUDIO | Thời trang nữ và bí quyết phối đồ", "Khám phá thời trang nữ cùng NHI STUDIO: lookbook của Linh Nhi, hướng dẫn chọn size và các sản phẩm TikTok Shop có liên kết đã xác minh.", "/", home, heroimg))
    cats = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in sorted({r["category"] for r in rows}))
    controls = f"""<form class="filters" data-filters lang="en" hidden>
<label>Search<input name="search" type="search" placeholder="Search by name or shop"></label>
<label>Category<select name="category"><option value="">All categories</option>{cats}</select></label>
<label>Sort by<select name="sort"><option value="">Studio picks</option><option value="latest">Latest checked</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select></label>
</form>"""
    grid = f'<div class="tiles" data-grid>{product_cards(rows)}</div>' if rows else ""
    empty = """<div class="empty"><p class="kicker" lang="en">CURATION IN PROGRESS</p><h2>Danh mục đang được kiểm tra</h2>
<p>Studio chỉ đăng sản phẩm khi nguồn hình ảnh và liên kết tiếp thị được xác minh. Trong lúc đó, bạn có thể xem các video phối đồ hoặc học cách so size.</p>
<div class="actions"><a class="pill solid" href="/lookbook/" lang="en">View lookbook</a><a class="line" href="/#style-guides" lang="en">Read style guides</a></div></div>"""
    shop = f"""<section class="frame listing"><p class="kicker" lang="en">THE SHOP DIRECTORY</p><h1 lang="en">Shop the edit.</h1><p>{DISCLOSURE}</p>
{controls if rows else ''}<p data-count role="status" aria-live="polite" lang="en"></p>
{grid or empty}</section>"""
    store_page(out, SHOP, page(base, "Shop | NHI STUDIO", "Danh mục thời trang nữ tại NHI STUDIO. Chỉ đăng liên kết đã được xác minh.", SHOP, shop, heroimg, noindex=not rows))
    saved = f"""<section class="frame listing" data-saved><p class="kicker" lang="en">YOUR SELECTION</p><h1 lang="en">Saved items.</h1><p>Danh sách lưu trên trình duyệt này, không cần tài khoản.</p><p data-count role="status" lang="en">No saved products yet.</p>{grid}<a class="line" href="{SHOP}" lang="en">Back to shop</a></section>"""
    store_page(out, saves, page(base, "Saved | NHI STUDIO", "Các món bạn đã lưu trên trình duyệt này.", saves, saved, heroimg, noindex=True))
    about = f"""<article class="frame listing"><p class="kicker" lang="en">OUR STUDIO</p><h1 lang="en">About NHI STUDIO</h1>
<p>NHI STUDIO là lookbook và cẩm nang chọn đồ nữ của Linh Nhi. Xem cách phối từ video gốc, đối chiếu số đo với một món đang mặc vừa và kiểm tra thông tin với người bán trước khi đặt.</p>
<h2 lang="en">How it works</h2><p>{DISCLOSURE}</p><p>Studio không giữ hàng, nhận tiền, giao hàng hay xử lý đơn. Kiểm tra giá cuối cùng, vận chuyển và đổi trả trên TikTok Shop.</p>
<h2 lang="en">Contact</h2><p>Kết nối với Linh Nhi tại <a href="{CHANNEL}" rel="noopener">@linhnhi.2k04</a>.</p></article>"""
    privacy = """<article class="frame listing"><p class="kicker" lang="en">SITE INFORMATION</p><h1 lang="en">Privacy</h1>
<p>Bạn không cần đăng ký tài khoản để dùng website. Các món đã lưu được ghi trong bộ nhớ của trình duyệt trên thiết bị này; bạn có thể xóa chúng bằng cách bỏ lưu từng món hoặc xóa dữ liệu trang web trong trình duyệt.</p>
<h2 lang="en">Analytics</h2><p>Bản này không dùng công cụ phân tích khách truy cập. Nhà cung cấp máy chủ có thể xử lý thông tin kỹ thuật cần thiết để phục vụ trang.</p>
<h2 lang="en">External links</h2><p>Khi mở TikTok hoặc TikTok Shop, bạn chuyển sang dịch vụ do TikTok điều hành. Hoạt động bên đó tuân theo chính sách riêng tư của TikTok.</p></article>"""
    store_page(out, "/about/", page(base, "About | NHI STUDIO", "Về lookbook, cách chọn đồ và tiếp thị liên kết tại NHI STUDIO.", "/about/", about, heroimg))
    store_page(out, "/privacy/", page(base, "Privacy | NHI STUDIO", "Cách website sử dụng bộ nhớ trình duyệt và liên kết bên ngoài.", "/privacy/", privacy, heroimg))
    for row in rows:
        path = product_path(row)
        p = price(row)
        images = "".join(image(m["src"], m["alt"], 'loading="lazy" decoding="async"' if n else 'fetchpriority="high"') for n, m in enumerate(row["images"]))
        options = "".join(f'<p><strong lang="en">{label}:</strong> {e(", ".join(vals))}</p>'
                          for field, label in [("colors", "Colors"), ("sizes", "Sizes")]
                          if isinstance(vals := row.get(field), list) and vals and all(isinstance(x, str) and x.strip() for x in vals))
        rating = row.get("rating")
        rating_count = row.get("rating_count")
        review = f'<p><strong>{rating:g}/5</strong> · {rating_count} đánh giá trên TikTok Shop</p>' if type(rating) in (int,float) and 0 < rating <= 5 and type(rating_count) is int and rating_count > 0 else ""
        product = f"""<article class="frame listing"><a class="line" href="{SHOP}" lang="en">Back to shop</a>
<div class="detail"><div class="gallery">{images}</div><section class="info">
<p class="kicker">{e(row['category'])} · {e(row['shop'])}</p><h1>{e(row['title'])}</h1><p>{e(row['description'])}</p>
{f'<p class="price">{p}</p><p>Giá ghi nhận khi kiểm tra. Xem giá hiện tại và tồn kho trên TikTok Shop.</p>' if p else ''}
{review}{options}<p lang="en">Last checked: <time datetime="{row['verified_at']}">{row['verified_at']}</time></p>
<div class="actions"><a class="pill solid" href="{e(row['affiliate_url'])}" rel="sponsored noopener noreferrer" target="_blank" data-affiliate-verified="{row['verified_at']}" lang="en" hidden>View on TikTok Shop</a>
<button type="button" data-save="{e(row['slug'])}" aria-pressed="false" lang="en" hidden>Save</button></div><p class="disclosure">{DISCLOSURE}</p></section></div></article>"""
        store_page(out, path, page(base, row["title"] + " | NHI STUDIO", row["description"], path, product, row["images"][0]["src"]))
    return ["/about/", "/privacy/"] + ([SHOP, *(product_path(row) for row in rows)] if rows else [])

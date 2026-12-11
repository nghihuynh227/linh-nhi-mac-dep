"""NHI STUDIO static storefront. Only curator-approved catalog rows are public."""
import json
import re
from datetime import date, datetime, timedelta
from hashlib import sha256
from html import escape
from pathlib import Path
from shutil import copytree, rmtree
from zoneinfo import ZoneInfo

from scripts.sync_studio_catalog import public_row

SHOP = "/cua-hang/"
ASSETS = Path(__file__).resolve().parent / "studio-assets"
STYLE_VERSION = sha256((ASSETS / "studio.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ASSETS / "studio.js").read_bytes()).hexdigest()[:10]
SHOWCASE = "https://vt.tiktok.com/ZS95GW4FkT9we-RwPFq/"
SPOTLIGHT = ("1736642498967340286", "1733457601077151497", "1731775935398119150",
             "1735005563217348251", "1737418395297416335")

CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
DISCLOSURE = "This site contains affiliate links. Checkout takes place on TikTok Shop."
SEASONAL = "/phoi-do-le-tet/"
LOOKS = [
    ("01 · OCCASION", "Đầm hoa cho dịp đặc biệt", "Chọn màu túi để không lấn át phần hoa trên đầm.", "linh-nhi-cover.webp", "/dam-sinh-nhat-trang-phoi-tui-mau-gi/"),
    ("02 · CLASSIC", "Chấm bi cho buổi hẹn", "Xem phom váy và đường eo khi Linh Nhi di chuyển.", "7691706191306607880.jpg", "/video-vay-nu/"),
    ("03 · EVERYDAY", "Áo đen phối quần sáng", "Một công thức phối đồ đơn giản cho những ngày bận rộn.", "7691647235691498760.jpg", "/video-ao-thun/"),
]
GUIDES = [("Dresses", "Chọn dáng váy", "/vay-nu/"), ("Tops", "Cách đo ngang áo", "/ao-thun/"),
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


def showcase_rows(verified):
    source = Path("studio-showcase.json")
    if not source.is_file():
        return verified
    snapshot = json.loads(source.read_text(encoding="utf-8"))
    facts = json.loads(Path("studio-product-facts.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in verified}
    seen = set()
    rows = []
    today = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    for listing in snapshot["products"]:
        sku = listing["id"]
        record = facts.get(sku, {})
        row = {**listing, **by_id.get(sku, {}), "slug": listing["slug"]}
        row["shown_in_showcase"] = True
        row["description"] = by_id.get(sku, {}).get("description", record.get("guidance", ""))
        row["showcase_date"] = snapshot["observed_date"]
        if not row.get("affiliate_url") and date.fromisoformat(row["showcase_date"]) < today - timedelta(days=7):
            row.pop("price_vnd", None)
        rating_date = record.get("verified_at")
        if rating_date and date.fromisoformat(rating_date) >= today - timedelta(days=14):
            for field in ("rating", "rating_count", "displayed_variant", "sold_display"):
                if field in record:
                    row[field] = record[field]
        rows.append(row)
        seen.add(sku)
    rows.extend(row for row in verified if row["id"] not in seen)
    rank = {sku: index for index, sku in enumerate(SPOTLIGHT)}
    return sorted(rows, key=lambda row: (not row.get("affiliate_url"), rank.get(row["id"], len(rank))))


def showcase_link(sku=""):
    return (f'<a class="pill solid" href="{SHOWCASE}" rel="sponsored noopener noreferrer" '
            f'target="_blank" data-outbound="showcase" data-product-id="{e(sku)}">View Showcase</a>')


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
<link rel="stylesheet" href="/studio/studio.css?v={STYLE_VERSION}"><script src="/studio/studio.js?v={SCRIPT_VERSION}" defer></script>
</head><body><a class="skip" href="#content" lang="en">Skip to content</a>
<header class="mast"><div class="frame mast-inner">
<a class="wordmark" href="/" aria-label="NHI STUDIO home" lang="en">NHI STUDIO<span>STYLE YOUR EVERYDAY</span></a>
<nav aria-label="Main navigation" lang="en"><a href="/cua-hang/">Shop</a><a href="/cua-hang/?category=Dresses">Dresses</a><a href="/lookbook/">Lookbook</a><a href="{SEASONAL}">Seasonal</a><a href="/da-luu/">Saved <small data-save-count>0</small></a></nav>
</div></header><main id="content">{body}</main>
<footer class="foot"><div class="frame foot-grid"><div><a class="wordmark" href="/" lang="en">NHI STUDIO<span>STYLE YOUR EVERYDAY</span></a><p>Gợi ý phối đồ và chọn trang phục phù hợp hơn cho mỗi ngày.</p></div>
<div><a href="/cua-hang/" lang="en">Shop</a><a href="/lookbook/" lang="en">Lookbook</a><a href="{CHANNEL}" target="_blank" rel="noopener">TikTok @linhnhi.2k04</a></div>
<div><p lang="en">{DISCLOSURE}</p><p><a href="/about/" lang="en">About</a> · <a href="/privacy/" lang="en">Privacy</a></p></div>
</div></footer></body></html>"""


def store_page(out, path, content):
    dest = out / path.lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def look_cards():
    return "".join(f"""<article><a class="photo" href="{href}">{image('/media/'+img,title,'loading="lazy" decoding="async" width="720" height="1280"')}</a>
<span class="kicker" lang="en">{label}</span><h3><a href="{href}">{title}</a></h3><p>{desc}</p></article>"""
                   for label, title, desc, img, href in LOOKS)


def linked_data(base, row):
    path = product_path(row)
    url = base + path
    breadcrumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": label, "item": link}
            for position, (label, link) in enumerate(
                [("NHI STUDIO", base + "/"), ("Shop", base + SHOP), (row["title"], url)], 1)
        ],
    }
    product = {
        "@type": "Product",
        "name": row["title"],
        "description": row["description"],
        "sku": row["id"],
        "url": url,
    }
    if row["images"]:
        product["image"] = [base + image["src"] for image in row["images"]]
    if row.get("rating") and row.get("rating_count"):
        product["aggregateRating"] = {
            "@type": "AggregateRating",
            "ratingValue": row["rating"],
            "ratingCount": row["rating_count"],
        }
    payload = {"@context": "https://schema.org", "@graph": [breadcrumbs, product]}
    safe_json = json.dumps(payload, ensure_ascii=False).replace("<", chr(92) + "u003c")
    return f'<script type="application/ld+json">{safe_json}</script>'


def buy_link(row):
    url = row.get("affiliate_url")
    if not url:
        return ""
    return (
        f'<a class="pill solid" href="{e(url)}" rel="sponsored noopener noreferrer" target="_blank" '
        f'data-affiliate-verified="{e(row["verified_at"])}" data-outbound="affiliate" '
        f'data-product-id="{e(row["id"])}" lang="en" hidden>Shop on TikTok</a>'
    )


def product_cards(rows):
    result = []
    for row in rows:
        primary = row["images"][0] if row["images"] else None
        photo = f'<a class="photo" href="{product_path(row)}">{image(primary["src"],primary["alt"],"loading=lazy decoding=async")}</a>' if primary else ""
        p = price(row)
        link = product_path(row)
        search = " ".join([row["title"], row["category"], row["shop"], row["description"]])
        result.append(f"""<article class="product" data-product="{e(row['slug'])}" data-search="{e(search)}" data-category="{e(row['category'])}" data-price="{row.get('price_vnd') if p else ''}" data-date="{row['verified_at']}">
{photo}
<p class="kicker">{e(row['shop'])}</p><h3><a href="{link}">{e(row['title'])}</a></h3>
{f'<p class="price">{p}</p>' if p else ''}
<div class="actions">{buy_link(row)}<button type="button" data-save="{e(row['slug'])}" aria-pressed="false" lang="en" hidden>Save</button></div></article>""")
    return "".join(result)


def build_storefront(out, base, preview=False):
    copytree(ASSETS, out / "studio", dirs_exist_ok=True)
    rows = showcase_rows(catalog(out))
    mount = "/nhi-studio" if preview else ""
    shop_output = out / (mount + SHOP).strip("/")

    def publish(path, title, desc, body, picture, noindex=False):
        markup = page(base, title, desc, mount + path, body, picture, noindex or preview)
        if preview:
            # Catalog routes live under the preview. Guides and media are shared with the existing site.
            markup = re.sub(r'href="(/(?:cua-hang/|da-luu/|about/|privacy/)[^"]*|/(?:#[^"]*)?)"',
                            lambda match: f'href="{mount}{match.group(1)}"', markup)
            markup = markup.replace('href="/lookbook/#video"', 'href="/#video"')
            markup = markup.replace('href="/lookbook/"', 'href="/#video"')
        store_page(out, mount + path, markup)

    if shop_output.is_dir():
        rmtree(shop_output)  # Only generated storefront pages, never source media.
    saves = "/da-luu/"
    heroimg = '/media/linh-nhi-cover.webp'
    guides = "".join(f'<a href="{href}"><span class="kicker" lang="en">{kind}</span><strong>{title}</strong><span class="arrow-ne" aria-hidden="true"></span></a>'
                     for kind, title, href in [*GUIDES, ("Seasonal", "Phối đồ dịp lễ Tết", SEASONAL)])
    categories = "".join(
        f'<a class="collection" href="{SHOP}?category={name}#catalog" data-category-link="{name}"><span>{name}</span>'
        '<span class="arrow-ne" aria-hidden="true"></span></a>'
        for name in ("Dresses", "Tops", "Sets")
        if any(row["category"] == name for row in rows)
    )
    featured_rows = [row for row in rows if row["images"] and row.get("affiliate_url")][:6]
    featured = (f'<section class="frame block" id="featured"><div class="section-head">'
                f'<h2>Featured products</h2><a class="line" href="{SHOP}">Shop all</a></div>'
                f'<div class="tiles">{product_cards(featured_rows)}</div></section>' if featured_rows else "")
    home = f"""<section class="hero frame" lang="en">
<div class="hero-copy">
<h1>Style your<br><em>everyday.</em></h1>
<p>Discover women’s fashion and outfit inspiration, curated by Linh Nhi.</p>
<div class="actions"><a class="pill solid" href="{SHOP}">Shop the edit <span class="arrow-ne" aria-hidden="true"></span></a><a class="line" href="/lookbook/">View lookbook</a></div></div>
<figure class="hero-photo">{image(heroimg, 'Linh Nhi wearing an ivory floral dress', 'width="720" height="1280" fetchpriority="high"')}</figure></section>
<section class="frame block collection-block" lang="en" aria-labelledby="collections-title">
<div class="section-head"><h2 id="collections-title">Shop by category</h2><a class="line" href="{SHOP}">View all</a></div>
<div class="collections">{categories}</div></section>
{featured}
<section class="frame block lookbook-block" id="video-noi-bat"><div class="section-head" lang="en"><h2>Style inspiration</h2><a class="line" href="/lookbook/#video">View lookbook</a></div><div class="tiles" id="video">{look_cards()}</div></section>
<section class="guide-band" id="style-guides"><div class="frame block"><h2 lang="en">Fit &amp; styling guides</h2><div class="guide-grid">{guides}</div></div></section>"""
    publish("/", "NHI STUDIO | Thời trang nữ và bí quyết phối đồ", "Khám phá lookbook của Linh Nhi, hướng dẫn chọn size và gợi ý phối đồ theo dịp.", home, heroimg)
    cats = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in sorted({r["category"] for r in rows}))
    controls = f"""<form class="filters" data-filters lang="en" hidden>
<label>Search<input name="search" type="search" placeholder="Search by name or shop"></label>
<label>Category<select name="category"><option value="">All categories</option>{cats}</select></label>
<label>Sort by<select name="sort"><option value="">Studio picks</option><option value="latest">Latest checked</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select></label>
</form>"""
    grid = f'<div class="tiles" id="catalog" data-grid>{product_cards(rows)}</div>' if rows else ""
    empty = """<div class="empty"><p class="kicker" lang="en">CURATION IN PROGRESS</p><h2>Danh mục đang được kiểm tra</h2>
<p>Studio chỉ đăng sản phẩm khi nguồn hình ảnh và liên kết tiếp thị được xác minh. Trong lúc đó, bạn có thể xem các video phối đồ hoặc học cách so size.</p>
<div class="actions"><a class="pill solid" href="/lookbook/" lang="en">View lookbook</a><a class="line" href="/#style-guides" lang="en">Read style guides</a></div></div>"""
    shop = f"""<section class="frame listing">
<div class="shop-header" lang="en"><h1>Shop the edit.</h1>{showcase_link()}</div>
<nav class="collections catalog-collections" aria-label="Shop categories" lang="en">
<a href="{SHOP}#catalog" data-category-link="">All</a>{categories}</nav>
{controls if rows else ''}<p data-count role="status" aria-live="polite" lang="en"></p>
{grid or empty}</section>"""
    publish(SHOP, "Shop | NHI STUDIO", "Danh mục thời trang nữ tại NHI STUDIO.", shop, heroimg, noindex=not rows)
    saved = f"""<section class="frame listing" data-saved><p class="kicker" lang="en">YOUR SELECTION</p><h1 lang="en">Saved items.</h1><p>Danh sách lưu trên trình duyệt này, không cần tài khoản.</p><p data-count role="status" lang="en">No saved products yet.</p>{grid}<a class="line" href="{SHOP}" lang="en">Back to shop</a></section>"""
    publish(saves, "Saved | NHI STUDIO", "Các món bạn đã lưu trên trình duyệt này.", saved, heroimg, noindex=True)
    about = f"""<article class="frame listing"><p class="kicker" lang="en">OUR STUDIO</p><h1 lang="en">About NHI STUDIO</h1>
<p>NHI STUDIO là lookbook và cẩm nang chọn đồ nữ của Linh Nhi. Xem cách phối từ video gốc, đối chiếu số đo với một món đang mặc vừa và kiểm tra thông tin với người bán trước khi đặt.</p>
<h2 lang="en">How it works</h2><p>{DISCLOSURE}</p><p>Studio không giữ hàng, nhận tiền, giao hàng hay xử lý đơn. Kiểm tra giá cuối cùng, vận chuyển và đổi trả trên TikTok Shop.</p>
<h2 lang="en">Contact</h2><p>Kết nối với Linh Nhi tại <a href="{CHANNEL}" rel="noopener">@linhnhi.2k04</a>.</p></article>"""
    privacy = """<article class="frame listing"><p class="kicker" lang="en">SITE INFORMATION</p><h1 lang="en">Privacy</h1>
<p>Bạn không cần đăng ký tài khoản để dùng website. Các món đã lưu được ghi trong bộ nhớ của trình duyệt trên thiết bị này; bạn có thể xóa chúng bằng cách bỏ lưu từng món hoặc xóa dữ liệu trang web trong trình duyệt.</p>
<h2 lang="en">Analytics</h2><p>Bản này không dùng công cụ phân tích khách truy cập. Nhà cung cấp máy chủ có thể xử lý thông tin kỹ thuật cần thiết để phục vụ trang.</p>
<h2 lang="en">External links</h2><p>Khi mở TikTok hoặc TikTok Shop, bạn chuyển sang dịch vụ do TikTok điều hành. Hoạt động bên đó tuân theo chính sách riêng tư của TikTok.</p></article>"""
    publish("/about/", "About | NHI STUDIO", "Về lookbook, cách chọn đồ và tiếp thị liên kết tại NHI STUDIO.", about, heroimg)
    publish("/privacy/", "Privacy | NHI STUDIO", "Cách website sử dụng bộ nhớ trình duyệt và liên kết bên ngoài.", privacy, heroimg)
    indexed = []
    for row in rows:
        path = product_path(row)
        p = price(row)
        images = "".join(
            f'<a href="{e(media["src"])}" target="_blank" rel="noopener" aria-label="{e(media["alt"])}">{image(media["src"], media["alt"], "loading=lazy" if index else "fetchpriority=high")}</a>'
            for index, media in enumerate(row["images"])
        )
        related = [other for other in rows if other["category"] == row["category"] and other["id"] != row["id"]][:4]
        related_section = f'<section class="frame block"><h2 lang="en">Related products</h2><div class="tiles">{product_cards(related)}</div></section>' if related else ""
        options = "".join(f'<p><strong lang="en">{label}:</strong> {e(", ".join(vals))}</p>'
                          for field, label in [("colors", "Colors"), ("sizes", "Sizes")]
                          if isinstance(vals := row.get(field), list) and vals and all(isinstance(x, str) and x.strip() for x in vals))
        rating = row.get("rating")
        rating_count = row.get("rating_count")
        review = f'<p><strong>{rating:g}/5</strong> · {rating_count} đánh giá trên TikTok Shop</p>' if type(rating) in (int,float) and 0 < rating <= 5 and type(rating_count) is int and rating_count > 0 else ""
        fact_lines = "".join(f'<p>{label} {e(row[key])}</p>'
                             for key, label in (("displayed_variant", "Phân loại hiển thị khi kiểm tra"),
                                                ("sold_display", "Lượt bán hiển thị trên TikTok Shop"))
                             if row.get(key))
        direct = row.get("affiliate_url")
        buy = buy_link(row)
        fallback = showcase_link(row["id"]) if not buy and row.get("shown_in_showcase") else ""
        route_note = "" if direct else (
            f'<p lang="en">Find product <strong>{row["id"]}</strong> in Linh Nhi’s Showcase. '
            'The link below opens the full Showcase.</p>'
        )
        gallery = f'<div class="gallery" aria-label="Product photos">{images}</div>' if images else ""
        detail_class = "detail" if images else "text-detail"
        checked_at = row.get("showcase_date", row["verified_at"])
        product = f"""<article class="frame listing"><a class="line" href="{SHOP}" lang="en">Back to shop</a>
<div class="{detail_class}">{gallery}<section class="info">
<p class="kicker">{e(row['category'])} · {e(row['shop'])}</p><h1>{e(row['title'])}</h1><p>{e(row['description'])}</p>
{f'<p class="price">{p}</p><p>Giá tham khảo tại thời điểm ghi nhận. Xem giá hiện tại và tồn kho trên TikTok Shop.</p>' if p else ''}
{review}{options}{fact_lines}<p lang="en">Catalog checked <time datetime="{checked_at}">{checked_at}</time></p>
{route_note}<div class="actions product-purchase">{buy}{fallback}
<button type="button" data-save="{e(row['slug'])}" aria-pressed="false" lang="en" hidden>Save</button>
<button type="button" data-share lang="en" hidden>Share</button><span aria-live="polite" data-share-result></span></div><p class="disclosure" lang="en">{DISCLOSURE}</p></section></div></article>
{related_section}{linked_data(base, row) if direct and not preview else ""}"""
        picture = row["images"][0]["src"] if row["images"] else "/studio/logo.svg"
        has_editorial = bool(row["description"])
        publish(path, row["title"] + " | NHI STUDIO", row["description"] or row["title"], product,
                picture, noindex=not (direct or has_editorial))
        if direct or has_editorial:
            indexed.append(path)

    return ["/about/", "/privacy/"] + ([SHOP, *indexed] if rows else [])

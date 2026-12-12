"""NHI STUDIO static storefront. Only curator-approved catalog rows are public."""
import json
import re
from datetime import date, datetime, timedelta
from hashlib import sha256
from html import escape
from os import environ
from pathlib import Path
from shutil import copytree, rmtree
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from scripts.sync_studio_catalog import fresh, public_row

SHOP = "/cua-hang/"
ASSETS = Path(__file__).resolve().parent / "studio-assets"
STYLE_VERSION = sha256((ASSETS / "studio.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ASSETS / "studio.js").read_bytes()).hexdigest()[:10]
SHOWCASE = "https://vt.tiktok.com/ZS95GW4FkT9we-RwPFq/"
SPOTLIGHT = ("1737253022294967707", "1733605124644308843", "1736948603545159498",
             "1737418395297416335", "1733457601077151497", "1736700384241288821",
             "1735005563217348251", "1737198603251844196", "1737273869090849904",
             "1737289758670882418")
CATEGORIES = {"Dresses": "Đầm & váy", "Tops": "Áo nữ", "Sets": "Set đồ",
              "Skirts": "Chân váy", "Outerwear": "Áo khoác", "Accessories": "Phụ kiện",
              "Bottoms": "Quần nữ", "Beauty": "Làm đẹp", "Other": "Khác"}
COLLECTIONS = {"suggested": "Gợi ý cho bạn", "new": "Mới lên kệ",
               "best": "Bán chạy", "recent": "Đã xem"}
CATEGORY_SLUGS = dict(zip(CATEGORIES, ("dam-vay", "ao-nu", "set-do", "chan-vay", "ao-khoac",
                                       "phu-kien", "quan-nu", "lam-dep", "khac")))
STYLES = {"du-tiec": ("Đồ dự tiệc", r"dự tiệc|dạ hội|tiệc đêm"),
          "cong-so": ("Thời trang công sở", r"công sở|đi làm"),
          "dao-pho": ("Đồ dạo phố", r"dạo phố|đi chơi")}
CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
DISCLOSURE = "Trang có liên kết tiếp thị. Đặt hàng và thanh toán trên TikTok Shop."
SEASONAL = "/phoi-do-le-tet/"
HOLIDAY_EDIT = "/goi-y-mua-sam-cuoi-nam/"
BABYDOLL_GUIDE = "/ao-babydoll-tay-phong-phoi-chan-vay-gi/"
BABYDOLL_PRODUCTS = (
    ("1733465756420900119", "Áo babydoll tay phồng MA329"),
    ("1729985492141705462", "Chân váy mini trơn V4"),
    ("1732118564684399723", "Chân váy chữ A DAZZI V03"),
    ("1734322298467354128", "Áo tay phồng cổ tàu Kimee KA832"),
    ("1735250198189999211", "Áo hai dây viền ren DAZZI A088"),
)
HOLIDAY_GROUPS = (
    ("Đầm đi tiệc Noel và tất niên", "Chọn theo dịp: váy chấm bi cho buổi gặp mặt, đầm gấm cho tiệc tối. Đo vòng eo và so chiều dài váy trước khi chọn cỡ.", "/video-vay-nu/",
     ("1736642498967340286", "1731775935398119150", "1737253022294967707", "1737418395297416335")),
    ("Áo dễ phối đi chơi cuối năm", "Phối áo raglan với quần jeans hoặc chọn áo len, cardigan cho buổi tối mát. So ngang ngực với chiếc áo đang mặc vừa.", "/video-ao-raglan-hong-meo/",
     ("1735005563217348251", "1733457601077151497", "1733605124644308843", "1737182989281952875")),
    ("Set đồ đi chơi Tết Dương lịch và Tết 2027", "Chọn set khi muốn phối nhanh. Nếu phần áo và chân váy có số đo khác nhau, hãy so cả hai với bảng của shop.", "/video-set-do-do-do/",
     ("1736948603545159498", "1736700384241288821", "1737198603251844196", "1737273869090849904")),
)
SAVED = "/da-luu/"
HERO = "/media/linh-nhi-cover.webp"
ICONS = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>',
    "heart": '<path d="M20.8 8.7c0 4.3-8.8 9.7-8.8 9.7S3.2 13 3.2 8.7a4.5 4.5 0 0 1 8.8-1.4 4.5 4.5 0 0 1 8.8 1.4Z"/>',
    "shop": '<rect x="4" y="8" width="16" height="12" rx="2"/><path d="M9 9V7a3 3 0 0 1 6 0v2"/>',
    "home": '<path d="m3 11 9-7 9 7M5 10v9h14v-9m-9 9v-5h4v5"/>',
    "grid": '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "zoom": '<circle cx="10" cy="10" r="6"/><path d="M10 7v6m-3-3h6m2 5 5 5"/>',
    "share": '<path d="M12 15V3m-4 4 4-4 4 4M6 11H4v9h16v-9h-2"/>',
    "close": '<path d="m6 6 12 12m0-12L6 18"/>',
    "expand": '<path d="M13 5h6v6m0-6-8 8M8 6H5v13h13v-3"/>',
}


def e(value):
    return escape(str(value), quote=True)


def today_vn():
    return datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()


def eligible(out, row):
    try:
        checked = public_row(row, today_vn(), out.resolve().parent, require_fresh=False)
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
    snapshot = json.loads(source.read_text(encoding="utf-8")) if source.is_file() else {"products": []}
    facts = json.loads(Path("studio-product-facts.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in verified}
    rows = {listing["id"]: {**listing, "shown_in_showcase": True} for listing in snapshot["products"]}
    today = today_vn()
    for sku in set(rows) | by_id.keys():
        listing = rows.get(sku, {})
        row = {**listing, **by_id.get(sku, {})}
        record = facts.get(sku, {})
        if not row.get("affiliate_url") and date.fromisoformat(listing["verified_at"]) < today - timedelta(days=7):
            row.pop("price_vnd", None)
        row.setdefault("description", record.get("guidance", ""))
        row["name"] = record.get("short_name") or (row["images"][0]["alt"] if row["images"] else row["title"])
        row["added_at"] = record.get("added_at", row.get("published_at", row["verified_at"]))
        if product_date := record.get("verified_at"):
            if date.fromisoformat(product_date) >= today - timedelta(days=14):
                for field in ("rating", "rating_count", "displayed_variant", "sold_display", "list_price_vnd"):
                    if field in record:
                        row[field] = record[field]
        for field in ("material", "size_chart", "color_photos", "trending_rank_7d"):
            if field in record:
                row[field] = record[field]
        rows[sku] = row
    rank = {sku: index for index, sku in enumerate(SPOTLIGHT)}
    return sorted(rows.values(), key=lambda row: (rank.get(row["id"], len(rank)), row["name"].casefold()))


def icon(name):
    return (f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def product_path(row):
    return SHOP + row["slug"] + "/"


def money(amount):
    return f'{amount:,}'.replace(",", ".") + " ₫" if type(amount) is int and amount > 0 else ""


def image(src, alt="", attrs=""):
    if src.startswith("https://"):
        attrs += ' referrerpolicy="no-referrer" width="800" height="800"'
    return f'<img src="{e(src)}" alt="{e(alt)}" {attrs}>'


def category_name(row):
    return CATEGORIES.get(row["category"], "Thời trang nữ")


def category_path(row):
    return f'{SHOP}?category={row["category"]}#san-pham'


def search_form():
    return f'''<form class="search" action="{SHOP}" method="get" role="search">
<label class="visually-hidden" for="shop-search">Tìm sản phẩm</label>{icon("search")}
<input type="search" id="shop-search" name="q" autocomplete="off" placeholder="Tìm đầm, áo, set đồ…">
<button type="submit">Tìm kiếm</button></form>'''


def analytics_setting(mount):
    value = environ.get("STUDIO_GA4_ID", "")
    return f' data-ga4="{value}"' if not mount and re.fullmatch(r"G-[A-Z0-9]{7,20}", value) else ""


def page(base, mount, path, title, desc, body, picture, noindex, kind):
    current_url = base + mount + path
    nav = [(SHOP, "Sản phẩm"), (f"{SHOP}?category=Dresses", "Đầm & váy"),
           (f"{SHOP}?category=Tops", "Áo nữ"), (f"{SHOP}?category=Sets", "Set đồ"),
           ("/lookbook/", "Phối đồ")]
    desktop = "".join(f'<a href="{e(href)}">{e(label)}</a>' for href, label in nav)
    mobile = [( "/", "Trang chủ", "home"), (SHOP, "Mua sắm", "grid"),
              ("/lookbook/", "Phối đồ", "shop"), (SAVED, "Yêu thích", "heart")]
    tabs = "".join(f'<a href="{href}"{(" aria-current=page" if path == href else "")}>{icon(symbol)}<span>{label}</span></a>'
                   for href, label, symbol in mobile)
    html = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(current_url)}"><link rel="icon" href="/studio/logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="NHI STUDIO">
<meta property="og:locale" content="vi_VN"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(current_url)}">
<meta property="og:image" content="{e(urljoin(base + "/", picture))}"><meta name="twitter:card" content="summary_large_image">
{'<meta name="robots" content="noindex,follow">' if noindex or mount else ''}
<link rel="stylesheet" href="/studio/studio.css?v={STYLE_VERSION}">
<script src="/studio/studio.js?v={SCRIPT_VERSION}" defer></script></head>
<body class="{kind}"{analytics_setting(mount)}><a class="skip" href="#noi-dung">Chuyển tới nội dung</a>
<header class="header"><div class="frame mast"><a class="wordmark" href="/" aria-label="NHI STUDIO, trang chủ">NHI<span> STUDIO</span></a>
{search_form()}<a class="head-wish" href="{SAVED}" aria-label="Sản phẩm yêu thích">{icon("heart")}<span>Yêu thích</span><small data-save-count hidden></small></a></div>
<nav class="frame main-nav" aria-label="Danh mục chính">{desktop}</nav></header>
<main id="noi-dung">{body}</main>
<footer class="footer"><div class="frame foot"><div><a class="wordmark" href="/">NHI<span> STUDIO</span></a><p>{DISCLOSURE}</p></div>
<nav aria-label="Thông tin cửa hàng"><a href="{SHOP}">Cửa hàng</a><a href="/about/">Giới thiệu</a>
<a href="/privacy/">Quyền riêng tư</a><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer">TikTok của Linh Nhi</a>
<a href="{SHOWCASE}" data-outbound="showcase" target="_blank" rel="sponsored noopener noreferrer">Gian hàng TikTok</a></nav></div></footer>
<nav class="mobile-nav" aria-label="Điều hướng điện thoại">{tabs}</nav></body></html>'''
    if mount:
        html = re.sub(r'(href|action)="(/(?:cua-hang/|da-luu/|about/|privacy/)[^"]*|/)"',
                      lambda m: f'{m[1]}="{mount}{m[2]}"', html)
        html = html.replace('href="/lookbook/"', 'href="/#video"')
    return html


def store_page(out, path, content):
    dest = out / path.lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def linked_data(base, row):
    path = product_path(row)
    product = {"@type": "Product", "name": row["name"], "description": row["description"],
               "sku": row["id"], "url": base + path, "image": [urljoin(base + "/", m["src"]) for m in row["images"]]}
    if row.get("rating") and row.get("rating_count"):
        product["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": row["rating"],
                                      "ratingCount": row["rating_count"]}
    trail = [("NHI STUDIO", base + "/"), ("Cửa hàng", base + SHOP), (row["name"], base + path)]
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": url}
        for i, (name, url) in enumerate(trail, 1)
    ]}
    payload = json.dumps({"@context": "https://schema.org", "@graph": [crumbs, product]}, ensure_ascii=False)
    return '<script type="application/ld+json">' + payload.replace("<", chr(92) + "u003c") + '</script>'


def sales(row):
    value = row.get("sold_display", "")
    if re.fullmatch(r"\d+(?:\.\d+)?K", value):
        return int(float(value[:-1]) * 1000)
    return int(value) if value.isdecimal() else 0


def rating_label(row):
    rating = row.get("rating")
    return str(rating).replace(".", ",") if type(rating) in (int, float) and 0 < rating <= 5 else ""


def product_meta(row, review_link=False):
    rating = rating_label(row)
    parts = []
    if rating:
        count = row.get("rating_count")
        label = f'<span class="star" aria-hidden="true">★</span> {rating}'
        if review_link and count:
            parts.append(f'<a href="#danh-gia">{label} · {format(count, ",").replace(",", ".")} đánh giá</a>')
        else:
            parts.append(f'<span aria-label="{rating} trên 5 sao">{label}</span>')
    if sales(row):
        sold = row["sold_display"]
        shown = sold[:-1].replace(".", ",") + " nghìn" if sold.endswith("K") else sold
        parts.append(f'<span>Đã bán {e(shown)}</span>')
    return f'<div class="product-meta">{"".join(parts)}</div>' if parts else ""


def price_markup(row):
    current = row.get("price_vnd")
    value = money(current)
    if not value:
        return ""
    previous = row.get("list_price_vnd")
    promo = money(previous) if type(previous) is int and previous > current else ""
    old_price = f'<del>{promo}</del>' if promo else ""
    return f'<div class="product-price"><strong>{value}</strong>{old_price}</div>'


def favorite(row, with_text=False):
    return (f'<button class="pc-wish{" wish-text" if with_text else ""}" type="button" aria-label="Yêu thích: {e(row["name"])}" '
            f'aria-pressed="false" data-save="{e(row["slug"])}" hidden>{icon("heart")}'
            f'{"<span>Yêu thích</span>" if with_text else ""}</button>')


def product_cards(rows):
    cards = []
    for row in rows:
        cover = row["images"][0]
        search = " ".join([row["name"], row["title"], row["shop"], category_name(row), row["description"]])
        cards.append(f'''<article class="product-card" data-card data-category="{e(row["category"])}"
data-search="{e(search)}" data-sold="{sales(row)}" data-added="{e(row["added_at"])}" data-price="{e(row.get("price_vnd", ""))}"
data-trend="{e(row.get("trending_rank_7d", ""))}" data-rating="{e(row.get("rating", ""))}"
data-colors="{e("|".join(row.get("colors", [])))}" data-slug="{e(row["slug"])}">
<a class="pc-link" href="{product_path(row)}">
<div class="pc-media">{image(cover["src"], cover["alt"], 'loading="lazy" decoding="async"')}</div>
<div class="pc-body"><p class="pc-shop">{e(row["shop"])}</p><h3>{e(row["name"])}</h3>
{price_markup(row)}{product_meta(row)}</div></a>{favorite(row)}</article>''')
    return "".join(cards)


def category_tiles(rows):
    names = ("Dresses", "Tops", "Sets")
    by_category = {key: next((row for row in rows if row["category"] == key), None) for key in names}
    labels = {"Dresses": "Dự tiệc & dạo phố", "Tops": "Dễ phối mỗi ngày", "Sets": "Phối sẵn cả bộ"}
    tiles = []
    for key, row in by_category.items():
        if row:
            m = row["images"][0]
            tiles.append(f'''<a class="category-tile" href="{category_path(row)}">
{image(m["src"], "", 'loading="lazy" decoding="async"')}
<div><strong>{CATEGORIES[key]}</strong><span>{labels[key]}</span></div>{icon("arrow")}</a>''')
    return f'<div class="category-tiles">{"".join(tiles)}</div>' if tiles else ""


def collection_nav(rows):
    groups = dict(COLLECTIONS)
    if any(row.get("trending_rank_7d") for row in rows):
        groups["trends"] = "Xu hướng 7 ngày"
    return '<nav class="collection-tabs" aria-label="Cách khám phá sản phẩm">' + "".join(
        f'<a href="{SHOP}?nhom={key}#san-pham" data-collection="{key}">{name}</a>'
        for key, name in groups.items()
    ) + '</nav>'


def style_items(rows, key):
    _, pattern = STYLES[key]
    return [row for row in rows if re.search(pattern, row["title"], re.IGNORECASE)]


def style_links(rows):
    links = "".join(f'<a href="/bo-suu-tap/{key}/">{e(label)}</a>' for key, (label, _) in STYLES.items()
                    if style_items(rows, key))
    return f'<nav class="collection-tabs" aria-label="Phong cách">{links}</nav>' if links else ""


def item_list_data(base, rows, path):
    items = [{"@type": "ListItem", "position": i, "url": base + product_path(row)}
             for i, row in enumerate(rows, 1)]
    payload = json.dumps({"@context": "https://schema.org", "@type": "ItemList",
                          "url": base + path, "itemListElement": items}, ensure_ascii=False)
    return '<script type="application/ld+json">' + payload.replace("<", chr(92) + "u003c") + '</script>'


def catalog_grid(rows, kind):
    filters = ""
    if kind == "shop":
        options = "".join(f'<option value="{key}">{e(label)}</option>' for key, label in CATEGORIES.items()
                          if any(r["category"] == key for r in rows))
        colors = sorted({color for row in rows for color in row.get("colors", [])}, key=str.casefold)
        color_options = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in colors)
        color_filter = f'<label>Màu sắc <select name="color"><option value="">Tất cả màu</option>{color_options}</select></label>' if colors else ""
        filters = f'''<div class="filters" data-filters hidden>
<label>Danh mục <select name="category"><option value="">Tất cả danh mục</option>{options}</select></label>
<label>Sắp xếp <select name="sort"><option value="">NHI chọn</option><option value="new">Mới lên kệ</option>
<option value="best">Bán chạy</option><option value="low">Giá thấp đến cao</option>
<option value="high">Giá cao đến thấp</option></select></label>
<label>Khoảng giá <select name="budget"><option value="">Tất cả mức giá</option>
<option value="0-100000">Dưới 100.000 ₫</option><option value="100000-250000">100.000–249.999 ₫</option>
<option value="250000-500000">250.000–499.999 ₫</option><option value="500000-">Từ 500.000 ₫</option>
</select></label>{color_filter}
<label>Đánh giá <select name="rating"><option value="">Tất cả</option><option value="4">Từ 4 sao</option>
<option value="4.5">Từ 4,5 sao</option></select></label></div>'''
    return (f'{filters}<p class="results" data-results aria-live="polite" hidden></p>'
            f'<div class="product-grid" data-grid data-mode="{kind}">{product_cards(rows)}</div>'
            '<p class="empty" data-empty hidden></p><button type="button" class="secondary more-products" data-more hidden>Xem thêm sản phẩm</button>')


def gallery(row):
    items = row["images"]
    if not items:
        return ""
    frames = "".join(
        f'<a href="{e(m["src"])}" class="pdp-main-img" rel="noreferrer" data-photo aria-label="Phóng to ảnh {i + 1}">'
        f'{image(m["src"], m["alt"], "fetchpriority=high" if i == 0 else "loading=lazy")}'
        f'<span class="zoom-hint">{icon("zoom")}<span>Phóng to</span></span></a>'
        for i, m in enumerate(items)
    )
    thumbs = ""
    if len(items) > 1:
        thumbs = '<div class="pdp-thumbs" aria-label="Chọn ảnh">' + "".join(
            f'<button type="button" class="pdp-thumb" aria-label="Xem ảnh {i+1}" data-thumb="{i}" hidden>'
            f'{image(m["src"], "", "loading=lazy")}</button>'
            for i, m in enumerate(items)
        ) + '</div>'
    return f'''<section class="pdp-gallery" aria-label="Hình ảnh sản phẩm" data-gallery>
<div class="photo-track">{frames}</div>{thumbs}
<dialog class="lightbox" aria-label="Ảnh sản phẩm phóng to">
<div class="lightbox-controls"><button type="button" data-zoom aria-pressed="false">Phóng to</button>
<button type="button" data-close aria-label="Đóng ảnh">{icon("close")}</button></div>
<div class="image-pan"><img alt=""></div></dialog></section>'''


def purchase(row):
    url = row.get("affiliate_url")
    if url and fresh(row["verified_at"], today_vn()):
        return (f'<div class="purchase"><a class="button buy" href="{e(url)}" target="_blank" '
                f'rel="sponsored noopener noreferrer" data-affiliate-verified="{e(row["verified_at"])}" '
                f'data-outbound="affiliate" data-product-id="{e(row["id"])}" hidden>'
                f'{icon("shop")} Mua ngay trên TikTok<span class="buy-price">{money(row.get("price_vnd"))}</span>{icon("expand")}</a>'
                f'<a class="button buy" href="{SHOWCASE}" data-buy-fallback hidden target="_blank" rel="sponsored noopener noreferrer">Xem gian hàng TikTok</a>'
                '<noscript><p>Bật JavaScript để kiểm tra liên kết mua hàng.</p></noscript></div>')
    if row.get("shown_in_showcase"):
        return (f'<div class="purchase"><a class="button buy" href="{SHOWCASE}" target="_blank" '
                f'rel="sponsored noopener noreferrer" data-outbound="showcase">{icon("shop")} Xem gian hàng TikTok</a></div>')
    return ""


def product_sizes(row):
    chart = row.get("size_chart", [])
    if not chart:
        return ""
    cells = "".join(f'<tr><th scope="row">{e(label)}</th><td>{e(chest)}</td><td>{e(length)}</td></tr>'
                    for label, chest, length in chart)
    return f'''<details class="pdp-panel" id="bang-size"><summary>Bảng kích thước</summary>
<p>Số đo áo do gian hàng công bố, đơn vị cm.</p><div class="table-wrap">
<table><thead><tr><th scope="col">Cỡ</th><th scope="col">Vòng ngực</th><th scope="col">Dài áo</th></tr></thead>
<tbody>{cells}</tbody></table></div></details>'''


def product_detail(row, ready):
    options = []
    for key, label in (("colors", "Màu sắc"), ("sizes", "Kích thước")):
        if values := row.get(key):
            matches = row.get("color_photos", {}) if key == "colors" else {}
            def choice(value):
                image_index = matches.get(value)
                attr = f' data-variant-photo="{image_index}"' if type(image_index) is int and 0 <= image_index < len(row["images"]) else ""
                return f'<li><button type="button" data-choice="{key}" aria-pressed="false"{attr}>{e(value)}</button></li>'
            chips = "".join(choice(value) for value in values)
            options.append(f'<div class="option" role="group" aria-label="{label}"><strong>{label}</strong><ul>{chips}</ul></div>')
    if not options and row.get("displayed_variant"):
        options.append(f'<p class="variant"><strong>Phân loại đã xem</strong> {e(row["displayed_variant"])}</p>')
    review = ""
    if rating_label(row) and row.get("rating_count"):
        review = f'''<details class="pdp-panel" id="danh-gia" open><summary>Đánh giá khách hàng</summary>
<p class="review-score"><span class="star" aria-hidden="true">★</span> {rating_label(row)} / 5</p>
<p>Tổng hợp {row["rating_count"]} lượt đánh giá trên TikTok Shop.</p></details>'''
    material = f'<p><strong>Chất liệu</strong> {e(row["material"])}</p>' if row.get("material") else ""
    info = f'<details class="pdp-panel" open><summary>Mô tả sản phẩm</summary><p>{e(row["description"])}</p>{material}</details>' if row["description"] else ""
    def words(title):
        return set(re.findall(r"\w{3,}", title.casefold()))
    anchors = words(row["name"])
    def similarity(candidate):
        overlap = len(anchors & words(candidate["name"]))
        same_shop = candidate["shop"].casefold() == row["shop"].casefold()
        return (-overlap, not same_shop, -sales(candidate))
    candidates = [r for r in ready if r["id"] != row["id"] and r["category"] == row["category"]]
    related = sorted(candidates, key=similarity)[:4]
    others = f'<section class="frame section related"><h2>Sản phẩm tương tự</h2><div class="product-grid">{product_cards(related)}</div></section>' if related else ""
    return f'''<div class="frame"><nav class="breadcrumb" aria-label="Đường dẫn"><a href="/">Trang chủ</a><span aria-hidden="true">/</span>
<a href="{category_path(row)}">{e(category_name(row))}</a><span aria-hidden="true">/</span><span>{e(row["name"])}</span></nav>
<article class="pdp-grid{' text-detail' if not row["images"] else ""}" data-detail-slug="{e(row["slug"])}">{gallery(row)}
<section class="pdp-info"><p class="pdp-shop">{e(row["shop"])}</p><h1>{e(row["name"])}</h1>
{product_meta(row, review_link=True)}{price_markup(row)}
{"<p class='price-note'>Giá tham khảo, xem giá hiện tại khi mua.</p>" if row.get("price_vnd") else ""}
<div class="variants">{"".join(options)}<p class="variant-feedback" data-variant-feedback aria-live="polite" hidden></p></div>{purchase(row)}
<div class="detail-actions">{favorite(row, True)}
<button class="secondary" type="button" data-share hidden>{icon("share")} Chia sẻ</button>
<span class="share-status" data-share-result role="status"></span></div>
<div class="pdp-panels">{info}{product_sizes(row)}{review}</div>
</section></article></div>{others}'''


def build_storefront(out, base, preview=False, guide_images=None):
    import dress_guide as dresses
    copytree(ASSETS, out / "studio", dirs_exist_ok=True)
    verified = catalog(out)
    rows = showcase_rows(verified)
    ready = [row for row in rows if row.get("affiliate_url") and row["images"]]
    mount = "/nhi-studio" if preview else ""
    shop_output = out / (mount + SHOP).strip("/")
    if shop_output.is_dir():
        rmtree(shop_output)

    def publish(path, title, desc, body, picture=HERO, noindex=False, kind=""):
        content = page(base, mount, path, title, desc, body, picture, noindex, kind)
        store_page(out, mount + path, content)

    hero = f'''<section class="frame hero"><div class="hero-copy"><p class="eyebrow">THỜI TRANG NỮ</p>
<h1>Đẹp theo cách <em>của bạn.</em></h1><p>Đầm dự tiệc, áo dễ phối và những set đồ Linh Nhi chọn cho tủ đồ của bạn.</p>
<a class="button" href="{SHOP}">Khám phá sản phẩm {icon("arrow")}</a></div>
<div class="hero-media">{image(HERO, 'Linh Nhi trong đầm hoa trắng', 'width="720" height="1280" fetchpriority="high"')}</div>
</section>'''
    categories = category_tiles(ready)
    cat_section = f'<section class="frame section categories"><h2>Mua theo danh mục</h2>{categories}</section>' if categories else ""
    holiday_link = f'<p><a class="see-all" href="{HOLIDAY_EDIT}">Đầm đi tiệc và set đồ cuối năm {icon("arrow")}</a></p>' if not preview else ""
    guide_link = ""
    if not preview:
        guide_link = (f'<p><a class="see-all" href="{BABYDOLL_GUIDE}">'
                      f'Áo babydoll tay phồng phối chân váy gì? {icon("arrow")}</a></p>')
        available = {row["id"]: row for row in ready if fresh(row["verified_at"], today_vn())}
        choices = dresses.picks(available)
        if choices:
            guide_link = f'<p><a class="see-all" href="{dresses.PATH}">{dresses.TITLE} {icon("arrow")}</a></p>' + guide_link
    home = f'''{hero}{cat_section}<section class="frame section" id="san-pham">
<div class="section-head"><h2>Khám phá sản phẩm</h2><a class="see-all" href="{SHOP}">Xem tất cả {icon("arrow")}</a></div>
{holiday_link}{guide_link}
{collection_nav(ready)}{style_links(ready)}{catalog_grid(ready, "home")}
</section>'''
    publish("/", "NHI STUDIO | Thời trang nữ và bí quyết phối đồ",
            "Khám phá đầm, áo và set đồ nữ do Linh Nhi tuyển chọn. Xem hình ảnh, giá và mua đúng sản phẩm trên TikTok Shop.", home)
    listing = f'''<section class="frame section listing" id="san-pham"><h1>Cửa hàng</h1>
{category_tiles(ready)}{guide_link}{collection_nav(ready)}{catalog_grid(ready, "shop")}</section>'''
    publish(SHOP, "Cửa hàng thời trang nữ | NHI STUDIO", "Tìm đầm, áo nữ và set đồ có ảnh, giá và liên kết mua trên TikTok Shop.",
            listing, noindex=not ready)
    saved = f'''<section class="frame section listing"><h1>Sản phẩm yêu thích</h1>
{catalog_grid(ready, "saved")}<a class="see-all" href="{SHOP}">Khám phá cửa hàng {icon("arrow")}</a></section>'''
    publish(SAVED, "Sản phẩm yêu thích | NHI STUDIO", "Các sản phẩm bạn đã lưu.", saved, noindex=True)
    about = f'''<article class="frame section prose"><h1>Về NHI STUDIO</h1>
<p>Linh Nhi tuyển chọn các mẫu thời trang nữ và chia sẻ cách phối đồ, chọn dáng và so kích thước.</p>
<h2>Cách mua</h2><p>{DISCLOSURE} Kiểm tra giá cuối cùng, phí vận chuyển và đổi trả với gian hàng.</p>
<h2>Kết nối với Linh Nhi</h2><p><a href="{CHANNEL}" rel="noopener noreferrer">@linhnhi.2k04 trên TikTok</a></p></article>'''
    privacy = '''<article class="frame section prose"><h1>Quyền riêng tư</h1>
<p>Danh sách yêu thích và các mẫu vừa xem được lưu trên trình duyệt của thiết bị này. Bạn có thể xóa dữ liệu trang web bất cứ lúc nào.</p>
<section data-analytics-settings hidden><h2>Đo lường truy cập</h2><p>Cho phép gửi số liệu về lượt vào trang, xem sản phẩm và bấm mua qua Google Analytics.</p>
<button class="secondary" type="button" data-analytics-toggle aria-pressed="false">Cho phép đo lường</button></section>
<h2>Mua hàng trên TikTok Shop</h2><p>Khi mở liên kết mua, bạn chuyển sang dịch vụ do TikTok điều hành. Hoạt động trên TikTok tuân theo chính sách riêng tư của nền tảng này.</p></article>'''
    publish("/about/", "Giới thiệu | NHI STUDIO", "Về cửa hàng thời trang nữ của Linh Nhi.", about)
    publish("/privacy/", "Quyền riêng tư | NHI STUDIO", "Cách trang sử dụng dữ liệu trình duyệt và liên kết bên ngoài.", privacy)
    indexed = []
    if not preview:
        if choices:
            body = dresses.render(choices, product_path, image, price_markup, DISCLOSURE)
            publish(dresses.PATH, dresses.TITLE + " | NHI STUDIO", dresses.DESC,
                    body + item_list_data(base, choices, dresses.PATH), choices[0]["images"][0]["src"])
            indexed.append(dresses.PATH)
            if guide_images is not None:
                guide_images[dresses.PATH] = [urljoin(base, r["images"][0]["src"]) for r in choices]
        guide_products = [
            {**available[sku], "title": title}
            for sku, title in BABYDOLL_PRODUCTS if sku in available
        ]
        guide_title = "Áo babydoll tay phồng phối chân váy gì?"
        guide_desc = "Cách phối áo babydoll tay phồng với chân váy chữ A hoặc chân váy mini trơn, mẹo chọn chiều dài và các mẫu tham khảo."
        guide_body = f'''<article class="frame section prose">
<p><a href="{SHOP}">Cửa hàng</a> / Gợi ý phối đồ</p>
<h1>{guide_title}</h1>
<p>Nếu mặc áo babydoll có tay phồng và thân xòe, hãy thử chân váy chữ A ít chi tiết. Khi đứng thẳng, để gấu váy lộ dưới gấu áo. Khi ngồi, kiểm tra lại chiều dài trước khi chọn mẫu ngắn.</p>
<h2>Đi cà phê: áo tay phồng và chân váy chữ A</h2>
<p>Váy chữ A trơn hoặc có họa tiết nhỏ giúp cân bằng phần tay phồng. Phối giày búp bê và túi nhỏ. Nếu áo có nơ ở ngực, thử đeo túi bên hông để dây túi ít đè lên nơ.</p>
<h2>Đi chơi: áo babydoll và chân váy mini trơn</h2>
<p>Nếu áo có thân dài, đặt áo và váy đang mặc vừa cạnh nhau để ướm trước. Nếu phần váy lộ quá ít, chọn váy dài hơn một chút. Mang sneaker khi định đi bộ nhiều.</p>
<h2>Đổi phong cách với cùng chân váy</h2>
<p>Thử áo tay phồng cổ tàu nếu thích chi tiết nơ và ren, hoặc áo hai dây viền ren phối cardigan mỏng khi muốn phần vai gọn hơn. Các món được bán riêng.</p>
<h2>Kiểm tra trước khi đặt</h2>
<p>Đo vòng eo tại vị trí cạp váy và so chiều dài với một chiếc váy bạn đang mặc vừa. Xem ảnh đúng màu, bảng size, giá và tồn kho ngay trên TikTok Shop.</p>
<p>{DISCLOSURE}</p></article>'''
        if guide_products:
            guide_body += (f'<section class="frame section"><h2>Các mẫu để bạn đối chiếu</h2>'
                           f'{catalog_grid(guide_products, "related")}</section>')
            guide_body += item_list_data(base, guide_products, BABYDOLL_GUIDE)
        publish(BABYDOLL_GUIDE, guide_title + " | NHI STUDIO", guide_desc, guide_body,
                guide_products[0]["images"][0]["src"] if guide_products else HERO)
        indexed.append(BABYDOLL_GUIDE)
        holiday_groups = []
        holiday_items = []
        for label, tip, clip, ids in HOLIDAY_GROUPS:
            products = [available[sku] for sku in ids if sku in available]
            if not products:
                continue
            holiday_items.extend(products)
            holiday_groups.append(f'''<section class="frame section">
<h2>{e(label)}</h2><p>{e(tip)}</p>
<p><a class="see-all" href="{clip}">Xem video gợi ý phối đồ {icon("arrow")}</a>. Video minh họa cách phối.</p>
{catalog_grid(products, "related")}</section>''')
        if holiday_items:
            heading = "Đầm đi tiệc và set đồ cuối năm"
            desc = "Gợi ý đầm Noel, áo đi chơi cuối năm và set đồ Tết 2027. Xem ảnh, giá tham khảo và liên kết mua từng mẫu trên TikTok Shop."
            campaign = f'<header class="frame section"><h1>{heading}</h1><p>{desc}</p><p>{DISCLOSURE}</p></header>'
            publish(HOLIDAY_EDIT, heading + " | NHI STUDIO", desc,
                    campaign + "".join(holiday_groups) + item_list_data(base, holiday_items, HOLIDAY_EDIT),
                    holiday_items[0]["images"][0]["src"])
            indexed.append(HOLIDAY_EDIT)
        else:
            publish(HOLIDAY_EDIT, "Đầm đi tiệc và set đồ cuối năm | NHI STUDIO", "Đầm và set đồ nữ tại NHI STUDIO.",
                    f'<section class="frame section"><h1>Đầm đi tiệc và set đồ cuối năm</h1><p><a href="{SHOP}">Xem cửa hàng</a></p></section>',
                    noindex=True)
        sections = [
            (f"/danh-muc/{CATEGORY_SLUGS[key]}/", label, [r for r in ready if r["category"] == key])
            for key, label in CATEGORIES.items()
        ] + [(f"/bo-suu-tap/{key}/", label, style_items(ready, key)) for key, (label, _) in STYLES.items()]
        for path, label, products in sections:
            if not products:
                continue
            desc = f"{label} tại NHI STUDIO. Xem hình ảnh, giá tham khảo và liên kết mua trên TikTok Shop."
            content = (f'<section class="frame section listing" id="san-pham"><h1>{e(label)}</h1>'
                       f'<p class="results">{e(desc)}</p>{catalog_grid(products, "shop")}</section>')
            publish(path, f"{label} | NHI STUDIO", desc, content + item_list_data(base, products, path),
                    products[0]["images"][0]["src"])
            indexed.append(path)
    for row in rows:
        path = product_path(row)
        should_index = bool(row.get("affiliate_url") or row["description"])
        picture = row["images"][0]["src"] if row["images"] else "/studio/logo.svg"
        body = product_detail(row, ready)
        if not preview and any(row["id"] == sku for sku, _ in BABYDOLL_PRODUCTS):
            body += f'<aside class="frame section" aria-label="Gợi ý phối đồ">{guide_link}</aside>'
        if row.get("affiliate_url") and not preview:
            body += linked_data(base, row)
        publish(path, row["title"] + " | NHI STUDIO", row["description"] or row["title"],
                body, picture, noindex=not should_index, kind="is-product")
        if should_index:
            indexed.append(path)
    return ["/about/", "/privacy/"] + ([SHOP, *indexed] if rows else [])

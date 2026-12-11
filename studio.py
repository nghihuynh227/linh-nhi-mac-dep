"""NHI STUDIO static storefront. Only curator-approved catalog rows are public."""
import json
import re
from datetime import date, datetime, timedelta
from hashlib import sha256
from html import escape
from pathlib import Path
from shutil import copytree, rmtree
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from scripts.sync_studio_catalog import public_row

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
              "Skirts": "Chân váy", "Outerwear": "Áo khoác", "Accessories": "Phụ kiện"}
COLLECTIONS = {"suggested": "Gợi ý cho bạn", "new": "Mới lên kệ",
               "best": "Bán chạy", "trends": "Xu hướng phối đồ"}
CHANNEL = "https://www.tiktok.com/@linhnhi.2k04"
DISCLOSURE = "Trang có liên kết tiếp thị. Đặt hàng và thanh toán trên TikTok Shop."
SEASONAL = "/phoi-do-le-tet/"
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
    snapshot = json.loads(source.read_text(encoding="utf-8")) if source.is_file() else {"products": []}
    facts = json.loads(Path("studio-product-facts.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in verified}
    rows = {listing["id"]: {**listing, "shown_in_showcase": True} for listing in snapshot["products"]}
    today = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    for sku in set(rows) | by_id.keys():
        listing = rows.get(sku, {})
        row = {**listing, **by_id.get(sku, {})}
        record = facts.get(sku, {})
        if not row.get("affiliate_url") and date.fromisoformat(listing["verified_at"]) < today - timedelta(days=7):
            row.pop("price_vnd", None)
        row.setdefault("description", record.get("guidance", ""))
        row["name"] = record.get("short_name") or (row["images"][0]["alt"] if row["images"] else row["title"])
        row["added_at"] = record.get("added_at", row["verified_at"])
        if product_date := record.get("verified_at"):
            if date.fromisoformat(product_date) >= today - timedelta(days=14):
                for field in ("rating", "rating_count", "displayed_variant", "sold_display", "list_price_vnd"):
                    if field in record:
                        row[field] = record[field]
        for field in ("material", "size_chart"):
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
<body class="{kind}"><a class="skip" href="#noi-dung">Chuyển tới nội dung</a>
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
data-trend="{int(sales(row) >= 2000)}" data-slug="{e(row["slug"])}">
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


def collection_nav():
    return '<nav class="collection-tabs" aria-label="Bộ sưu tập">' + "".join(
        f'<a href="{SHOP}?nhom={key}#san-pham" data-collection="{key}">{name}</a>'
        for key, name in COLLECTIONS.items()
    ) + '</nav>'


def catalog_grid(rows, kind):
    filters = ""
    if kind == "shop":
        options = "".join(f'<option value="{key}">{e(label)}</option>' for key, label in CATEGORIES.items()
                          if any(r["category"] == key for r in rows))
        filters = f'''<div class="filters" data-filters hidden>
<label>Danh mục <select name="category"><option value="">Tất cả danh mục</option>{options}</select></label>
<label>Sắp xếp <select name="sort"><option value="">NHI chọn</option><option value="new">Mới lên kệ</option>
<option value="best">Bán chạy</option><option value="low">Giá thấp đến cao</option>
<option value="high">Giá cao đến thấp</option></select></label></div>'''
    return (f'{filters}<p class="results" data-results aria-live="polite" hidden></p>'
            f'<div class="product-grid" data-grid data-mode="{kind}">{product_cards(rows)}</div>'
            '<p class="empty" data-empty hidden></p>')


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
    if url := row.get("affiliate_url"):
        return (f'<div class="purchase"><a class="button buy" href="{e(url)}" target="_blank" '
                f'rel="sponsored noopener noreferrer" data-affiliate-verified="{e(row["verified_at"])}" '
                f'data-outbound="affiliate" data-product-id="{e(row["id"])}" hidden>'
                f'{icon("shop")} Mua ngay trên TikTok {icon("expand")}</a>'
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
            chips = "".join(f'<li>{e(value)}</li>' for value in values)
            options.append(f'<div class="option"><strong>{label}</strong><ul>{chips}</ul></div>')
    if not options and row.get("displayed_variant"):
        options.append(f'<p class="variant"><strong>Phân loại đã xem</strong> {e(row["displayed_variant"])}</p>')
    review = ""
    if rating_label(row) and row.get("rating_count"):
        review = f'''<details class="pdp-panel" id="danh-gia" open><summary>Đánh giá khách hàng</summary>
<p class="review-score"><span class="star" aria-hidden="true">★</span> {rating_label(row)} / 5</p>
<p>Tổng hợp {row["rating_count"]} lượt đánh giá trên TikTok Shop.</p></details>'''
    material = f'<p><strong>Chất liệu</strong> {e(row["material"])}</p>' if row.get("material") else ""
    info = f'<details class="pdp-panel" open><summary>Mô tả sản phẩm</summary><p>{e(row["description"])}</p>{material}</details>' if row["description"] else ""
    candidates = [r for r in ready if r["id"] != row["id"]]
    related = sorted(candidates, key=lambda r: r["category"] != row["category"])[:4]
    others = f'<section class="frame section related"><h2>Sản phẩm tương tự</h2><div class="product-grid">{product_cards(related)}</div></section>' if related else ""
    return f'''<div class="frame"><nav class="breadcrumb" aria-label="Đường dẫn"><a href="/">Trang chủ</a><span aria-hidden="true">/</span>
<a href="{category_path(row)}">{e(category_name(row))}</a><span aria-hidden="true">/</span><span>{e(row["name"])}</span></nav>
<article class="pdp-grid{' text-detail' if not row["images"] else ""}">{gallery(row)}
<section class="pdp-info"><p class="pdp-shop">{e(row["shop"])}</p><h1>{e(row["name"])}</h1>
{product_meta(row, review_link=True)}{price_markup(row)}
{"<p class='price-note'>Giá tham khảo, xem giá hiện tại khi mua.</p>" if row.get("price_vnd") else ""}
<div class="variants">{"".join(options)}</div>{purchase(row)}
<div class="detail-actions">{favorite(row, True)}
<button class="secondary" type="button" data-share hidden>{icon("share")} Chia sẻ</button>
<span class="share-status" data-share-result role="status"></span></div>
<div class="pdp-panels">{info}{product_sizes(row)}{review}</div>
</section></article></div>{others}'''


def build_storefront(out, base, preview=False):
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
    home = f'''{hero}{cat_section}<section class="frame section" id="san-pham">
<div class="section-head"><h2>Khám phá sản phẩm</h2><a class="see-all" href="{SHOP}">Xem tất cả {icon("arrow")}</a></div>
{collection_nav()}{catalog_grid(ready, "home")}
</section>'''
    publish("/", "NHI STUDIO | Thời trang nữ và bí quyết phối đồ",
            "Khám phá đầm, áo và set đồ nữ do Linh Nhi tuyển chọn. Xem hình ảnh, giá và mua đúng sản phẩm trên TikTok Shop.", home)
    listing = f'''<section class="frame section listing" id="san-pham"><h1>Cửa hàng</h1>
{category_tiles(ready)}{collection_nav()}{catalog_grid(ready, "shop")}</section>'''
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
<p>Danh sách yêu thích được lưu trên trình duyệt của thiết bị này. Bạn có thể bỏ lưu từng món hoặc xóa dữ liệu trang web.</p>
<h2>Mua hàng trên TikTok Shop</h2><p>Khi mở liên kết mua, bạn chuyển sang dịch vụ do TikTok điều hành. Hoạt động trên TikTok tuân theo chính sách riêng tư của nền tảng này.</p></article>'''
    publish("/about/", "Giới thiệu | NHI STUDIO", "Về cửa hàng thời trang nữ của Linh Nhi.", about)
    publish("/privacy/", "Quyền riêng tư | NHI STUDIO", "Cách trang sử dụng dữ liệu trình duyệt và liên kết bên ngoài.", privacy)
    indexed = []
    for row in rows:
        path = product_path(row)
        should_index = bool(row.get("affiliate_url") or row["description"])
        picture = row["images"][0]["src"] if row["images"] else "/studio/logo.svg"
        body = product_detail(row, ready)
        if row.get("affiliate_url") and not preview:
            body += linked_data(base, row)
        publish(path, row["title"] + " | NHI STUDIO", row["description"] or row["title"],
                body, picture, noindex=not should_index, kind="is-product")
        if should_index:
            indexed.append(path)
    return ["/about/", "/privacy/"] + ([SHOP, *indexed] if rows else [])

#!/usr/bin/env python3
"""Promote reviewed products into the static storefront; fail closed."""
import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "studio-catalog.json"
CATEGORIES = {"Dresses", "Tops", "Skirts", "Sets", "Outerwear", "Accessories", "Bottoms", "Beauty", "Other"}
ACCOUNT = "linhnhi.2k04"
PUBLIC_FIELDS = (
    "id", "slug", "title", "category", "description", "shop", "price_vnd",
    "rating", "rating_count", "colors", "sizes", "images",
    "asset_rights_verified", "affiliate_url", "verification_status",
    "attribution_channel", "verified_at", "published_at"
)
LINK_PATHS = {
    "vt.tiktok.com": r"/(?:[A-Za-z0-9_-]+/?)",
    "www.tiktok.com": r"/t/[A-Za-z0-9_-]+/?",
}

RIOHUB_IMAGE_HOSTS = {"p16-oec-sg.ibyteimg.com", "p16-oec-va.ibyteimg.com", "p19-oec-sg.ibyteimg.com"}


def fresh(value, today):
    d = date.fromisoformat(value)
    return today - timedelta(days=6) <= d <= today

def general_affiliate_matches(link, product_id):
    """Verify the public URL shape issued by RioHub for the given TikTok product."""
    try:
        url = urlsplit(link)
        if (len(link) > 1800 or url.scheme != "https" or url.netloc != "www.tiktok.com"
                or url.path != f"/view/product/{product_id}" or url.fragment):
            return False
        query = parse_qs(url.query, strict_parsing=True, max_num_fields=24)
        if (query.get("scene") != ["pdp"] or query.get("utm_source") != ["open_api"]
                or query.get("div_media_source") != ["affiliate"]
                or query.get("touch_point_product_id") != [product_id]
                or len(query.get("chain_key", [])) != 1):
            return False
        chain = json.loads(query["chain_key"][0])
        return (isinstance(chain, dict) and chain.get("t") == 1 and chain.get("sc") == "OPEN_API"
                and bool(re.fullmatch(r"[0-9]{25,45}", chain.get("k", ""))))
    except (TypeError, ValueError):
        return False


def public_row(row, today, root, *, require_fresh=True):
    if not isinstance(row, dict):
        raise ValueError("product must be an object")
    if row.get("verification_status") not in {"verified_creator", "creator_generated", "creator_batch_generated"} or row.get("attribution_channel") != "tiktok":
        raise ValueError("creator attribution not confirmed")
    if not all(isinstance(row.get(k), str) and row[k].strip() for k in ("id", "slug", "title", "category", "description", "shop", "affiliate_url", "verified_at")):
        raise ValueError("required product field missing")
    if not re.fullmatch(r"[0-9]{12,24}", row["id"]) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["slug"]):
        raise ValueError("invalid SKU or slug")
    if row["category"] not in CATEGORIES:
        raise ValueError("unrecognized category")
    url = urlsplit(row["affiliate_url"])
    if row["verification_status"] == "creator_batch_generated":
        if not general_affiliate_matches(row["affiliate_url"], row["id"]):
            raise ValueError("RioHub batch URL does not match the product")
    elif (url.scheme != "https" or url.netloc not in LINK_PATHS
          or not re.fullmatch(LINK_PATHS[url.netloc], url.path) or url.fragment or url.query):
        raise ValueError("not an approved TikTok short-link shape")
    if date.fromisoformat(row["verified_at"]) > today or (require_fresh and not fresh(row["verified_at"], today)):
        raise ValueError("verification stale or in the future")
    if "published_at" in row and date.fromisoformat(row["published_at"]) > today:
        raise ValueError("publication date is in the future")
    images = row.get("images")
    if not isinstance(images, list) or len(images) > 12:
        raise ValueError("invalid product images")
    result = {key: row[key] for key in PUBLIC_FIELDS if key in row}
    result["images"] = []
    for image in images:
        src, alt = image.get("src"), image.get("alt")
        if not isinstance(src, str) or not isinstance(alt, str) or not alt.strip():
            raise ValueError("product image requires a source and alt text")
        clean_image = {"src": src, "alt": alt}
        if image.get("source") == "riohub_affiliate":
            media = urlsplit(src)
            if (media.scheme != "https" or media.netloc not in RIOHUB_IMAGE_HOSTS or media.fragment
                    or not re.fullmatch(r"/tos-[a-z0-9-]+/[a-f0-9]{32}~tplv-[a-z0-9-]+-(?:origin-image\.image|resize-jpeg:800:800\.jpeg)", media.path)):
                raise ValueError("invalid RioHub affiliate image URL")
            clean_image["source"] = "riohub_affiliate"
        else:
            if row.get("asset_rights_verified") is not True:
                raise ValueError("product image rights not confirmed")
            if not re.fullmatch(r"/media/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(?:avif|webp|jpe?g|png)", src):
                raise ValueError("image must be an approved local media asset")
            if not (root / "dist" / src.lstrip("/")).is_file():
                raise ValueError("approved image file is missing")
        result["images"].append(clean_image)
    if "price_vnd" in row and (type(row["price_vnd"]) is not int or row["price_vnd"] <= 0):
        raise ValueError("invalid price")
    if "rating" in row and (type(row["rating"]) not in (int, float) or not 1 <= row["rating"] <= 5):
        raise ValueError("invalid rating")
    if "rating_count" in row and (type(row["rating_count"]) is not int or row["rating_count"] < 1):
        raise ValueError("invalid rating count")
    for key in ("colors", "sizes"):
        if key in row and (not isinstance(row[key], list) or not all(isinstance(v, str) and v.strip() for v in row[key])):
            raise ValueError("invalid variant list")
    return result

def normalize(data, *, reviewed, today, root, require_fresh=True):
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("products"), list):
        raise ValueError("expected catalog version 1")
    seen_ids, seen_slugs, seen_links, rows = set(), set(), set(), []
    for i, row in enumerate(data["products"], 1):
        try:
            if reviewed:
                e = row["review"]
                # A settled order is separate from the evidence that a standard Creator link was generated.
                link_ready = e.get("eligible_for_commission") is True
                if row.get("verification_status") == "creator_generated":
                    link_ready = (e.get("source") == "riohub_standard_product_link"
                                  and e.get("signed_in_creator_history_confirmed") is True)
                if row.get("verification_status") == "creator_batch_generated":
                    link_ready = (e.get("source") == "riohub_general_links"
                                  and e.get("signed_in_creator_batch_confirmed") is True
                                  and e.get("eligible_for_commission") is True)
                if (e["creator"] != ACCOUNT or e["destination_product_id"] != row.get("id") or
                        e["creator_ownership_confirmed"] is not True or not link_ready or
                        e["commission_settles_via"] != "tiktok" or e["in_stock"] is not True or
                        e["approved_for_publication"] is not True):
                    raise ValueError("review does not clear publication")
                for img in row.get("images", []):
                    approval_field = ("riohub_affiliate_photo_approved"
                                      if img.get("source") == "riohub_affiliate"
                                      else "exact_product_asset_rights_confirmed")
                    if e.get(approval_field) is not True:
                        raise ValueError("review does not approve the product image")
            clean = public_row(row, today, root, require_fresh=require_fresh)
            if clean["id"] in seen_ids or clean["slug"] in seen_slugs or clean["affiliate_url"] in seen_links:
                raise ValueError("duplicate SKU, slug, or link")
            if not reviewed and clean != row:
                raise ValueError("unexpected public field; never publish review or private data")
            seen_ids.add(clean["id"])
            seen_slugs.add(clean["slug"])
            seen_links.add(clean["affiliate_url"])
            rows.append(clean)
        except (KeyError, AttributeError, ValueError, TypeError) as error:
            raise ValueError(f"product row {i}: {error}") from error
    return {"version": 1, "products": sorted(rows, key=lambda row: row["id"])}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reviewed-input", type=Path, help="local private full snapshot of already reviewed products")
    ap.add_argument("--write", action="store_true", help="write only sanitized public fields")
    args = ap.parse_args()
    if args.write and not args.reviewed_input:
        ap.error("--write requires --reviewed-input")
    selected = args.reviewed_input or OUT
    try:
        clean = normalize(json.loads(selected.read_text()), reviewed=args.reviewed_input is not None, today=datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date(), root=ROOT)
        if args.write:
            temporary = OUT.with_suffix(".tmp")
            temporary.write_text(json.dumps(clean, ensure_ascii=False, indent=2) + "\n")
            temporary.replace(OUT)
    except (OSError, ValueError, TypeError) as error:
        print(f"Catalog blocked: {error}", file=sys.stderr)
        return 2
    print(f"Verified catalog: {len(clean['products'])} public products")
    return 0

if __name__ == "__main__":
    sys.exit(main())

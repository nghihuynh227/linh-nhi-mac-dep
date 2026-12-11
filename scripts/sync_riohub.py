#!/usr/bin/env python3
"""Refresh eligible affiliate products using the official RioHub creator API."""
import argparse
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from sync_showcase import TYPES
from sync_studio_catalog import ACCOUNT, OUT, ROOT, general_affiliate_matches, normalize

BASE = "https://riohub.vn/api/v1/partner/tiktok/affiliate"
REFRESH_AFTER = 5


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(key, path, *, query=None, payload=None):
    url = BASE + path + ("?" + urlencode(query) if query else "")
    headers = {"X-Riohub-Api-Key": key, "Accept": "application/json"}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    opener = build_opener(NoRedirect)
    for attempt in range(3):
        try:
            with opener.open(Request(url, data=body, headers=headers), timeout=25) as response:
                data = json.load(response)
            break
        except HTTPError as error:
            retry_after = error.headers.get("Retry-After", "3")
            retry_wait = int(retry_after) if retry_after.isdecimal() else 90
            if error.code != 429 or attempt == 2 or retry_wait > 30:
                raise ValueError(f"RioHub {path}: HTTP {error.code}") from None
            time.sleep(max(3, retry_wait))
    if data.get("creator_username", "").lower() != ACCOUNT:
        raise ValueError(f"Unexpected Creator in RioHub response for {path}")
    return data


def qualifies(product):
    status = product.get("status") or {}
    return (product.get("source") == "AFFILIATE"
            and status.get("added_status") == "ADDED"
            and status.get("inventory_status") == "IN_STOCK"
            and status.get("is_hidden") is False
            and status.get("review_status") == "APPROVED"
            and float((product.get("commission") or {}).get("rate", 0)) > 0
            and bool(product.get("main_images")))


def can_keep_link(row, today):
    return bool(row and date.fromisoformat(row["verified_at"]) > today - timedelta(days=REFRESH_AFTER))


def fetch_snapshot(key, existing, today):
    page_token, seen, products = None, set(), []
    while True:
        query = {"creator_username": ACCOUNT, "origin": "SHOWCASE", "page_size": 20}
        if page_token:
            query["page_token"] = page_token
        data = request(key, "/showcase/products", query=query)
        products.extend(data["products"])
        page_token = data.get("next_page_token")
        if not page_token:
            if len(products) != int(data["total_count"]):
                raise ValueError("Showcase changed during pagination; retry the full sync")
            break
        if page_token in seen:
            raise ValueError("Repeated Showcase page token")
        seen.add(page_token)
    ids = [p["id"] for p in products if qualifies(p) and not can_keep_link(existing.get(p["id"]), today)]
    links = []
    for offset in range(0, len(ids), 50):
        batch = ids[offset:offset + 50]
        result = request(key, "/general-links", payload={"creator_username": ACCOUNT, "product_ids": batch})
        returned = result["links"]
        if not {item["material_id"] for item in returned} <= set(batch):
            raise ValueError("RioHub returned a product outside the requested batch")
        links.extend(returned)
    return {"creator_username": ACCOUNT, "products": products, "links": links, "complete": True}


def short_title(title):
    local = re.sub(r"^\s*(?:\[[^\]]{1,35}\]\s*|MỞ BÁN\s*[-:]?\s*|Hàng Sẵn\s*[-:]?\s*)+", "", title, flags=re.I)
    local = re.split(r"\s+(?:–|—|\|)\s+|,\s+", local, maxsplit=1)[0].strip() or title
    return re.sub(r"\s+\S+$", "", local[:69]).rstrip(" -,") + "…" if len(local) > 72 else local


def merge_snapshot(snapshot, existing, today, root=ROOT):
    if snapshot.get("creator_username", "").lower() != ACCOUNT or not snapshot.get("products"):
        raise ValueError("Missing inventory or unexpected Creator")
    if not isinstance(snapshot.get("complete"), bool):
        raise ValueError("Specify whether the Showcase snapshot is complete")
    prechecked = set(snapshot.get("playground_eligible_ids", []))
    if prechecked and snapshot.get("complete"):
        raise ValueError("An eligible-only Playground export is a partial inventory snapshot")
    links = {}
    for record in snapshot["links"]:
        sku, url = record["material_id"], record["sharing_link"]
        if sku in links or not general_affiliate_matches(url, sku):
            raise ValueError(f"Duplicate or invalid batch link for {sku}")
        links[sku] = url
    rows = {} if snapshot["complete"] else dict(existing)
    skimmed, failures, seen = 0, 0, set()
    for p in snapshot["products"]:
        sku = p["id"]
        if sku in seen:
            raise ValueError(f"Duplicate Showcase product: {sku}")
        seen.add(sku)
        if not (sku in prechecked if prechecked else qualifies(p)):
            rows.pop(sku, None)
            skimmed += 1
            continue
        old = existing.get(sku, {})
        if not can_keep_link(old, today) and sku not in links:
            if old:
                rows[sku] = old
            failures += 1
            continue
        title = p["title"].strip()
        shop = p.get("shop", {}).get("name", "").strip()
        category = old.get("category") or next((name for name, pattern in TYPES if re.search(pattern, title, re.I)), "Other")
        incoming = [{"src": img["url"], "alt": short_title(title), "source": "riohub_affiliate"}
                    for img in p["main_images"][:5]]
        gallery = old.get("images", incoming) if len(old.get("images", [])) >= len(incoming) else incoming
        row = {**old, "id": sku, "slug": old.get("slug", f"san-pham-{sku}"), "title": old.get("title", title),
               "shop": old.get("shop", shop), "category": category, "description": old.get("description", title),
               "images": gallery, "attribution_channel": "tiktok", "published_at": old.get("published_at", old.get("verified_at", today.isoformat()))}
        price = p.get("price", {})
        observed_price = price.get("platform_discount_price") or price.get("seller_discount_price") or {}
        if (observed_price.get("currency") == "VND" and str(observed_price.get("minimum_amount", "")).isdigit()
                and int(observed_price["minimum_amount"]) > 0 and (not old or old.get("verified_at") != today.isoformat())):
            row["price_vnd"] = int(observed_price["minimum_amount"])
        if not can_keep_link(old, today):
            row.update(affiliate_url=links[sku], verification_status="creator_batch_generated", verified_at=today.isoformat())
        rows[sku] = row
    clean = normalize({"version": 1, "products": list(rows.values())}, reviewed=False, today=today,
                      root=root, require_fresh=False)
    return clean, skimmed, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Use a saved official API response instead of API credentials")
    parser.add_argument("--catalog", type=Path, default=OUT)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    today = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    try:
        existing = {r["id"]: r for r in json.loads(args.catalog.read_text())["products"]}
        if args.snapshot:
            data = json.loads(args.snapshot.read_text())
        else:
            key = os.environ.get("RIOHUB_API_KEY")
            if not key:
                raise ValueError("RIOHUB_API_KEY is absent; use the authenticated Playground and --snapshot")
            data = fetch_snapshot(key, existing, today)
        catalog, excluded, failed = merge_snapshot(data, existing, today)
        if args.write:
            tmp = args.catalog.with_suffix(".tmp")
            tmp.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")
            tmp.replace(args.catalog)
    except (KeyError, ValueError, OSError, URLError) as error:
        print(f"RioHub sync blocked: {error}", file=sys.stderr)
        return 2
    print(f"Catalog: {len(catalog['products'])}; ineligible in snapshot: {excluded}; link refresh pending: {failed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

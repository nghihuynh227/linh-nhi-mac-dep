"""Private read-only TikTok Shop reconciliation via RioHub, never sum the two.
Run outside public CI with RIOHUB_API_KEY and RIOHUB_CREATOR in a private
environment. Example: python reconcile.py --since 2026-12-13T00:00:00+07:00
Optional --tiktok-json is a private normalized JSON array of matching TikTok
Shop rows (same creator_username, create_time, order_id and sku_id fields).
That file is a cross-check, never an additional source of income.
Recompute a full snapshot each time; never append totals from consecutive runs.
API contract: https://riohub.vn/tiktok-shop-developer section GET /orders.
"""
import argparse
import datetime as dt
from decimal import Decimal
import json
import os
import sys
import time
import urllib.request as http
from urllib.parse import urlencode

BASE = "https://riohub.vn/api/v1/partner/tiktok/affiliate/orders"


class NoRedirect(http.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def timestamp(value):
    date = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if date.tzinfo is None or date.microsecond:
        raise ValueError("explicit timezone and whole seconds required")
    return int(date.timestamp())


def fetch(key, creator, start, end):
    opener = http.build_opener(NoRedirect)
    rows, expected, page = [], None, 1
    while True:
        params = dict(creator_username=creator, time_start=start, time_end=end,
                      page=page, page_size=200)
        request = http.Request(BASE + "?" + urlencode(params), method="GET",
                               headers={"X-Riohub-Api-Key": key, "Accept": "application/json"})
        for attempt in range(3):
            try:
                with opener.open(request, timeout=25) as response:
                    data = json.load(response)
                break
            except http.HTTPError as exc:
                delay = exc.headers.get("Retry-After", "4")
                if (exc.code not in (429, 502, 503, 504) or attempt == 2
                        or not delay.isdigit() or int(delay) > 30):
                    raise
                time.sleep(max(4, int(delay)))
        if data["creator_username"].lower() != creator or data["page"] != page:
            raise ValueError("wrong creator or page")
        if expected is None:
            expected = data["total"]
        batch = data["orders"]
        if expected != data["total"] or not isinstance(batch, list):
            raise ValueError("inconsistent snapshot")
        rows.extend(batch)
        if len(rows) == expected:
            return rows
        if not batch or len(rows) > expected or page >= 1000:
            raise ValueError("partial snapshot")
        page += 1


def identity(row, creator):
    if row["creator_username"].lower() != creator:
        raise ValueError("wrong creator")
    pair = row["order_id"], row["sku_id"]
    if not all(isinstance(x, str) and x.isdigit() for x in pair):
        raise ValueError("invalid order or SKU")
    return pair


def reconcile(rows, creator, start, end, shop=None, video=None):
    if not 0 < start < end:
        raise ValueError("invalid window")
    latest = {}
    for row in rows:
        key = identity(row, creator)
        if not start <= row["create_time"] < end:
            continue
        if row["currency"] != "VND" or not isinstance(row["update_time"], int):
            raise ValueError("unsupported currency or time")
        old = latest.get(key)
        if old and old["update_time"] == row["update_time"] and old != row:
            raise ValueError("conflicting duplicate")
        if not old or old["update_time"] < row["update_time"]:
            latest[key] = row
    check = None
    if shop is not None:
        other = {identity(r, creator) for r in shop if start <= r["create_time"] < end}
        check = dict(matched_lines=len(other & latest.keys()),
                     only_shop=len(other - latest.keys()), only_riohub=len(latest.keys() - other))
    groups = {}
    money = {1: Decimal(0), 2: Decimal(0)}
    unknown = set()
    for (order, _), row in latest.items():
        if video and not (row.get("content_type") == "VIDEO" and row.get("content_id") == video):
            continue
        status = row["status"]
        if status not in (1, 2, 3):
            raise ValueError("unknown status")
        if row.get("fully_refunded") == 1:
            status = 3
        groups.setdefault(order, set()).add(status)
        if status == 3:
            continue
        value = row.get("est_commission" if status == 1 else "actual_commission")
        if value is None:
            unknown.add(status)
        else:
            amount = Decimal(str(value))
            if not amount.is_finite():
                raise ValueError("invalid amount")
            money[status] += amount
    def total(status):
        return None if status in unknown else str(money[status])
    return dict(source="RioHub mirror of TikTok Shop", created_from=start,
                created_before=end, video_filter=bool(video), sync_freshness="unknown",
                coverage="observed rows only, not campaign attribution",
                observed_orders=len(groups),
                pending_only=sum(s == {1} for s in groups.values()),
                settled_only=sum(s == {2} for s in groups.values()),
                cancelled_or_refunded_only=sum(s == {3} for s in groups.values()),
                mixed=sum(len(s) > 1 for s in groups.values()),
                pending_estimate_vnd=total(1), settled_vnd=total(2),
                paid_to_bank_vnd=None, full_window_cross_check=check)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--since", required=True)
    cli.add_argument("--until")
    cli.add_argument("--video")
    cli.add_argument("--tiktok-json")
    args = cli.parse_args()
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        sys.exit("Private execution only; no totals in CI logs.")
    try:
        creator = os.environ["RIOHUB_CREATOR"].strip().lstrip("@").lower()
        key = os.environ["RIOHUB_API_KEY"]
        start = timestamp(args.since)
        end = timestamp(args.until) if args.until else int(time.time())
        if not creator or not key or not 0 < start < end <= int(time.time()):
            raise ValueError("invalid configuration")
        shop = None
        if args.tiktok_json:
            with open(args.tiktok_json, encoding="utf-8") as f:
                shop = json.load(f)
        rows = fetch(key, creator, start, end)
        print(json.dumps(reconcile(rows, creator, start, end, shop, args.video)))
    except Exception as err:
        sys.exit("Unmeasured: " + type(err).__name__ + ". No complete private snapshot.")


if __name__ == "__main__":
    main()

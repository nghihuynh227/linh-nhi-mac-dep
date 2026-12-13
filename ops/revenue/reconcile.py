"""Offline adaptation of marketing-ops fdd6f10 ops/reconcile.py.

Use private, normalized JSON arrays outside the checkout. RioHub rows require
creator_username, string order_id and sku_id, integer create_time/update_time
(Unix seconds), currency VND, integer status (1 pending, 2 settled, 3 cancelled),
optional fully_refunded (0/1), est_commission and actual_commission in VND.
TikTok Shop rows need only creator, identifiers and create_time for cross-checks.
Recompute the entire [since, until) snapshot. Never add successive totals.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
from decimal import Decimal


def timestamp(value):
    date = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if date.tzinfo is None or date.microsecond:
        raise ValueError("explicit timezone and whole seconds required")
    return int(date.timestamp())


def identity(row, creator):
    if row["creator_username"].lower() != creator:
        raise ValueError("wrong creator")
    pair = row["order_id"], row["sku_id"]
    if not all(isinstance(x, str) and x.isdigit() for x in pair):
        raise ValueError("invalid order or SKU")
    return pair


def in_window(row, creator, start, end):
    identity(row, creator)
    if type(row["create_time"]) is not int:
        raise ValueError("invalid creation time")
    return start <= row["create_time"] < end


def reconcile(rows, creator, start, end, shop=None, video=None):
    if not 0 < start < end:
        raise ValueError("invalid window")
    if video is not None and not video.isdigit():
        raise ValueError("invalid video ID")
    latest = {}
    created = {}
    versions = {}
    for row in rows:
        key = identity(row, creator)
        if created.setdefault(key, row["create_time"]) != row["create_time"]:
            raise ValueError("conflicting creation time")
        if not in_window(row, creator, start, end):
            continue
        if row["currency"] != "VND" or type(row["update_time"]) is not int:
            raise ValueError("unsupported currency or time")
        old = latest.get(key)
        if versions.setdefault((key, row["update_time"]), row) != row:
            raise ValueError("conflicting duplicate")
        if not old or old["update_time"] < row["update_time"]:
            latest[key] = row
    check = None
    if shop is not None:
        other = {identity(r, creator) for r in shop if in_window(r, creator, start, end)}
        check = dict(matched_lines=len(other & latest.keys()),
                     only_shop=len(other - latest.keys()), only_riohub=len(latest.keys() - other))
    groups = {}
    money = {1: Decimal(0), 2: Decimal(0)}
    unknown = set()
    for (order, _), row in latest.items():
        if video and not (row.get("content_type") == "VIDEO" and row.get("content_id") == video):
            continue
        status = row["status"]
        if type(status) is not int or status not in (1, 2, 3):
            raise ValueError("unknown status")
        if row.get("fully_refunded", 0) not in (0, 1):
            raise ValueError("unknown refund flag")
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
        return None if not groups or status in unknown else str(money[status])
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


def snapshot(path):
    with open(path, encoding="utf-8-sig") as source:
        rows = json.load(source, parse_float=Decimal)
    if not isinstance(rows, list):
        raise ValueError("expected an array")
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--riohub-json", required=True)
    cli.add_argument("--tiktok-json")
    cli.add_argument("--since", required=True)
    cli.add_argument("--until", required=True)
    cli.add_argument("--video")
    args = cli.parse_args()
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        sys.exit("Private execution only; no totals in CI logs.")
    try:
        start, end = timestamp(args.since), timestamp(args.until)
        if end > time.time():
            raise ValueError("incomplete window")
        shop = snapshot(args.tiktok_json) if args.tiktok_json else None
        result = reconcile(snapshot(args.riohub_json), "linhnhi.2k04", start, end, shop, args.video)
        print(json.dumps(result))
    except (OSError, ArithmeticError, ValueError, KeyError, TypeError, AttributeError) as err:
        sys.exit("Unmeasured: " + type(err).__name__ + ". Check private snapshot and date range.")


if __name__ == "__main__":
    main()

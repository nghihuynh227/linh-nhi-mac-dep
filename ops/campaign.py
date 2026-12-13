"""Prepare a private campaign from two read-only snapshots. Never publish."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import release_gate

SKU = '1732160116215482094'
VIDEO = '7691706191306607880'
HERE = Path(__file__).resolve().parent


def eligible(row):
    return (row.get('attribution_channel') == 'tiktok'
            and row.get('verification_status') == 'creator_batch_generated'
            and bool(row.get('images'))
            and release_gate.exact_target(row.get('affiliate_url'), row['id']))


def index(rows):
    result = {}
    for row in rows:
        key = row['id']
        if not isinstance(key, str) or not re.fullmatch('[0-9]{15,22}', key) or key in result:
            raise ValueError('Invalid or duplicate product ID')
        result[key] = row
    return result


def shortlist(market, catalog):
    # Priority is supplied by the market snapshot. Lifetime sales are not velocity.
    for row in sorted(market.values(), key=lambda r: int(r['priority_rank'] or 10**9)):
        product = catalog.get(row['id'])
        if product and eligible(product) and row['in_stock'] == 'True' and row['image_available'] == 'True':
            yield dict(product_id=row['id'], title=product['title'], verified_at=product['verified_at'],
                       rank=int(row['priority_rank']) if row['priority_rank'] else None, sales_7d=None, status='verify_live_stock_and_cart')


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'market_csv', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--rank-only', action='store_true')
    args = parser.parse_args()
    out = args.output.resolve()
    if any((parent / '.git').is_file() or (parent / '.git/HEAD').is_file() for parent in [out, *out.parents]):
        parser.error('Use a new private directory outside Git')
    catalog = index(json.loads((args.source / 'studio-catalog.json').read_text())['products'])
    with args.market_csv.open(encoding='utf-8-sig') as f:
        market = index(csv.DictReader(f))
    picks = list(shortlist(market, catalog))
    out.mkdir(mode=0o700)
    save(out / 'queue.json', dict(snapshot=args.market_csv.name, rows=len(market),
                                  matched=len(market.keys() & catalog.keys()), candidates=picks))
    print(len(picks), 'candidates for verification')
    if args.rank_only:
        return 0 if picks else 1
    if SKU not in catalog or not eligible(catalog[SKU]):
        parser.error('Missing or inconsistent catalog entry for approved edit')
    src = args.source / 'dist/media' / (VIDEO + '.mp4')
    clip = out / (SKU + '.mp4')
    subprocess.run([sys.executable, str(HERE / 'produce.py'), str(src), str(clip)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', '1.5', '-i', str(clip),
                    '-frames:v', '1', '-q:v', '2', str(out / 'cover.jpg')], check=True)
    manifest = dict(product_id=SKU, target_product_id=SKU, intent='affiliate', media='video',
                    ai=True, variant='', video_path=str(clip), resolved_product_url='',
                    evidence={}, sha256=hashlib.sha256(clip.read_bytes()).hexdigest(),
                    source_video_id=VIDEO, title=catalog[SKU]['title'],
                    caption='Tiếp thị liên kết | Váy chấm bi nơ đen, bạn chọn túi kem hay túi đen? '
                            'Đo vòng ngực và eo rồi đối chiếu bảng size của shop trước khi chọn nhé.')
    save(out / 'manifest.json', manifest)
    errors = release_gate.check(manifest)
    save(out / 'review.json', dict(status='blocked' if errors else 'review', errors=errors))
    print('Private draft only.', len(errors), 'release checks outstanding')
    return 2 if errors else 0


if __name__ == '__main__':
    sys.exit(main())

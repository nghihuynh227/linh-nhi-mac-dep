"""Group the reviewed market queue for private testing. First matching search group wins."""
import csv
import json
import sys
from pathlib import Path

GROUPS = ('áo kiểu nữ', 'chân váy nữ', 'đầm dự tiệc', 'set đồ nữ',
          'áo len nữ', 'đồ ngủ nữ', 'áo dài Tết nữ')


def group(rows, picks):
    by_id = {r['id']: r for r in rows}
    result = {key: [] for key in GROUPS}
    seen = set()
    for item in picks:
        pid = item['product_id']
        if pid in seen:
            continue
        seen.add(pid)
        tags = by_id[pid]['search_groups'].split(' | ')
        key = next((tag for tag in tags if tag in result), None)
        if key:
            result[key].append(item)
    return result


if __name__ == '__main__':
    queue = json.loads(Path(sys.argv[2]).read_text())
    if queue['snapshot'] != Path(sys.argv[1]).name:
        sys.exit('Mismatched snapshot')
    with open(sys.argv[1], encoding='utf-8-sig') as f:
        print(json.dumps(group(csv.DictReader(f), queue['candidates']), ensure_ascii=False, indent=2))

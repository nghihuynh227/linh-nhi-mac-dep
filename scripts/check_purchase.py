"""Run from repo root with python -m scripts.check_purchase (Playwright + Chromium)."""
import shutil
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
import studio


def test_store(out):
    rows = studio.catalog(out)
    assert rows
    for row in rows:
        page = out / studio.product_path(row).strip('/') / 'index.html'
        html = page.read_text()
        assert 'data-buy-fallback' in html
        assert ('data-affiliate-verified' in html) == studio.fresh(row['verified_at'], studio.today_vn())
    print(studio.today_vn(), len(rows), 'pages checked')
    return rows[0]


def check_browser(out, row):
    def serve(route):
        url = urlsplit(route.request.url)
        path = out / url.path.lstrip('/')
        if url.hostname == 'shop.test' and path.is_file():
            route.fulfill(path=path)
        else:
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page(viewport={'width': 375, 'height': 812})
        page.route('**/*', serve)
        page.clock.install(time=row['verified_at'] + 'T00:01:00+07:00')
        page.goto('https://shop.test' + studio.product_path(row) + 'index.html')
        buy = page.locator('[data-affiliate-verified]')
        fallback = page.locator('[data-buy-fallback]')
        assert buy.is_visible() and not fallback.is_visible()
        assert buy.get_attribute('href') == row['affiliate_url']
        page.clock.fast_forward(7 * 86400000)
        assert not buy.is_visible() and fallback.is_visible()
        assert fallback.locator('a').count() == 2
        browser.close()


if __name__ == '__main__':
    with TemporaryDirectory() as folder:
        for day in (13, 18, 19):
            with patch.object(studio, 'today_vn', return_value=date(2026, 12, day)):
                out = Path(folder)
                studio.build_storefront(out, 'https://shop.test')
                row = test_store(out)
                if day == 13:
                    check_browser(out, row)

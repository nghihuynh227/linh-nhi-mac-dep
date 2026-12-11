import copy
import tempfile
import unittest
from datetime import date
from pathlib import Path
from sync_studio_catalog import normalize

class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        p = self.root / "dist/media/test.webp"
        p.parent.mkdir(parents=True)
        p.touch()
        self.row = dict(id="12345678901234",slug="demo",title="Synthetic test",category="Dresses",
            description="Test only",shop="Test only",images=[dict(src="/media/test.webp",alt="Test")],
            affiliate_url="https://vt.tiktok.com/ExampleOnly/",asset_rights_verified=True,
            verification_status="verified_creator",attribution_channel="tiktok",verified_at="2026-12-10",
            review=dict(creator="linhnhi.2k04",destination_product_id="12345678901234",
                creator_ownership_confirmed=True,eligible_for_commission=True,commission_settles_via="tiktok",
                in_stock=True,approved_for_publication=True,exact_product_asset_rights_confirmed=True))
    def norm(self, rows, reviewed=True):
        return normalize(dict(version=1,products=rows),reviewed=reviewed,today=date(2026,12,10),root=self.root)
    def test_empty(self): self.assertEqual(self.norm([])["products"], [])
    def test_private_data_stripped(self):
        self.row["private_note"] = "never export"
        public = self.norm([self.row])["products"][0]
        self.assertNotIn("review",public)
        self.assertNotIn("private_note",public)
        self.assertEqual(self.norm([public],False)["products"], [public])
    def test_reject_wrong_creator_sku_and_missing_rights(self):
        for key,val in (("creator","other"),("destination_product_id","123"),("exact_product_asset_rights_confirmed",False),("in_stock",False),("commission_settles_via","partner")):
            with self.subTest(key=key):
                p=copy.deepcopy(self.row)
                p["review"][key]=val
                with self.assertRaises(ValueError): self.norm([p])
    def test_allow_eligible_link_without_images(self):
        self.row["images"] = []
        self.row["asset_rights_verified"] = False
        self.row["review"]["exact_product_asset_rights_confirmed"] = False
        self.assertEqual(self.norm([self.row])["products"][0]["images"], [])

    def test_provider_generated_link_requires_signed_in_creator_history(self):
        self.row["verification_status"] = "creator_generated"
        self.row["review"].pop("eligible_for_commission")
        self.row["review"]["source"] = "riohub_standard_product_link"
        with self.assertRaises(ValueError):
            self.norm([self.row])
        self.row["review"]["signed_in_creator_history_confirmed"] = True
        self.assertEqual(self.norm([self.row])["products"][0]["verification_status"], "creator_generated")

    def test_riohub_photo_requires_approval_and_exact_cdn_host(self):
        cdn = "p16-oec-sg.ibyteimg.com"
        src = f"https://{cdn}/tos-alisg-i-aphluv4xwc-sg/{'0' * 32}~tplv-aphluv4xwc-origin-image.image"
        self.row["images"] = [dict(src=src, alt="Test", source="riohub_affiliate")]
        self.row["asset_rights_verified"] = False
        with self.assertRaises(ValueError):
            self.norm([self.row])
        self.row["review"]["riohub_affiliate_photo_approved"] = True
        public = self.norm([self.row])["products"][0]
        self.assertEqual(self.norm([public], reviewed=False)["products"], [public])
        self.row["images"][0]["src"] = src.replace(cdn, f"{cdn}.invalid")
        with self.assertRaises(ValueError):
            self.norm([self.row])

    def test_reject_old_or_wrong_link(self):
        for key,val in (("verified_at","2026-12-01"),("affiliate_url","https://vt.tiktok.com.evil.invalid/fake/"),("affiliate_url","https://www.tiktok.com/@linhnhi.2k04")):
            with self.subTest(key=key):
                with self.assertRaises(ValueError): self.norm([{**self.row,key:val}])
    def test_reject_duplicate(self):
        with self.assertRaises(ValueError): self.norm([self.row,self.row])
    def test_reject_private_data_in_public_catalog(self):
        with self.assertRaises(ValueError): self.norm([self.row],False)

if __name__ == "__main__":
    unittest.main()

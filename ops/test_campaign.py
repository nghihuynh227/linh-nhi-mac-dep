import unittest
import campaign as c


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.product = dict(id=c.SKU, title='Dress', verified_at='2026-12-11',
                            attribution_channel='tiktok', verification_status='creator_batch_generated',
                            images=['photo'], affiliate_url='https://www.tiktok.com/view/product/'+c.SKU)
        self.row = dict(id=c.SKU, priority_rank='', website_catalog_match='False',
                        in_stock='True', image_available='True')

    def picks(self):
        return list(c.shortlist(c.index([self.row]), c.index([self.product])))

    def test_join_and_missing_rank(self):
        pick, = self.picks()
        self.assertIsNone(pick['rank'])
        self.assertIsNone(pick['sales_7d'])

    def test_mismatched_target(self):
        self.product['affiliate_url'] += '?touch_point_product_id=9'
        self.assertFalse(self.picks())

    def test_stock(self):
        self.row['in_stock'] = 'False'
        self.assertFalse(self.picks())

    def test_invalid_ids(self):
        for rows in ([self.row, self.row], [dict(id=int(c.SKU))]):
            with self.assertRaises(ValueError):
                c.index(rows)

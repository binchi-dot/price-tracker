import copy
import unittest
from datetime import date
from verify_snapshot import verify

class SnapshotTests(unittest.TestCase):
    def data(self):
        return {'fetch_status':{'checked_at':'2026-12-26T01:00:00+08:00','errors':[]},
            'oil':{'merchant_check':{'checked_at':'2026-12-26T01:01:00+08:00','errors':[]},
                'records':[dict(brand=b,date='2026-12-26',date_basis='頁面觀測日',litres=18,price_low=900,price_high=900) for b in ('福壽','聯福','大成')]}}
    def test_verified_current_snapshot(self):
        verify(self.data(),date(2026,12,26))
    def test_generation_timestamp_cannot_mask_old_or_failed_sources(self):
        for section in ('official','oil'):
            d=self.data();d['generated_at']='2026-12-26T12:00:00+08:00'
            status=d['fetch_status'] if section=='official' else d['oil']['merchant_check']
            status['checked_at']='2026-12-19T12:00:00+08:00'
            with self.assertRaises(ValueError):verify(d,date(2026,12,26))
            status['checked_at']='2026-12-26T12:00:00+08:00';status['errors']=['timeout']
            with self.assertRaises(ValueError):verify(d,date(2026,12,26))
    def test_each_brand_requires_its_own_dated_quote(self):
        d=self.data();d['oil']['records'][0]['date']='2026-12-19'
        with self.assertRaises(ValueError):verify(d,date(2026,12,26))

if __name__=='__main__':unittest.main()

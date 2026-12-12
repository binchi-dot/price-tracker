import copy
import json
import unittest
from oil_prices import ROOT, parse_merchant, validate

class OilTests(unittest.TestCase):
    def test_main_product_only(self):
        body='<h5 class="name">大成沙拉油18L</h5><div class="info">$ 990</div><div class="relate"><h5 class="name">福壽沙拉油18L</h5><div class="info">$ 860</div>'
        self.assertEqual(parse_merchant(body,'大成'),990)
        with self.assertRaises(ValueError): parse_merchant(body,'福壽')
        with self.assertRaises(ValueError): parse_merchant(body.replace('$ 990','$ 99,999'),'大成')
        with self.assertRaises(ValueError): parse_merchant(body.replace('18L','18KG'),'大成')

    def test_evidence_dates_units_and_uniqueness(self):
        d=json.loads((ROOT/'data/oil_prices.json').read_text(encoding='utf-8'))
        validate(d)
        self.assertTrue(any(r['date'].startswith('2024') for r in d['records']))
        self.assertTrue(any(r['date'].startswith('2025') for r in d['records']))
        self.assertTrue(any(r['date'].startswith('2026') for r in d['records']))
        for field,value in [('litres',19.56),('oil_type','耐炸油'),('price_low',-1)]:
            bad=copy.deepcopy(d); bad['records'][0][field]=value
            with self.assertRaises(AssertionError): validate(bad)
        bad=copy.deepcopy(d); bad['records'].append(bad['records'][0])
        with self.assertRaises(AssertionError): validate(bad)

if __name__=='__main__': unittest.main()

import copy
import json
import unittest
from oil_prices import ROOT, parse_merchant, validate, integrate

class OilTests(unittest.TestCase):
    def test_main_page_integration_preserves_other_source_dates(self):
        d=json.loads((ROOT/'data/oil_prices.json').read_text(encoding='utf-8'))
        main={'generated_at':'2026-12-04T22:10:17+08:00','items':[{'id':'old','kind':'farm'}],'sources':[],'source_manifest':[]}
        integrate(main,d); integrate(main,d)
        self.assertEqual(main['generated_at'],'2026-12-04T22:10:17+08:00')
        self.assertEqual(len([i for i in main['items'] if i['kind']=='oil']),len(d['brands']))
        self.assertEqual(len(main['source_manifest']),1)
        self.assertEqual(len(main['sources']),1)
        self.assertTrue(all(i['unit']=='元／18L桶' for i in main['items'] if i['kind']=='oil'))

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

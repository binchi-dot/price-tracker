"""Build an evidence-dated 18 L oil price page; keep observations separate from history."""
import argparse
import hashlib
import html
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data' / 'oil_prices.json'
MERCHANTS = [('福壽', '858'), ('聯福', '859'), ('大成', '860')]

def parse_merchant(body, brand):
    # Scope to the main product, before related products with different prices.
    main = body.split('class="relate"')[0]
    title = re.search(r'<h5 class="name">\s*([^<]+)</h5>', main)
    price = re.search(r'<div class="info">\s*\$\s*([\d,]+)\s*</div>', main)
    if not title or title[1].strip() != brand + '沙拉油18L' or not price:
        raise ValueError('品名、18L規格或主商品價格無法核對')
    value = int(price[1].replace(',', ''))
    if not 200 <= value <= 3000:
        raise ValueError('價格超出抓取檢核範圍，需人工確認')
    return value

def refresh(data):
    now = datetime.now(timezone(timedelta(hours=8)))
    errors = []
    for brand, pid in MERCHANTS:
        url = 'https://gailyshop.com/tw/html/product/show.php?pid=' + pid
        try:
            with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0 price-monitor'}), timeout=30) as res:
                raw = res.read()
            value = parse_merchant(raw.decode('utf-8'), brand)
            row = dict(id='gaily-'+pid+'-'+now.date().isoformat(), brand=brand,
                product='大豆沙拉油', litres=18, oil_type='沙拉油',
                date=now.date().isoformat(), date_precision='day', date_basis='頁面觀測日',
                published_at=None, observed_at=now.isoformat(), price_low=value, price_high=value,
                layer='通路標價', seller='吉立食品', source_type='商家商品頁',
                source_url=url, source_title=brand+'沙拉油18L｜吉立食品',
                note='頁面標價；商家註明依行情調整，庫存、稅額及成交價請另確認。運費另計，滿額及配送區域條件依商家說明。',
                evidence_sha256=hashlib.sha256(raw).hexdigest())
            data['records'] = [r for r in data['records'] if r['id'] != row['id']] + [row]
        except Exception as exc:
            errors.append({'brand':brand,'source_url':url,'reason':str(exc)})
    data['merchant_check'] = {'checked_at':now.isoformat(),'errors':errors}
    data['reviewed_at'] = now.isoformat()
    data['period']['end'] = max(data['period']['end'], now.date().isoformat())
    return data

def validate(data):
    ids = set()
    for row in data['records']:
        assert row['id'] not in ids, 'duplicate observation'
        ids.add(row['id'])
        assert row['litres'] == 18 and row['oil_type'] == '沙拉油'
        assert 0 < row['price_low'] <= row['price_high'] < 10000
        assert row['source_url'].startswith('https://')
        assert row['date_basis'] in ('出貨日','報導當期','訪查月份','頁面觀測日')
        assert row['date_precision'] in ('day','month')
        date.fromisoformat(row['date'] if row['date_precision']=='day' else row['date']+'-01')

def build(data):
    validate(data)
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    (ROOT/'oil-data.json').write_text(payload+'\n', encoding='utf-8')
    template = (ROOT/'web'/'oil.html').read_text(encoding='utf-8')
    (ROOT/'oil.html').write_text(template.replace('/*OIL_DATA*/', payload.replace('<','\\u003c')),encoding='utf-8')
    print('Built oil page:',len(data['records']),'dated quotes')

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--refresh',action='store_true'); args=p.parse_args()
    data=json.loads(SOURCE.read_text(encoding='utf-8'))
    if args.refresh:
        data=refresh(data)
        validate(data)
        SOURCE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    build(data)

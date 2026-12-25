"""Never let a publication drill relabel old or failed data as a fresh update."""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

def verify(payload,today):
    def checked_day(value):
        return datetime.fromisoformat(value).astimezone(timezone(timedelta(hours=8))).date()
    official=payload['fetch_status']
    if official['errors'] or checked_day(official['checked_at'])!=today:
        raise ValueError('官方資料未在本日成功補更新，停止備援發布演練')
    oil=payload['oil']; status=oil['merchant_check']
    if status['errors'] or checked_day(status['checked_at'])!=today:
        raise ValueError('沙拉油未在本日成功補更新，停止備援發布演練')
    for brand in ('福壽','聯福','大成'):
        if not any(r['brand']==brand and r['date']==today.isoformat() and r['date_basis']=='頁面觀測日' and r['litres']==18 and 0<r['price_low']<=r['price_high'] for r in oil['records']):
            raise ValueError(brand+' 缺本日可核對的18L報價')

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    data=json.loads((root/'monitor-data.json').read_text(encoding='utf-8'))
    verify(data,datetime.now(timezone(timedelta(hours=8))).date())
    print('Verified current-day official source checks and all three merchant observations.')

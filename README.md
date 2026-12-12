# 臺灣每日物價報告

## 資料來源
- 行政院農業委員會農糧署開放資料 API

## 更新時間
每週五 14:00（台北時間）排程更新，可由 GitHub Actions 手動執行。

## 網址
https://binchi-dot.github.io/price-tracker/

## 18 公升沙拉油

專頁： https://binchi-dot.github.io/price-tracker/oil.html

近兩年查得的歷史紀錄保存在 `data/oil_prices.json`。每筆保留廠牌、價格日期、日期精度、交易層級、條件及原始來源；缺月份不補值。18 公斤及耐炸油不併入 18 公升沙拉油。

`python scripts/oil_prices.py` 重建頁面及公開資料；加上 `--refresh` 會核對吉立食品的福壽、聯福、大成主商品頁，按台北日期累積當日標價。它不回填歷史、不保證庫存或成交價，抓取失敗會保留舊觀測日期並揭露錯誤。歷史報導與其他廠牌須另行蒐集。

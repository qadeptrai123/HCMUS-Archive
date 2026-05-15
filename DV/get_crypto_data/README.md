# Crypto Data Downloader

Script tải dữ liệu daily từ **Binance Futures** (coin-margined), bao gồm:

- **Klines** (nến OHLCV) – các mốc thời gian 1h
- **Liquidation snapshots** – dữ liệu thanh lý
- **Metrics (detail)** – các chỉ số chi tiết

Dữ liệu được giải nén từ ZIP, gộp thành **1 file CSV duy nhất** cho mỗi symbol và **tự động bỏ qua** nếu file CSV đã tồn tại.

---

## Yêu cầu

- Python **3.9** trở lên
- Các thư viện trong `requirements.txt`

### Cài đặt

```bash
pip install -r requirements.txt
```

---

## Cấu hình

Mở `download_data.py`, chỉnh sửa phần `CONFIGURATION` ở đầu file:

```python
BASE_URL   = "https://data.binance.vision/data/futures/cm/daily"
SYMBOLS    = ["ETHUSD_PERP", "DOGEUSD_PERP", "SOLUSD_PERP"]
INTERVAL   = "1h"
START_DATE = date(2024, 1, 1)
END_DATE   = date(2024, 3, 6)
```

| Biến        | Mô tả                                                  |
|-------------|--------------------------------------------------------|
| `SYMBOLS`   | Danh sách symbol cần tải (định dạng `<SYMBOL>USD_PERP`) |
| `INTERVAL`  | Khung thời gian kline: `1m`, `5m`, `15m`, `1h`, `4h`, `1d`… |
| `START_DATE`| Ngày bắt đầu (inclusive)                              |
| `END_DATE`  | Ngày kết thúc (inclusive)                              |

---

## Cách sử dụng

### Tải tất cả (klines + liquidations + metrics)

Trong `download_data.py`, bỏ comment các phần liquidation và detail ở **entry point**:

```python
if __name__ == "__main__":
    print("=" * 60)
    print("  [1/3] Downloading CANDLES")
    print("=" * 60)
    candle_paths = download_candles()

    print("\n" + "=" * 60)
    print("  [2/3] Downloading LIQUIDATION SNAPSHOTS")
    print("=" * 60)
    liquid_paths = download_liquidation()

    print("\n" + "=" * 60)
    print("  [3/3] Downloading METRICS (DETAIL)")
    print("=" * 60)
    detail_paths = download_detail()
    ...
```

Sau đó chạy:

```bash
python download_data.py
```

### Tải chỉ klines

Giữ nguyên entry point mặc định (không bỏ comment), rồi chạy:

```bash
python download_data.py
```

### Tải riêng từng loại bằng Python code

```python
from download_data import download_candles, download_liquidation, download_detail

# Chỉ klines
paths = download_candles()

# Chỉ liquidation
paths = download_liquidation()

# Chỉ metrics
paths = download_detail()
```

---

## Cấu trúc thư mục sau khi chạy

```
get_crypto_data/
├── download_data.py
├── requirements.txt
├── candles/          ← file CSV klines
│   ├── ETHUSD_PERP_1h.csv
│   ├── DOGEUSD_PERP_1h.csv
│   └── SOLUSD_PERP_1h.csv
├── liquid/           ← file CSV liquidation (nếu bật)
│   ├── ETHUSD_PERP_liquidation.csv
│   └── ...
└── detail/           ← file CSV metrics (nếu bật)
    ├── ETHUSD_PERP_metrics.csv
    └── ...
```

---

## Tải lại dữ liệu

Script tự động **skip** các symbol đã có file CSV. Để tải lại:

```bash
# Xóa file CSV muốn tải lại
rm candles/ETHUSD_PERP_1h.csv

# Chạy lại
python download_data.py
```

---

## Xử lý lỗi

| Lỗi thường gặp | Nguyên nhân & cách xử lý |
|----------------|--------------------------|
| `[FAIL] HTTP 404` | Symbol hoặc ngày không có dữ liệu trên Binance → bỏ qua, script sẽ ghi nhận fail count |
| `[FAIL] ConnectionError` | Mất kết nối mạng → chạy lại sau |
| `[WARN] No data downloaded` | Tất cả ngày đều fail hoặc symbol không hợp lệ → kiểm tra lại `SYMBOLS` |
| `[SKIP]` xuất hiện ngay | File CSV đã tồn tại → xóa file nếu muốn tải lại |

---

## Tài liệu tham khảo

- Trang chủ: https://data.binance.vision/
- Chi tiết API: https://github.com/binance/binance-public-data/

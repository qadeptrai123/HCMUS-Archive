"""
get_full_categories.py
=====================
Moi chay 1 lan, luu ket qua ra output/full_categories.json.

Y tuong:
  - Doc books.csv, moi category_id lay 1 book bat ky.
  - Goi Tiki product detail API cho tung book do.
  - Doc truong "breadcrumbs" tu response, lay {id, name, parent_id, level}.
  - Gop tat ca, loai trung theo id -> full_categories.json.

Ghi de: output/full_categories.json
"""


import csv
import json
import os
import time
import requests

# -------- config --------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
BOOKS_CSV  = os.path.join(OUTPUT_DIR, "books.csv")
OUTPUT_JSON = os.path.join(SCRIPT_DIR, "full_categories.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

API_PRODUCT_URL = "https://tiki.vn/api/v2/products"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}
REQUEST_TIMEOUT = 15
MAX_RETRIES     = 3
DELAY_BETWEEN_REQUESTS = 0.5  # 500ms giua cac API call
# ------------------------


def make_request(product_id: int) -> dict | None:
    """Goi Tiki product detail API, tra ve JSON response hoac None."""
    url = f"{API_PRODUCT_URL}/{product_id}"
    params = {"platform": "web", "spid": product_id + 1, "version": 3}

    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 429:
                # Rate limited — chờ lâu hơn rồi retry
                time.sleep(DELAY_BETWEEN_REQUESTS * (attempt + 1) * 2)
            else:
                # 404 / 500 / ... — không retry
                return None
        except requests.exceptions.RequestException:
            if attempt < MAX_RETRIES - 1:
                time.sleep(DELAY_BETWEEN_REQUESTS * (attempt + 1))
    return None


def extract_categories_from_breadcrumbs(breadcrumbs: list) -> list[dict]:
    """
    Chuyển breadcrumbs API response thanh danh sach dict.
    Input:  [{"category_id": 8322, "name": "Nhà Sách Tiki", "url": "..."}, ...]
    Output: [{"id": 8322, "name": "Nhà Sách Tiki", "parent_id": None, "level": 1}, ...]

    parent_id không có trong API response — suy ra từ chính chain:
      crumb[i].parent_id = crumb[i-1].category_id  (với i > 0)
      crumb[0].parent_id = None                  (cấp gốc)
    """
    result = []
    for i, crumb in enumerate(breadcrumbs):
        cat_id   = crumb.get("category_id")
        cat_name = crumb.get("name")
        # Loại bỏ: id rỗng, id=0, id âm, hoặc name chứa book metadata thay vì tên category
        if cat_id is None or cat_id == 0 or cat_id < 0 or cat_name is None:
            continue
        # Infer parent_id từ chain: parent = crumb trước đó
        if i == 0:
            parent_id = None
        else:
            parent_id = breadcrumbs[i - 1].get("category_id")
        result.append({
            "id":        cat_id,
            "name":      cat_name,
            "parent_id": parent_id,
            "level":     i + 1,   # 1 = gốc (Nhà Sách Tiki)
        })
    return result


def main():
    # ---------- 1. Doc books.csv, trich 1 book moi category ----------
    print("Buoc 1: Doc books.csv, trich 1 book moi category_id...")
    if not os.path.exists(BOOKS_CSV):
        print(f"Loi: Khong tim thay {BOOKS_CSV}")
        return

    # category_id -> first book_id gap
    cat_to_book: dict[int, int] = {}
    with open(BOOKS_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                cat_id   = int(row["category_id"])
                book_id  = int(row["id"])
            except (KeyError, ValueError):
                continue
            if cat_id not in cat_to_book:
                cat_to_book[cat_id] = book_id

    categories_to_fetch = list(cat_to_book.items())
    print(f"  -> {len(categories_to_fetch)} category_id can fetch")

    # ---------- 2. Goi API, trich breadcrumbs ----------
    print(f"\nBuoc 2: Goi product detail API cho tung book (delay={DELAY_BETWEEN_REQUESTS}s)...")
    all_category_records: dict[int, dict] = {}   # key = category_id

    for i, (cat_id, book_id) in enumerate(categories_to_fetch, 1):
        data = make_request(book_id)

        if data and "breadcrumbs" in data:
            crumbs = data["breadcrumbs"]
            if isinstance(crumbs, list):
                for record in extract_categories_from_breadcrumbs(crumbs):
                    cid = record["id"]
                    # Chỉ ghi đè nếu chưa có, đảm bảo lấy category gốc nhất
                    if cid not in all_category_records:
                        all_category_records[cid] = record

        # Progress log
        if i % 20 == 0 or i == len(categories_to_fetch):
            print(f"  Da xu ly {i}/{len(categories_to_fetch)} categories "
                  f"({len(all_category_records)} category records)")

        time.sleep(DELAY_BETWEEN_REQUESTS)

    # ---------- 3. Luu JSON ----------
    print(f"\nBuoc 3: Luu {len(all_category_records)} category records -> {OUTPUT_JSON}")
    output_data = list(all_category_records.values())

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    # Thống kê
    with_levels = [(r["id"], r["level"]) for r in output_data if r.get("level")]
    max_level = max((l for _, l in with_levels), default=0)
    print(f"  -> Da luu {len(output_data)} category records (max level: {max_level})")
    print("  Xong!")


if __name__ == "__main__":
    main()

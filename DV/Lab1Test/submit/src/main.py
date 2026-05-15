import os
import json
import csv
from crawler import (
    get_products_by_category,
    get_product_details_parallel,
    get_reviews_parallel,
    clean_product_data,
    clean_review_data,
    save_to_csv,
    get_all_categories,
    log,
)
import argparse
from config import OUTPUT_DIR, BOOKS_CSV, REVIEWS_CSV, CHECKPOINT_FILE, REVIEWS_CHECKPOINT_FILE, PROXY_POOL

os.makedirs(OUTPUT_DIR, exist_ok=True)

BOOKS_FIELDNAMES = [
    "id",
    "sku",
    "name",
    "category_id",
    "breadcrumbs",
    "price",
    "list_price",
    "original_price",
    "discount",
    "discount_rate",
    "rating_average",
    "review_count",
    "quantity_sold",
    "all_time_quantity_sold",
    "author_name",
    "authors",
    "book_cover",
    "publisher_vn",
    "manufacturer",
    "publication_date",
    "dimensions",
    "number_of_page",
    "isbn13",
    "language_book",
    "current_seller",
    "other_sellers",
    "seller_id",
    "has_buynow",
    "has_ebook",
    "inventory_status",
    "day_ago_created",
]

REVIEWS_FIELDNAMES = [
    "id",
    "rating",
    "created_at",
    "is_photo",
    "score",
    "status",
    "thanked",
    "product_id",
    "product_sku",
    "user_name",
    "seller_name",
    "content",
]


# đọc file xem đã cào xong category nào rồi, nhỡ sập còn chạy tiếp được
def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                temp = json.load(f)
            res = set(temp.get("completed_categories", []))
            log(f"[CHECKPOINT] Loaded {len(res)} completed categories: {res}")
            return res
        except Exception as e:
            log(f"[CHECKPOINT] Failed to load checkpoint: {e}")
    return set()


def save_checkpoint(cats):
    try:
        with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"completed_categories": sorted(list(cats))},
                f,
                ensure_ascii=False,
                indent=2,
            )
        log(f"[CHECKPOINT] Saved: {sorted(cats)}")
    except Exception as e:
        log(f"[CHECKPOINT] Failed to save: {e}")


# check xem sku nào cào rồi thì lưu vô set để lát check trùng
def get_existing_skus(csv_path):
    if not os.path.exists(csv_path):
        return set()
    res = set()
    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            temp = csv.DictReader(f)
            for row in temp:
                sku = row.get("sku", "").strip()
                if sku:
                    res.add(sku)
        log(f"[RESUME] Found {len(res)} existing SKUs in {csv_path}")
    except Exception as e:
        log(f"[RESUME] Failed to read existing CSV: {e}")
    return res


def crawl_category_products(category_id):
    log(f"[CATEGORY] Starting category: {category_id}")

    items = get_products_by_category(category_id)
    log(f"[CATEGORY] Category {category_id}: {len(items)} products found")

    if not items:
        return []

    seen = set()
    unique = []
    for item in items:
        sku = item.get("sku")
        if sku and sku not in seen:
            seen.add(sku)
            unique.append(item)

    log(f"[CATEGORY] Unique products: {len(unique)}")

    ids = [p.get("id") for p in unique if p.get("id")]
    log(f"[CATEGORY] Getting details for {len(ids)} products...")

    details = get_product_details_parallel(ids)
    d_map = {d.get("id"): d for d in details if d}

    res = []
    for item in unique:
        pid = item.get("id")
        d = d_map.get(pid)
        if d:
            res.append({"listing": item, "detail": d, "category_id": category_id})

    log(f"[CATEGORY] Category {category_id} complete: {len(res)} products with details")
    return res


# lấy review của đống sản phẩm vừa cào
def crawl_reviews_for_products(items):
    info = [
        (i["detail"].get("id"), i["detail"].get("id") + 1, i["listing"].get("sku"))
        for i in items
        if i["detail"].get("id")
    ]

    log(f"[REVIEWS] Getting reviews for {len(info)} products...")

    raw = []
    if info:
        ids = [(pid, spid) for pid, spid, sku in info]
        sku_map = {pid: sku for pid, spid, sku in info}

        temp_revs = get_reviews_parallel(ids)

        for r in temp_revs:
            pid = r.get("product_id")
            r["product_sku"] = sku_map.get(pid, "")
        raw.extend(temp_revs)

    res = []
    for r in raw:
        pid = r.get("product_id")
        sku = r.get("product_sku")
        if not pid:
            continue

        temp = clean_review_data(r)
        temp["product_id"] = pid
        temp["product_sku"] = sku
        res.append(temp)

    log(f"[REVIEWS] Got {len(res)} reviews")
    return res


# ghi nối data vào file csv, chưa có file thì tạo mới kèm header
def append_reviews_to_csv(data, csv_path, fieldnames):
    if not data:
        return
    exists = os.path.exists(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            w.writeheader()
        w.writerows(data)
    log(f"[APPEND] Wrote {len(data)} reviews to {csv_path}")


def append_books_to_csv(data, csv_path, fieldnames):
    if not data:
        return
    exists = os.path.exists(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            w.writeheader()
        w.writerows(data)
    log(f"[APPEND] Wrote {len(data)} books to {csv_path}")


def p1():
    log("=" * 50)
    log("Tiki Book Crawler Starting")
    log("=" * 50)

    temp_path = os.path.join(os.path.dirname(__file__), "categories.json")
    if not os.path.exists(temp_path):
        log(f"Error: {temp_path} not found!")
        return

    cats = get_all_categories(temp_path)
    log(f"Loaded {len(cats)} categories")

    done_cats = load_checkpoint()
    old_skus = get_existing_skus(BOOKS_CSV)

    # chừa lại mấy cái chưa cào
    pending = [c for c in cats if c not in done_cats]
    log(f"Pending categories: {len(pending)} / {len(cats)}")
    if not pending:
        log("All categories already completed. Use --force to re-crawl.")

    log("\n" + "=" * 50)
    log("PHASE 1: Crawling Products")
    log("=" * 50)

    all_items = []

    for cid in pending:
        items = crawl_category_products(cid)
        all_items.extend(items)

        # cào xong danh mục nào thì ghi nối luôn
        new_books = []
        for i in items:
            sku = i["listing"].get("sku", "").strip()
            if sku and sku not in old_skus:
                old_skus.add(sku)
                temp = clean_product_data(i["listing"], i["detail"], i["category_id"])
                if temp:
                    new_books.append(temp)

        if new_books:
            append_books_to_csv(new_books, BOOKS_CSV, BOOKS_FIELDNAMES)

        done_cats.add(cid)
        save_checkpoint(done_cats)

def get_top_categories(n):
    cats_path = os.path.join(os.path.dirname(__file__), "categories.json")
    with open(cats_path, "r", encoding="utf-8") as f:
        cats = json.load(f)
    top = sorted(cats, key=lambda x: x["quantity"], reverse=True)[:n]
    return {c["id"]: c["category"] for c in top}


def get_books_by_categories(csv_path, target_category_ids):
    if not os.path.exists(csv_path):
        return []
    target_ids = {str(cid) for cid in target_category_ids}
    books = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 4:
                continue
            cid = str(row[3]).strip()
            if cid in target_ids:
                books.append({"id": row[0].strip(), "sku": row[1].strip(), "category_id": cid})
    return books


def load_reviews_checkpoint():
    if os.path.exists(REVIEWS_CHECKPOINT_FILE):
        try:
            with open(REVIEWS_CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                temp = json.load(f)
            res = set(temp.get("completed_skus", []))
            log(f"[CHECKPOINT] Loaded {len(res)} completed skus")
            return res
        except:
            pass
    return set()


def save_reviews_checkpoint(skus):
    try:
        with open(REVIEWS_CHECKPOINT_FILE, "w", encoding="utf-8") as f:
            json.dump({"completed_skus": sorted(list(skus))}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        log(f"[CHECKPOINT] Failed to save: {e}")


def p2(top_n: int):
    log("=" * 50)
    log(f"PHASE 2: Crawling reviews for top {top_n} categories")
    log("=" * 50)

    top_cats = get_top_categories(top_n)
    log(f"Top categories: {top_cats}")

    books = get_books_by_categories(BOOKS_CSV, top_cats.keys())
    log(f"Books found in top categories: {len(books)}")

    if not books:
        log("No books found.")
        return

    done_skus = load_reviews_checkpoint()
    pending = [b for b in books if b.get("sku", "").strip() not in done_skus]
    log(f"Pending books: {len(pending)} / {len(books)}")

    if not pending:
        log("All books already completed.")
        return

    log(f"Getting reviews for {len(pending)} books...")

    batch_size = 50
    total_batches = (len(pending) + batch_size - 1) // batch_size

    for batch_idx in range(total_batches):
        batch = pending[batch_idx * batch_size : (batch_idx + 1) * batch_size]
        log(f"[BATCH {batch_idx + 1}/{total_batches}] Processing {len(batch)} books...")

        batch_ids = []
        batch_sku_map = {}
        for b in batch:
            bid = b.get("id", "")
            sku = b.get("sku", "").strip()
            if bid:
                pid = int(bid)
                batch_ids.append((pid, pid + 1))
                batch_sku_map[pid] = sku

        raw_revs = get_reviews_parallel(batch_ids)

        for r in raw_revs:
            pid = r.get("product_id")
            r["product_sku"] = batch_sku_map.get(pid, "")

        res = []
        for r in raw_revs:
            pid = r.get("product_id")
            sku = r.get("product_sku")
            if not pid:
                continue
            temp = clean_review_data(r)
            temp["product_id"] = pid
            temp["product_sku"] = sku
            res.append(temp)

        if res:
            append_reviews_to_csv(res, REVIEWS_CSV, REVIEWS_FIELDNAMES)
            log(f"[BATCH {batch_idx + 1}/{total_batches}] Saved {len(res)} reviews")

        for b in batch:
            sku = b.get("sku", "").strip()
            if sku:
                done_skus.add(sku)
        save_reviews_checkpoint(done_skus)

    log(f"Reviews crawl complete")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--book", action="store_true")
    group.add_argument("--review", type=int, nargs="?", const=10, metavar="N",
                       help="crawl reviews for top N categories (default: 10)")

    args = parser.parse_args()
    if args.book:
        p1()
    elif args.review is not None:
        p2(args.review)


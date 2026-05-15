import requests
import time
import json
import csv
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from queue import Queue

from config import (
    API_LISTING_URL,
    API_PRODUCT_URL,
    API_REVIEWS_URL,
    HEADERS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY, 
    LISTING_LIMIT,
    VERBOSE,
    EXCLUDED_FIELDS,
    REVIEW_EXCLUDED_FIELDS,
    OUTPUT_DIR,
    MAX_WORKERS_DETAILS,
    MAX_WORKERS_REVIEWS,
    PROXY_POOL,
    WORKERS_PER_PROXY,
)
import config as config_module

sys.stdout.reconfigure(line_buffering=True)

DELAY_BETWEEN_REQUESTS = config_module.DELAY_BETWEEN_REQUESTS
DELAY_BETWEEN_DETAIL_REQUESTS = config_module.DELAY_BETWEEN_DETAIL_REQUESTS
DELAY_BETWEEN_REVIEW_REQUESTS = config_module.DELAY_BETWEEN_REVIEW_REQUESTS

rate_limit_count = 0
rate_limit_increase_factor = 1.5
rate_limit_max_delay = 2.0

_worker_id = threading.local()


class ProxyManager:
    def __init__(self, proxy_list, workers_per_proxy=2):
        self.proxies = proxy_list
        self.workers_per_proxy = workers_per_proxy
        self.proxy_queue = Queue()
        self.worker_proxy_map = {}
        for i in range(100):
            proxy_idx = (i // workers_per_proxy) % len(proxy_list)
            self.worker_proxy_map[i] = proxy_list[proxy_idx]

    def get_proxy_for_worker(self, worker_id):
        return self.worker_proxy_map.get(worker_id % 100, self.proxies[0])

    def get_proxy_by_index(self, index):
        return self.proxies[index % len(self.proxies)]


proxy_manager = ProxyManager(PROXY_POOL, WORKERS_PER_PROXY)


# -----MY HELPER------
def log(msg, verbose_only=False):
    if verbose_only and not config_module.VERBOSE:
        return
    temp = threading.current_thread().name
    print(f"[{time.strftime('%H:%M:%S')}] [{temp}] {msg}", flush=True)


def set_worker_id(worker_id):
    _worker_id.id = worker_id


def get_worker_id():
    return getattr(_worker_id, "id", 0)


# tăng thời gian chờ khi bị chặn
def increase_delay():
    global \
        DELAY_BETWEEN_REQUESTS, \
        DELAY_BETWEEN_DETAIL_REQUESTS, \
        DELAY_BETWEEN_REVIEW_REQUESTS, \
        rate_limit_count
    rate_limit_count += 1
    temp = DELAY_BETWEEN_REQUESTS

    DELAY_BETWEEN_REQUESTS = min(
        DELAY_BETWEEN_REQUESTS * rate_limit_increase_factor, rate_limit_max_delay
    )
    DELAY_BETWEEN_DETAIL_REQUESTS = min(
        DELAY_BETWEEN_DETAIL_REQUESTS * rate_limit_increase_factor, rate_limit_max_delay
    )
    DELAY_BETWEEN_REVIEW_REQUESTS = min(
        DELAY_BETWEEN_REVIEW_REQUESTS * rate_limit_increase_factor, rate_limit_max_delay
    )

    log(
        f"[RATE LIMIT] Xử lí xong mấy cái trùng! Tăng delays: {temp:.3f}s -> {DELAY_BETWEEN_REQUESTS:.3f}s (count: {rate_limit_count})"
    )


# reset lại thời gian chờ
def reset_delay():
    global \
        DELAY_BETWEEN_REQUESTS, \
        DELAY_BETWEEN_DETAIL_REQUESTS, \
        DELAY_BETWEEN_REVIEW_REQUESTS
    DELAY_BETWEEN_REQUESTS = config_module.DELAY_BETWEEN_REQUESTS
    DELAY_BETWEEN_DETAIL_REQUESTS = config_module.DELAY_BETWEEN_DETAIL_REQUESTS
    DELAY_BETWEEN_REVIEW_REQUESTS = config_module.DELAY_BETWEEN_REVIEW_REQUESTS


def clean_html(text):
    if not text:
        return ""
    import re

    temp = re.sub(r"<[^>]+>", "", str(text))
    temp = " ".join(temp.split())
    return temp.strip()


def clean_product_data(listing_data, detail_data, category_id=None):
    if not listing_data:
        return {}

    res = {}
    res["id"] = listing_data.get("id")
    res["sku"] = listing_data.get("sku")
    res["name"] = listing_data.get("name")

    if category_id:
        res["category_id"] = category_id

    if detail_data and "breadcrumbs" in detail_data:
        try:
            temp = detail_data["breadcrumbs"]
            if isinstance(temp, list):
                ids = []
                for b in temp:
                    if isinstance(b, dict) and b.get("category_id"):
                        ids.append(str(b["category_id"]))
                res["breadcrumbs"] = ",".join(ids)
        except:
            pass

    res["price"] = listing_data.get("price")
    res["list_price"] = listing_data.get("list_price")
    res["original_price"] = detail_data.get("original_price") if detail_data else None
    res["discount"] = listing_data.get("discount")
    res["discount_rate"] = listing_data.get("discount_rate")
    res["rating_average"] = listing_data.get("rating_average")
    res["review_count"] = listing_data.get("review_count")

    temp = listing_data.get("quantity_sold")
    if isinstance(temp, dict):
        res["quantity_sold"] = temp.get("value", 0)
    else:
        res["quantity_sold"] = temp

    res["all_time_quantity_sold"] = (
        detail_data.get("all_time_quantity_sold") if detail_data else None
    )
    res["author_name"] = listing_data.get("author_name")

    if detail_data and "authors" in detail_data and detail_data["authors"]:
        try:
            temp = detail_data["authors"]
            if isinstance(temp, list):
                s = ", ".join([a.get("name", "") for a in temp if a.get("name")])
                res["authors"] = s
        except:
            pass

    fields = [
        "book_cover",
        "publisher_vn",
        "manufacturer",
        "publication_date",
        "dimensions",
        "number_of_page",
        "isbn13",
        "language_book",
    ]

    if detail_data and "specifications" in detail_data:
        try:
            temp = detail_data["specifications"]
            if isinstance(temp, list):
                for spec in temp:
                    for attr in spec.get("attributes", []):
                        code = attr.get("code")
                        val = attr.get("value")
                        if code in fields and val:
                            res[code] = val
        except:
            pass

    if (
        detail_data
        and "current_seller" in detail_data
        and detail_data["current_seller"]
    ):
        try:
            temp = detail_data["current_seller"]
            if isinstance(temp, dict):
                res["current_seller"] = temp.get("name", "")
                res["seller_id"] = temp.get("id")
        except:
            pass

    if detail_data and "other_sellers" in detail_data and detail_data["other_sellers"]:
        try:
            temp = detail_data["other_sellers"]
            if isinstance(temp, list):
                names = [s.get("name", "") for s in temp if s.get("name")]
                res["other_sellers"] = ";".join(names)
        except:
            pass

    res["has_buynow"] = detail_data.get("has_buynow") if detail_data else None
    res["has_ebook"] = listing_data.get("has_ebook")
    res["inventory_status"] = listing_data.get("inventory_status")
    res["day_ago_created"] = detail_data.get("day_ago_created") if detail_data else None

    if not res.get("book_cover"):
        res["book_cover"] = listing_data.get("book_cover")

    return res


def clean_review_data(review_data):
    if not review_data:
        return {}

    fields = {
        "id",
        "rating",
        "created_at",
        "is_photo",
        "score",
        "status",
        "thanked",
        "product_id",
        "product_sku",
    }
    res = {}

    for k in fields:
        if k in review_data and review_data[k] is not None:
            temp = review_data[k]
            if isinstance(temp, str) and ("<" in temp or ">" in temp):
                temp = clean_html(temp)
            res[k] = temp

    if "created_by" in review_data and review_data["created_by"]:
        try:
            temp = review_data["created_by"]
            if isinstance(temp, dict):
                res["user_name"] = temp.get("name", "")
        except:
            pass

    if "seller" in review_data and review_data["seller"]:
        try:
            temp = review_data["seller"]
            if isinstance(temp, dict):
                res["seller_name"] = temp.get("name", "")
        except:
            pass

    if "content" in review_data and review_data["content"]:
        res["content"] = clean_html(review_data["content"])

    return res


def save_to_csv(data, filepath, fieldnames=None):
    if not data:
        print(f"No data to save to {filepath}")
        return

    if fieldnames is None:
        fieldnames = list(data[0].keys())

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(data)

    print(f"Saved {len(data)} records to {filepath}")


def get_all_categories(filepath="sample.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        temp = json.load(f)
    return [cat["id"] for cat in temp]


def make_request(url, params=None, retries=MAX_RETRIES, worker_id=None):
    time.sleep(DELAY_BETWEEN_REQUESTS)

    if worker_id is None:
        worker_id = get_worker_id()

    temp = proxy_manager.get_proxy_for_worker(worker_id)
    p = {"http": temp, "https": temp} if temp else None
    ip = "OWN IP" if temp is None else "PROXY"
    ep = url.split("/")[-1] if "/" in url else url
    st = time.time()

    for i in range(retries):
        try:
            name = threading.current_thread().name
            verbose_only = True

            res = requests.get(
                url, params=params, headers=HEADERS, timeout=REQUEST_TIMEOUT, proxies=p
            )
            t = time.time() - st

            if res.status_code == 429:
                verbose_only = True
                increase_delay()
                if i < retries - 1:
                    log(
                        f"[Worker {worker_id}] [{ip}] Retrying in {RETRY_DELAY * 2}s...",
                        verbose_only=True,
                    )
                    time.sleep(RETRY_DELAY * 2)
                    continue
                else:
                    raise requests.exceptions.RequestException(
                        "Rate limited after retries"
                    )

            res.raise_for_status()
            log(
                f"[Worker {worker_id}] [{ip}] thành công: {ep} ({t:.2f}s) - Status: {res.status_code}",
                verbose_only=True,
            )

            try:
                data = res.json()
                if isinstance(data, dict):
                    code = data.get("error_code", data.get("code", ""))
                    msg = data.get("message", data.get("error", ""))
                    if "rate" in str(code).lower() or "rate" in str(msg).lower():
                        verbose_only = True
                        increase_delay()
                    if "too many" in str(msg).lower():
                        verbose_only = True
                        increase_delay()
                return data
            except:
                return res.json()

        except requests.exceptions.RequestException as e:
            if i < retries - 1:
                time.sleep(RETRY_DELAY)
            else:
                raise


# lấy sản phẩm theo danh mục
def get_products_by_category(category_id, max_pages=None):
    res = []
    p = 1

    while True:
        params = {
            "limit": LISTING_LIMIT,
            "sort": "top_seller",
            "page": p,
            "category": category_id,
        }

        try:
            data = make_request(API_LISTING_URL, params)
            items = data.get("data", [])

            if not items:
                log(
                    f"[DEBUG] Không tìm thấy sản phẩm nào. Response: {data}",
                    verbose_only=True,
                )
                break

            for item in items:
                item["category_id"] = category_id

            res.extend(items)

            temp = data.get("paging", {})
            if max_pages and p >= max_pages:
                break
            if p >= temp.get("last_page", p):
                break

            p += 1

        except Exception as e:
            log(
                f"[DEBUG] Exception in get_products_by_category: {e}", verbose_only=True
            )
            break

    return res


def get_product_detail(product_id):
    time.sleep(DELAY_BETWEEN_DETAIL_REQUESTS)

    temp = product_id + 1

    params = {"platform": "web", "spid": temp, "version": 3}

    try:
        return make_request(
            f"{API_PRODUCT_URL}/{product_id}", params, retries=MAX_RETRIES
        )
    except Exception:
        return None


def get_reviews(product_id, spid=None):
    if spid is None:
        spid = product_id + 1

    time.sleep(DELAY_BETWEEN_REVIEW_REQUESTS)

    res = []
    p = 1
    tp = 1

    while True:
        params = {
            "limit": 10,
            "include": "comments,contribute_info,attribute_vote_summary",
            "sort": "score|desc,id|desc,stars|all",
            "page": p,
            "spid": spid,
            "product_id": product_id,
        }

        try:
            data = make_request(API_REVIEWS_URL, params)
            items = data.get("data", [])

            if not items:
                break

            res.extend(items)

            temp = data.get("paging", {})
            t = temp.get("total", 0)
            tp = temp.get("last_page", 1)

            log(
                f"[REVIEWS] Sản phẩm  {product_id}: trang {p}/{tp}, got {len(items)} reviews (Tổng cộng: {t})",
                verbose_only=True,
            )

            if p >= tp:
                break

            p += 1

        except Exception:
            break

    log(
        f"[REVIEWS] Sản phẩm {product_id}: HOÀN THÀNH - {len(res)} reviews fetched all",
        verbose_only=True,
    )
    return res


def get_product_details_parallel(product_ids):
    res = []
    f = 0
    e = 0
    n = len(product_ids)
    c = 0

    def worker_func(product_id, worker_idx):
        set_worker_id(worker_idx)
        try:
            detail = get_product_detail(product_id)
            return detail, product_id, "success"
        except Exception:
            return None, product_id, "error"

    with ThreadPoolExecutor(max_workers=MAX_WORKERS_DETAILS) as executor:
        futs = {}
        for idx, pid in enumerate(product_ids):
            w_idx = idx % MAX_WORKERS_DETAILS
            futs[executor.submit(worker_func, pid, w_idx)] = pid

        for fut in as_completed(futs):
            detail, pid, status = fut.result()
            c += 1
            if detail:
                res.append(detail)
                log(
                    f"[PROGRESS] Details: {c}/{n} hoàn thành ({c * 100 // n}%)",
                    verbose_only=True,
                )
            elif status == "error":
                f += 1
            else:
                e += 1

    log(f"=== DETAILS HOÀN THÀNH: {len(res)} success, {f} failed, {e} empty ===")
    if f > 0:
        log(f"Failed to get details (exceptions) for {f} products")
    if e > 0:
        log(f"Empty response for {e} products")

    return res


def get_reviews_parallel(product_ids_spid):
    res = []
    n = len(product_ids_spid)
    c = 0

    def worker_func(product_id, spid, worker_idx):
        set_worker_id(worker_idx)
        try:
            return get_reviews(product_id, spid)
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS_REVIEWS) as executor:
        futs = {}
        for idx, (pid, spid) in enumerate(product_ids_spid):
            w_idx = idx % MAX_WORKERS_REVIEWS
            futs[executor.submit(worker_func, pid, spid, w_idx)] = (pid, spid)

        for fut in as_completed(futs):
            items = fut.result()
            c += 1
            res.extend(items)
            log(
                f"[PROGRESS] Reviews: {c}/{n} hoàn thành ({c * 100 // n}%)",
                verbose_only=True,
            )

    log(f"=== REVIEWS HOÀN THÀNH: {len(res)} total reviews ===")
    return res

import os

VERBOSE = False
temp = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(temp, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

API_LISTING_URL = "https://tiki.vn/api/personalish/v1/blocks/listings"
API_PRODUCT_URL = "https://tiki.vn/api/v2/products"
API_REVIEWS_URL = "https://tiki.vn/api/v2/reviews"

# giả trình duyệt người dùng để né bị chặn
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

REQUEST_TIMEOUT = 30
MAX_RETRIES = 5
RETRY_DELAY = 2

DELAY_BETWEEN_REQUESTS = 0.3
DELAY_BETWEEN_DETAIL_REQUESTS = 0.3
DELAY_BETWEEN_REVIEW_REQUESTS = 0.3

PHASE2_DELAY = 0.1
PHASE2_DETAIL_DELAY = 0.05
PHASE2_REVIEW_DELAY = 0.1

PROXY_HOST = "74.81.32.203"
PROXY_PORT = "3119"
PROXY_USERNAME = "wihveu"
PROXY_PASSWORD = "kruydrva"
PROXY_URL = None

PROXY_POOL = [None]
WORKERS_PER_PROXY = 1

MAX_WORKERS_DETAILS = 4
MAX_WORKERS_REVIEWS = 4
MAX_WORKERS_LISTING = 2

PHASE2_MAX_WORKERS_DETAIL = 2
PHASE2_MAX_WORKERS_REVIEW = 2

# số sản phẩm mỗi trang lúc cào danh mục
LISTING_LIMIT = 40

# đường dẫn mấy file lưu data với checkpoint
BOOKS_CSV = os.path.join(OUTPUT_DIR, "books.csv")
REVIEWS_CSV = os.path.join(OUTPUT_DIR, "reviews.csv")
CHECKPOINT_FILE = os.path.join(OUTPUT_DIR, "checkpoint.json")
REVIEWS_CHECKPOINT_FILE = os.path.join(OUTPUT_DIR, "reviews_checkpoint.json")

# list mấy key rác không thèm lấy products
EXCLUDED_FIELDS = {
    "thumbnail_url",
    "thumbnail_width",
    "thumbnail_height",
    "url_key",
    "url_path",
    "short_url",
    "short_url",
    "badges",
    "badges_new",
    "badges_v3",
    "tracking_info",
    "impression_info",
    "visible_impression_info",
    "advertisement",
    "installment_info",
    "installment_info_v2",
    "installment_info_v3",
    "promitions",
    "services_and_promotions",
    "gift_item_title",
    "url_attendant_input_form",
    "option_color",
    "stock_item",
    "is_flower",
    "is_gift_card",
    "has_buynow",
    "has_ebook",
    "data_version",
    "is_baby_milk",
    "is_acoholic_drink",
    "video_url",
    "is_seller_in_chat_whitelist",
    "is_tier_pricing_available",
    "is_tier_pricing_eligible",
    "return_policy",
    "warranty_policy",
    "warranty_info",
    "return_and_exchange_policy",
    "benefits",
    "product_links",
    "other_sellers",
    "installment_info",
    "tiki_live",
    "availability",
    "salable_type",
    "shippable",
    "is_visible",
    "meta_title",
    "meta_description",
    "meta_keywords",
    "primary_category_path",
    "product_reco_score",
}


# list mấy key rác không lấy review
REVIEW_EXCLUDED_FIELDS = {
    "images",
    "comment_count",
    "thank_count",
    "like_count",
    "contribute_info",
    "attribute_vote_summary",
    "comments",
}

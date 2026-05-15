# Tiki Book Crawler & Data Visualization

Web crawler for scraping book data and reviews from [Tiki.vn](https://tiki.vn), plus data visualization and analysis scripts.

---

Link Dataset: [Google Drive](https://drive.google.com/drive/folders/1lo6w1ZNBTsrAiu1gXUliYVCfbBxOYCtb?usp=sharing)

Link Database (You can create it by running `preprocessing.ipynb` after downloading the dataset): [Google Drive](https://drive.google.com/drive/folders/1SvfjnVJxyOCnbgvcqxGsuX3ieAzUxGI_?usp=sharing)

## Overview

- Dataset folder: `output/`
- Main crawler script: `main.py` with helpers `crawlers.py` and `config.py`
- Preprocessing and Analysis notebook: `preprocessing.ipynb`, `analysis.ipynb`
- Database: SQLite (`tiki_books.db`) for structured storage of products and reviews after running `preprocessing.ipynb`

**Note: When you download the dataset, please put them in the root folder of the project to have the correct path for the notebook.**
Example:
```project_root/
├── main.py 
├── preprocessing.ipynb
├── analysis.ipynb
├── output/ # dataset placed here
│   ├── books.csv  
│   └── reviews.csv
|   ...
├── database/
```

About the database, the notebook `preprocessing.ipynb` will create a SQLite database named `tiki_books.db` in the `database/` folder and populate it with cleaned and structured data from the CSV files. If by some reason you want to rerun this notebook, please delete the existing `tiki_books.db` file first.



## Prerequisites

- **Python 3.10+**
- **pip**

---

## Setup

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Crawlers

Before running, ensure the `categories.json` in root folder first, this file contains the category ids that you want to crawl, we created it handmade.

This project has two main phases driven by `main.py` using CLI arguments.

### Phase 1 — Crawl Books by Category

Crawls all book products from each category listed in `categories.json`, fetches product details, and saves results to `output/books.csv`.

```bash
python main.py --book
```

**What it does:**
1. Reads category IDs from `categories.json`
2. Skips already-completed categories (via checkpoint — safe to re-run if interrupted)
3. Fetches product listings, details, and metadata per category
4. Deduplicates by SKU before appending to `output/books.csv`

---

### Phase 2 — Crawl Reviews for Top Categories

Before running Phase 2, ensure Phase 1 has completed at least once to populate `books.csv`.

Crawls user reviews for books from the top N categories in `books.csv`. Requires Phase 1 to have completed at least once.

```bash
# Reviews for top 10 categories (default)
python main.py --review

# Reviews for top N categories
python main.py --review 20
```

**What it does:**
1. Reads `books.csv` and selects books from the top N categories (by quantity)
2. Skips already-crawled books (via checkpoint — safe to re-run)
3. Fetches paginated reviews in batches of 50
4. Appends results to `output/reviews.csv`

---

## Other Scripts

### `get_full_categories.py` — Build Full Category Tree

Fetches the complete category hierarchy (parent-child relationships) from product breadcrumbs and saves to `full_categories.json`.

```bash
python get_full_categories.py
```

This script need to be run before running the notebook `preprocessing.ipynb` to have the full category tree for analysis.

---

## Output Folder (Dataset)

| File | Description |
|---|---|
| `output/books.csv` | Book products with price, rating, author, publisher, specs, seller info |
| `output/reviews.csv` | User reviews with rating, content, user, timestamps |
| `category_mapping.csv` | Mapping of category IDs to names (handmade) |
| `books_cleaned.csv` | Cleaned and preprocessed book data (after running `preprocessing.ipynb`) |
| `reviews_cleaned.csv` | Cleaned and preprocessed review data (after running `preprocessing.ipynb`) |

---

## Configuration

Key settings in `config.py`:

| Variable | Default | Description |
|---|---|---|
| `LISTING_LIMIT` | `40` | Products per page when listing |
| `MAX_WORKERS_DETAILS` | `4` | Parallel detail fetch threads |
| `MAX_WORKERS_REVIEWS` | `4` | Parallel review fetch threads |
| `REQUEST_TIMEOUT` | `30` | HTTP request timeout (seconds) |
| `MAX_RETRIES` | `5` | Max retries on failure |
| `DELAY_BETWEEN_*` | `0.3` | Rate-limit delay between requests (seconds) |
| `PROXY_POOL` | `[None]` | Proxy list (set to `None` to use direct IP) |

To use proxies, set `PROXY_POOL` in `config.py` with your proxy addresses.

# 🌐 Medica Scraping & Offline Server Generator

This project scrapes a website, downloads all required assets (HTML, CSS, JS, images, PDFs, videos).

---

## 📁 Project Structure

```text
web_scrap/
│
├── DEV/
│   ├── executables/
│   │   ├── 1_scrap_site.py
│   │   ├── 2_asset_csv.py
│   │   ├── 3_save_assets.py
│   │   ├── 4_make_server.py
│   │   │
│   │   └── resources/
│   │   │   ├── cookie.json
│   │   │   └── storage.json
│   │   │
│   │   └── store_assets_scripts/
│   │       ├── store_css.py
│   │       ├── store_images.py
│   │       ├── store_js.py
│   │       ├── store_pdfs.py
│   │       └── store_video.py
│   │
│   ├── .env
│   └── config.py
│
├── venv/
└── README.md
```

## ⚙️ Prerequisites
* Python 3+
* Google Chrome (for Playwright)

## 🚀 Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/ad-harshsharma-1804/medica_scrap.git
cd web_scrap
```
### 2️⃣ Create & Activate Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```
### 3️⃣ Install Dependencies
```bash
pip install playwright scipy beautifulsoup4 python-dotenv requests
playwright install
```

## 🔧 Configuration

### 1️⃣ Environment Variables
Edit DEV/.env and set the following:

```text
SITE_ROOT=<your_site_folder_name>
SERVER_ROOT=<your_server_folder_name>
BASE_SITE=https://organization.xyz
```
Notes:
* SITE_ROOT → where scraped HTML & assets are stored
* SERVER_ROOT → final local server output
* BASE_SITE → target website root URL

## 🔐 Cloudflare (Important)
The site is protected by Cloudflare:

1. Open the target site in your browser
2. Open DevTools → Application → Cookies → Site Domain
3. Copy cookies like:
    * __cf_bm
    * cf_clearance

Paste them into:
DEV/executables/resources/cookie.json

## 🧩 Execution Pipeline
Run the following commands from the DEV directory, in order:

### 1️⃣ Scrape HTML Pages

```bash
python3 -u executables/1_scrap_site.py
```
### 2️⃣ Extract Asset URLs

```bash
python3 -u executables/2_asset_csv.py
```
This creates crawl_assets.csv containing all discovered assets.

### 3️⃣ Download Assets

```bash
python3 -u executables/3_save_assets.py
```

Downloads:
* CSS
* JavaScript
* Images
* PDFs
* Videos

Assets are normalized and stored correctly.

### 4️⃣ Generate Local Server

```bash
python3 -u executables/4_make_server.py
```

## 🌍 Run Local Server
```bash
cd <SERVER_ROOT>
python -m http.server
```
Open in browser:
http://localhost:{PORT}

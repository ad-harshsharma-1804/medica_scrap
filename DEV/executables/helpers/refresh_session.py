import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# ================= PATH SETUP =================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from config import BASE_SITE, STORAGE_FILE, COOKIE_FILE

# ================= MAIN =================

def refresh_session():
    print("\n🔐 Refreshing Playwright session storage\n")

    if not COOKIE_FILE.exists():
        raise FileNotFoundError(f"❌ cookie.json not found → {COOKIE_FILE}")

    with open(COOKIE_FILE, "r", encoding="utf-8") as f:
        cookies = json.load(f)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=False
        )

        context = browser.new_context()

        # 🔑 Inject cookies
        context.add_cookies(cookies)

        page = context.new_page()
        page.goto(BASE_SITE, timeout=60000)

        print("\n🧪 Browser opened")
        print("👉 Solve Cloudflare / login manually")
        print("👉 WAIT until the real homepage fully loads")
        input("\n✅ Press ENTER to save session...")

        # 💾 Save storage
        STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        context.storage_state(path=STORAGE_FILE)

        print(f"\n💾 Session saved successfully → {STORAGE_FILE}")

        browser.close()


# ================= ENTRY =================

if __name__ == "__main__":
    refresh_session()

import shutil
import sys
from pathlib import Path

# ===== CONFIG =====

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from config import SERVER_ROOT, HTML_DIR, ASSETS_DIR

ASSET_TYPES = ["css", "js", "images", "pdfs", "videos"]


# ================= HELPERS =================

def reset_server_root():
    if SERVER_ROOT.exists():
        shutil.rmtree(SERVER_ROOT)
    SERVER_ROOT.mkdir(parents=True)
    print(f"🧹 Reset server root: {SERVER_ROOT}")


def merge_tree(src: Path, dest: Path):
    """
    Copies files EXACTLY as they exist.
    No renaming. No hashing. No URL logic.
    """
    if not src.exists():
        return

    for item in src.rglob("*"):
        if item.is_dir():
            continue

        target = dest / item.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)

        if not target.exists():
            shutil.copy2(item, target)

    print(f"  ✔ Merged {src} → {dest}")


# ================= BUILD =================

def build_server_root():
    print("\n🚀 Building real server root\n")

    reset_server_root()

    # 1️⃣ HTML → server root
    print("📄 Copying HTMLs")
    merge_tree(HTML_DIR, SERVER_ROOT)

    # 2️⃣ Assets → server root
    print("\n📦 Merging assets")
    for asset_type in ASSET_TYPES:
        merge_tree(ASSETS_DIR / asset_type, SERVER_ROOT)

    print("\n✅ Server-ready structure created")
    print("\n🌐 Run:")
    print(f"   cd {SERVER_ROOT}")
    print("   python -m http.server #portnumber_optional")


# ================= ENTRY =================

if __name__ == "__main__":
    build_server_root()


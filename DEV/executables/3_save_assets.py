from store_assets_scripts.store_images import save_images
from store_assets_scripts.store_js import save_js
from store_assets_scripts.store_css import save_css
from store_assets_scripts.store_pdfs import save_pdfs
from store_assets_scripts.store_video import save_videos

def main():
    print("\n📦 Saving images...")
    save_images()

    print("\n📦 Saving JavaScript...")
    save_js()

    print("\n📦 Saving CSS...")
    save_css()

    print("\n📦 Saving PDFs...")
    save_pdfs()

    print("\n📦 Saving videos...")
    save_videos()

    print("\n✅ All assets saved successfully")


if __name__ == "__main__":
    main()

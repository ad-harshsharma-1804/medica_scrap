from s1_scrap_site import run_crawler
from s2_asset_csv import extract_assets
from s3_save_assets import save_assets
from s4_css_assets_csv import extract_css_assets
from s5_save_css_assets import save_assets
from s6_make_server import build_server_root

def main():
    run_crawler()
    extract_assets()
    save_assets()
    extract_css_assets()
    save_assets()
    build_server_root()

if __name__ == "__main__":
    main()

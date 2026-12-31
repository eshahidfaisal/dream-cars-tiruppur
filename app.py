import json
from pathlib import Path
from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Dream Cars Tiruppur", layout="wide")

st.markdown("""
    <style>
        .block-container { padding: 0rem !important; max-width: 100% !important; }
        header[data-testid="stHeader"] { display: none; }
    </style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".jfif", ".bmp"}
RAW_BASE = "https://raw.githubusercontent.com/eshahidfaisal/dream-cars-tiruppur/main"


def to_raw_url(path: Path) -> str:
    rel = path.relative_to(BASE_DIR).as_posix()
    return f"{RAW_BASE}/{quote(rel, safe='/')}"


def find_car_images(car_key: str, limit: int = 10) -> list[str]:
    raw_tokens = [t for t in car_key.lower().replace("-", " ").split() if t]
    tokens = [t for t in raw_tokens if t not in {"maruthi", "maruti", "mahindra", "mahendra"}] or raw_tokens

    roots = [d for d in (BASE_DIR / "cars", BASE_DIR) if d.exists()]
    files: list[Path] = []

    for root in roots:
        for p in root.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in IMG_EXTS:
                continue
            if p.name.lower() == "logo.jpg":
                continue
            haystack = f"{p.parent.name} {p.stem}".lower()
            if any(tok in haystack for tok in tokens):
                files.append(p)

    unique_files = sorted(
        {p.resolve(): p for p in files}.values(),
        key=lambda x: x.name.lower(),
    )
    return [to_raw_url(p) for p in unique_files[:limit]]


html_path = BASE_DIR / "index.html"
if not html_path.exists():
    st.error("index.html missing in repository root.")
    st.stop()

logo_path = BASE_DIR / "logo.jpg"
logo_url = to_raw_url(logo_path) if logo_path.exists() else ""

swift_imgs = find_car_images("MARUTHI SWIFT VDI")
verna_imgs = find_car_images("HYUNDAI VERNA 1.6 SX")
scorpio_imgs = find_car_images("MAHENDRA SCORPIO VLX")

honda_city_imgs = find_car_images("HONDA CITY", limit=5)
if not honda_city_imgs and (BASE_DIR / "honda_city_sold.jpg").exists():
    honda_city_imgs = [to_raw_url(BASE_DIR / "honda_city_sold.jpg")]

html_code = html_path.read_text(encoding="utf-8")
if logo_url:
    html_code = html_code.replace('src="logo.jpg"', f'src="{logo_url}"')

html_code = html_code.replace("/*SWIFT_IMAGES_PLACEHOLDER*/", json.dumps(swift_imgs))
html_code = html_code.replace("/*VERNA_IMAGES_PLACEHOLDER*/", json.dumps(verna_imgs))
html_code = html_code.replace("/*SCORPIO_IMAGES_PLACEHOLDER*/", json.dumps(scorpio_imgs))
html_code = html_code.replace("/*HONDA_CITY_IMAGES_PLACEHOLDER*/", json.dumps(honda_city_imgs))
html_code = html_code.replace("/*HONDA_CITY_SOLD_VIDEO_PLACEHOLDER*/", '""')

components.html(html_code, height=1350, scrolling=True)
import os
import sys
import urllib.request
from pathlib import Path

FONTS = {
    "latin": "NotoSans-Regular.ttf",
    "devanagari": "NotoSansDevanagari-Regular.ttf",
    "bengali": "NotoSansBengali-Regular.ttf",
    "kannada": "NotoSansKannada-Regular.ttf",
    "malayalam": "NotoSansMalayalam-Regular.ttf",
}

FONT_URLS = {
    "NotoSans-Regular.ttf": "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSans/NotoSans-Regular.ttf",
    "NotoSansDevanagari-Regular.ttf": "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSansDevanagari/NotoSansDevanagari-Regular.ttf",
    "NotoSansBengali-Regular.ttf": "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSansBengali/NotoSansBengali-Regular.ttf",
    "NotoSansKannada-Regular.ttf": "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSansKannada/NotoSansKannada-Regular.ttf",
    "NotoSansMalayalam-Regular.ttf": "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSansMalayalam/NotoSansMalayalam-Regular.ttf",
}

def ensure_fonts():
    fonts_dir = Path("fonts")
    fonts_dir.mkdir(parents=True, exist_ok=True)
    
    missing = []
    for script, filename in FONTS.items():
        local_path = fonts_dir / filename
        if not local_path.exists():
            # Check system font dirs (Linux / Windows)
            system_candidates = [
                Path(f"/usr/share/fonts/truetype/noto/{filename}"),
                Path(f"/usr/share/fonts/noto/{filename}"),
                Path(f"/usr/share/fonts/{filename}"),
                Path(f"C:/Windows/Fonts/{filename}"),
            ]
            found = False
            for sc in system_candidates:
                if sc.exists():
                    import shutil
                    shutil.copyfile(sc, local_path)
                    print(f"Copied {filename} from {sc}")
                    found = True
                    break
            
            if not found:
                url = FONT_URLS.get(filename)
                print(f"Downloading {filename} from {url}...")
                try:
                    urllib.request.urlretrieve(url, local_path)
                    print(f"Downloaded {filename} ({local_path.stat().st_size} bytes)")
                except Exception as e:
                    print(f"Error fetching {filename}: {e}")
                    missing.append(filename)

    if missing:
        print(f"ERROR: Missing required fonts: {missing}", file=sys.stderr)
        return False
    print("All required fonts are present.")
    return True

if __name__ == "__main__":
    ok = ensure_fonts()
    if not ok:
        sys.exit(1)

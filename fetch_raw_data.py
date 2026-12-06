import hashlib
import sys
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

url = "https://uofi.box.com/shared/static/j7vduyrfodvo0w7a53db7lxbtym5jqwh.zip"
expected = "32c16089b90dd6244fced58df0c4c6ab28574988b6e8983b91cdf8307a7d5f72"

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
ZIP_PATH = ROOT / "raw_api_responses.zip"
SOURCES = ["musicbrainz", "lastfm"]

def already_present():
    """True if every source has a non-empty recordings folder."""
    for src in SOURCES:
        rec = RAW / src / "recordings"
        if not rec.is_dir() or not any(rec.iterdir()):
            return False
    return True

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def download():
    if "PASTE_" in url:
        sys.exit("Set `url` in fetch_raw_data.py to the Box direct link first.")
    print(f"Downloading raw API responses from Box to {ZIP_PATH.name} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(ZIP_PATH, "wb") as out:
        while chunk := resp.read(1 << 20):
            out.write(chunk)

def extract():
    RAW.mkdir(parents=True, exist_ok=True)
    raw_resolved = RAW.resolve()
    with zipfile.ZipFile(ZIP_PATH) as zf:
        for name in zf.namelist():  # refuse paths that escape data/raw/
            target = (RAW / name).resolve()
            if raw_resolved not in target.parents and target != raw_resolved:
                sys.exit(f"Unsafe path in archive: {name}")
        zf.extractall(RAW)

def write_markers():
    for src in SOURCES:
        marker = RAW / src / "collection_complete.txt"
        if not marker.exists():
            n = sum(1 for _ in (RAW / src / "recordings").glob("*.json"))
            marker.write_text(
                f"Restored from Box archive {datetime.now():%a %b %d %H:%M:%S %Y}\n"
                f"{n} recordings\n"
            )
        (RAW / "download_complete.txt").write_text(f"Raw API data ready {datetime.now():%Y-%m-%d %H:%M:%S}\n")
            
def main():
    if already_present():
        print("Raw API responses already in data/raw/; nothing to do.")
        write_markers()
        return

    if not ZIP_PATH.exists():
        download()

    actual = sha256(ZIP_PATH)
    if actual != expected:
        ZIP_PATH.unlink()
        sys.exit(
            "Hash mismatch: the downloaded file is not the expected archive.\n"
            f"  expected {expected}\n  got      {actual}\n"
            "Check that `url` is the Box *direct* link and the file is shared "
            "with 'People with the link'."
        )
    print("Hash verified.")

    extract()
    write_markers()
    ZIP_PATH.unlink()

    for src in SOURCES:
        n = sum(1 for _ in (RAW / src / "recordings").glob("*.json"))
        print(f"  {src}: {n} files")
    print("Done.")


if __name__ == "__main__":
    main()
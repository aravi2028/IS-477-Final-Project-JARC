import hashlib
import json
import glob
import subprocess
import sys
import time
import pandas as pd
import requests
import os

files = ["huggingface_spotify.csv",
         "new_spotify_stratified_sample.csv",
         "data/interim/musicbrainz_recordings.csv",
         "data/interim/lastfm_recordings.csv",
         "data/processed/integrated_tracks.csv",
         "data/processed/quality/pre_integration_quality.csv",
         "data/processed/integrated.db",
         "data/processed/quality/post_integration_quality.csv",
         "data/processed/quality/match_rates_by_genre.csv",
         "data/processed/quality/missingness.csv",
         "data/processed/quality/hand_check_sample.csv",
         "data/processed/cleaned_tracks.csv",
         "results/analysis_results.json"
         ]

git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output = True, text = True)
info = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "git_commit": git.stdout.strip() or None,
        "software": {"python": sys.version.split()[0],
                     "pandas": pd.__version__,
                     "requests": requests.__version__},
        "sources": {
            "spotify": {"url": "https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset",
                        "file": "dataset.csv, saved as huggingface_spotify.csv"},
            "musicbrainz": {"endpoint": "https://musicbrainz.org/ws/2/recording",
                            "query": "recording:<track name> AND artist:<first artist>, limit 5",
                            "rate_limit": "1.5 s between requests, up to 5 retries"},
            "lastfm": {"endpoint": "https://ws.audioscrobbler.com/2.0/",
                       "method": "track.getInfo, autocorrect=1",
                       "rate_limit": "0.3 s between requests"}},
        "raw_files": {},
        "collection_runs": {},
        "files": {}}

for source in ["musicbrainz", "lastfm"]:
    info["raw_files"][source] = len(glob.glob(f"data/raw/{source}/recordings/*.json"))
for log in glob.glob("logs/*.log"):
    with open(log, encoding="utf-8") as f:
        lines = [line for line in f if line.strip()]
    if lines:
        info["collection_runs"][log] = {"first": lines[0][:24], "last": lines[-1][:24], "lines": len(lines)}
missing = [path for path in files if not os.path.exists(path)]
if missing:
    sys.exit("provenance.py: these files don't exist yet:\n  " + "\n  ".join(missing))

for path in files:
    with open(path, "rb") as f:
        content = f.read()
    entry = {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}
    if path.endswith(".csv"):
        entry["rows"] = len(pd.read_csv(path))
    info["files"][path] = entry

with open("data/provenance.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent =2)

print ("Saved data/provenance.json with", len(info["files"]), "files")
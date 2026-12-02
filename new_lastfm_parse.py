import pandas as pd
import json
import os
import glob

raw = "data/raw/lastfm/recordings"
out = "data/interim/lastfm_recordings.csv"

rows=[]
for path in glob.glob(f"{raw}/*.json"):
    with open(path, encoding = "utf-8") as f:
        track = json.load(f)
    reply = track["response"]
    found = "track" in reply

    row = {"track_id": track["track_id"],
           "track_name": track["track_name"],
           "artists": track["artists"],
           "album_name": track["album_name"],
           "track_genre": track["track_genre"],
           "spotify_duration_ms": track["duration_ms"],
           "lastfm_found": found}

    if found:
        infor = reply["track"]
        tags = [t["name"] for t in infor.get("toptags", {}).get("tag", [])]
        duration = int(infor.get("duration") or 0)
        row["lastfm_name"] = infor.get("name")
        row["lastfm_artist"] = infor.get("artist", {}).get("name")
        row["lastfm_mbid"] = infor.get("mbid") or None
        row["lastfm_artist_mbid"] = infor.get("artist", {}).get("mbid") or None
        row["lastfm_album"] = infor.get("album", {}).get("title")
        row["lastfm_duration_ms"] = duration if duration >0 else None
        row["listeners"] = int(infor.get("listeners", 0))
        row["playcount"] = int(infor.get("playcount", 0))
        row["top_tags"] = "|".join(tags[:5]) or None
        row["lastfm_url"] = infor.get("url")
    rows.append(row)

df = pd.DataFrame(rows).sort_values(["track_genre", "track_id"])
os.makedirs("data/interim", exist_ok = True)
df.to_csv(out, index = False)

print(len(df), "rows saved to",out)
print(df["lastfm_found"].value_counts())
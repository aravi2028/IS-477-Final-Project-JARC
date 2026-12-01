import pandas as pd
import json
import os
import glob

raw = "data/raw/musicbrainz/recordings"
out = "data/interim/musicbrainz_recordings.csv"

rows=[]
for path in glob.glob(f"{raw}/*.json"):
    with open(path, encoding = "utf-8") as f:
        track = json.load(f)
    recordings = track["response"].get("recordings", [])
    spotify_ms = track["duration_ms"]
    closest = None
    dif = None
    for rec in recordings:
        if rec.get("length") is None:
            dif_1 = None
        else:
            dif_1 = abs(rec["length"] - spotify_ms) / 1000
        if closest is None:
            closest, dif = rec, dif_1
            continue

        sco = rec.get("score", 0)
        best_sco = closest.get("score", 0)
        comp = dif_1 if dif_1 is not None else 9999
        best_comp = dif if dif is not None else 9999
        if sco > best_sco or (sco == best_sco and comp < best_comp):
            closest, dif = rec, dif_1

    if closest is None:
        match = "no_match"
    elif closest.get("score", 0) == 100 and (dif is None or dif <=5):
        match = "High"
    elif closest.get("score", 0) >= 90 and (dif is None or dif <=15):
        match = "Medium"
    else:
        match = "Low"

    row = {"track_id": track["track_id"],
           "track_name": track["track_name"],
           "artists": track["artists"],
           "album_name": track["album_name"],
           "track_genre": track["track_genre"],
           "spotify_duration_ms": spotify_ms,
           "mb_n_candidates": len(recordings),
           "match_confidence": match,}
    if closest is not None:
        credits = closest.get("artist-credit", [])
        row["recording_mbid"] = closest.get("id")
        row["mb_title"] = closest.get("title")
        row["mb_score"] = closest.get("score")
        row["mb_length_ms"] = closest.get("length")
        row["length_dif_s"] = dif
        row["mb_artist"] = credits[0]["name"] if credits else None
        row["artist_mbid"] = credits[0]["artist"]["id"] if credits else None
        row["first_release_date"] = closest.get("first-release-date")
        row["isrcs"] = "|".join(closest.get("isrcs", [])) or None
    rows.append(row)

df = pd.DataFrame(rows).sort_values(["track_genre", "track_id"])
os.makedirs("data/interim", exist_ok = True)
df.to_csv(out, index = False)

print(len(df), "rows saved to",out)
print(df["match_confidence"].value_counts())

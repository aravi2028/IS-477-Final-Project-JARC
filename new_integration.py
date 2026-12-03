import pandas as pd
import sqlite3
import os

sample = "new_spotify_stratified_sample.csv"
mb_file = "data/interim/musicbrainz_recordings.csv"
lf_file = "data/interim/lastfm_recordings.csv"

spotify = pd.read_csv(sample).groupby("track_genre").head(50)
mb = pd.read_csv(mb_file)
lf = pd.read_csv(lf_file)

mb = mb[["track_id", "match_confidence", "recording_mbid", "mb_title", "mb_artist",
         "artist_mbid", "mb_score", "first_release_date", "isrcs"]]
lf = lf[["track_id", "lastfm_found", "lastfm_name", "lastfm_artist", "lastfm_mbid",
         "lastfm_artist_mbid", "listeners", "playcount", "top_tags"]]

df = spotify.merge(mb, on = "track_id", how = "left")
df = df.merge(lf, on ="track_id", how = "left")
df=df.rename(columns={"match_confidence":"mb_confidence"})

spotify_title = df["track_name"].str.lower().str.split(" - ").str[0].str.split(" \\(").str[0].str.strip()
spotify_artist = df["artists"].str.split(";").str[0].str.lower().str.strip()
lastfm_title = df["lastfm_name"].fillna("").str.lower().str.strip()
lastfm_artist = df["lastfm_artist"].fillna("").str.lower().str.strip()

title_same = spotify_title == lastfm_title
artist_same = spotify_artist == lastfm_artist
mbid_same = df["artist_mbid"] == df["lastfm_artist_mbid"]

df["lastfm_confidence"] = "Low"
df.loc[title_same | artist_same, "lastfm_confidence"] = "Medium"
df.loc[(title_same & artist_same) | mbid_same, "lastfm_confidence"] = "High"
df.loc[df["lastfm_found"] != True, "lastfm_confidence"] = "no_match"

df["linked_all_sources"] = (df["mb_confidence"].isin(["High", "Medium"]) & df["lastfm_confidence"].isin(["High", "Medium"]))

os.makedirs("data/processed", exist_ok = True)
df.to_csv("data/processed/integrated_tracks.csv", index = False)
con = sqlite3.connect("data/processed/integrated.db")
df.to_sql("tracks", con, if_exists = "replace", index = False)
con.close()

print(len(df), "rows saved")
print(df["lastfm_confidence"].value_counts())
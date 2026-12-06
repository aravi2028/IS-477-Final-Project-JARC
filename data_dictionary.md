
# Data dictionary: `data/processed/cleaned_tracks.csv`

Final analysis table. **5,497 rows** (one per unique song), **46 columns**.
Also stored in `data/processed/integrated.db`, table `tracks_clean`.
Missing = number of empty values out of 5,497.

## Confidence labels

**`mb_confidence`** (MusicBrainz, set in `new_musicbrainz_parse.py`). Best candidate = highest search score,
ties broken by the length closest to Spotify's duration.

- `High`: score 100 and length within 5 s of Spotify (or length unknown)
- `Medium`: score ≥ 90 and length within 15 s (or length unknown)
- `Low`: any other candidate (usually the right song but a different version, see README)
- `no_match`: MusicBrainz returned no candidates

**`lastfm_confidence`** (Last.fm, set in `new_integration.py`). Names compared after lowercasing and
removing " - …" and " (…)" suffixes from the Spotify title.

- `High`: title and first artist both match, or the artist MBID matches MusicBrainz's
- `Medium`: only the title or only the artist matches
- `Low`: neither matches
- `no_match`: Last.fm returned "Track not found"

## Spotify (Hugging Face dataset)

| Column               | Type            | Missing | Description                                                                            |
| -------------------- | --------------- | ------- | -------------------------------------------------------------------------------------- |
| `track_id`         | text            | 0       | Spotify track ID. Primary key; joins all sources                                       |
| `artists`          | text            | 0       | Artist names, multiple separated by `;`                                              |
| `album_name`       | text            | 0       | Album name                                                                             |
| `track_name`       | text            | 0       | Track title                                                                            |
| `popularity`       | integer, 0–100 | 0       | Spotify popularity, based mainly on recent play counts; higher is more popular         |
| `duration_ms`      | integer, ms     | 0       | Track length in milliseconds                                                           |
| `explicit`         | boolean         | 0       | True if the track has explicit lyrics (False = no or unknown)                          |
| `danceability`     | float, 0–1     | 0       | How suitable the track is for dancing (tempo, rhythm stability, beat strength)         |
| `energy`           | float, 0–1     | 0       | Perceived intensity and activity                                                       |
| `key`              | integer, 0–11  | 0       | Pitch class of the key (0 = C, 1 = C♯/D♭, …); -1 = not detected                     |
| `loudness`         | float, dB       | 0       | Overall loudness in decibels (mostly negative)                                         |
| `mode`             | integer, 0/1    | 0       | 1 = major, 0 = minor                                                                   |
| `speechiness`      | float, 0–1     | 0       | Presence of spoken words (> 0.66 mostly speech, 0.33–0.66 mixed, < 0.33 mostly music) |
| `acousticness`     | float, 0–1     | 0       | Confidence that the track is acoustic                                                  |
| `instrumentalness` | float, 0–1     | 0       | Likelihood of no vocals; closer to 1 = more likely instrumental                        |
| `liveness`         | float, 0–1     | 0       | Likelihood of a live audience; > 0.8 = probably live                                   |
| `valence`          | float, 0–1     | 0       | Musical positiveness (high = happy, low = sad/angry)                                   |
| `tempo`            | float, BPM      | 9       | Estimated tempo. 0 in the source was set to missing                                    |
| `time_signature`   | float, 3–7     | 10      | Estimated beats per bar. 0 in the source was set to missing                            |
| `track_genre`      | text            | 0       | Spotify genre (113 genres, 50 sampled per genre before deduplication)                  |

## MusicBrainz (best candidate from the recording search)

| Column                 | Type          | Missing | Description                                                     |
| ---------------------- | ------------- | ------- | --------------------------------------------------------------- |
| `mb_confidence`      | text          | 0       | `High` / `Medium` / `Low` / `no_match` (see above)      |
| `recording_mbid`     | text (UUID)   | 1,272   | MusicBrainz recording ID                                        |
| `mb_title`           | text          | 1,272   | Recording title in MusicBrainz                                  |
| `mb_artist`          | text          | 1,272   | First credited artist in MusicBrainz                            |
| `artist_mbid`        | text (UUID)   | 1,272   | MusicBrainz ID of the first credited artist                     |
| `mb_score`           | float, 0–100 | 1,272   | MusicBrainz search relevance score                              |
| `first_release_date` | text          | 1,433   | Earliest release date: `YYYY`, `YYYY-MM`, or `YYYY-MM-DD` |
| `isrcs`              | text          | 3,470   | International Standard Recording Codes, multiple separated by ` |

## Last.fm (`track.getInfo` with autocorrect)

| Column                 | Type        | Missing | Description                                                                    |
| ---------------------- | ----------- | ------- | ------------------------------------------------------------------------------ |
| `lastfm_found`       | boolean     | 0       | True if Last.fm returned the track                                             |
| `lastfm_name`        | text        | 90      | Track title on Last.fm (after autocorrect)                                     |
| `lastfm_artist`      | text        | 90      | Artist on Last.fm                                                              |
| `lastfm_mbid`        | text (UUID) | 2,413   | Last.fm's MusicBrainz ID for the track (often differs from `recording_mbid`) |
| `lastfm_artist_mbid` | text (UUID) | 928     | Last.fm's MusicBrainz ID for the artist                                        |
| `listeners`          | integer     | 90      | Number of distinct Last.fm listeners                                           |
| `playcount`          | integer     | 90      | Total Last.fm plays                                                            |
| `top_tags`           | text        | 5,266   | Up to 5 user tags, lowercase, separated by `                                   |
| `lastfm_confidence`  | text        | 0       | `High` / `Medium` / `Low` / `no_match` (see above)                     |

## Derived by us

| Column                     | Type           | Missing | How it is computed                                                             |
| -------------------------- | -------------- | ------- | ------------------------------------------------------------------------------ |
| `linked_all_sources`     | boolean        | 0       | True if both `mb_confidence` and `lastfm_confidence` are High or Medium    |
| `duration_s`             | float, seconds | 0       | `duration_ms / 1000`, rounded to 0.1                                         |
| `log_listeners`          | float          | 90      | log10(`listeners`)                                                           |
| `log_playcount`          | float          | 90      | log10(`playcount`)                                                           |
| `mb_matched`             | boolean        | 0       | `mb_confidence` is High or Medium                                            |
| `lastfm_matched`         | boolean        | 0       | `lastfm_confidence` is High or Medium                                        |
| `release_year`           | integer        | 1,814   | First 4 characters of `first_release_date`, only when `mb_matched` is True |
| `release_date_precision` | text           | 1,433   | `year`, `month`, or `day`, from the length of `first_release_date`     |
| `popularity_zero`        | boolean        | 0       | True if `popularity` = 0 (580 tracks; kept but flagged)                      |

## Cleaning applied (`data_cleaning.ipynb`)

1. Duplicate songs (same `track_name` and `artists` under different `track_id`s, e.g. album and
   compilation copies): kept the copy with the highest popularity. 5,650 → 5,497 rows.
2. `tempo` = 0 and `time_signature` = 0 set to missing.
3. Added the derived columns above; listeners and playcount stored as integers.
4. Last.fm tags lowercased and spacing around `|` removed.

## Other files

| File                                                | Rows  | Contents                                                                                    |
| --------------------------------------------------- | ----- | ------------------------------------------------------------------------------------------- |
| `data/processed/integrated_tracks.csv`            | 5,650 | Same as above before cleaning (no derived columns)                                          |
| `data/interim/musicbrainz_recordings.csv`         | 5,650 | MusicBrainz parse output, incl. `mb_length_ms`, `length_dif_s`, `mb_n_candidates`     |
| `data/interim/lastfm_recordings.csv`              | 5,650 | Last.fm parse output, incl. `lastfm_album`, `lastfm_duration_ms`, `lastfm_url`        |
| `data/processed/quality/match_rates_by_genre.csv` | 113   | Share matched per genre: `mb_matched`, `lastfm_matched`, `linked_all_sources`         |
| `data/processed/quality/missingness.csv`          | 14    | Missing count and percent per column of the integrated table                                |
| `data/processed/quality/hand_check_sample.csv`    | 40    | 20 Low + 20 Medium MusicBrainz matches with `correct_match` = yes / version / no / unsure |


# Decoding Hits: Audio Features and Music Popularity Across Spotify, MusicBrainz, and Last.fm

## Contributors

- Ankith Ravikumar
- Rohan Kare
- Kevin Chen

### Contribution statement

Roles were planned in the [project plan](ProjectPlan.md) and shifted during the project; the list below describes the final split. Note on the Git history: commits authored as **"Your Name"** and **"kevin"** were made by Kevin Chen from a laptop whose Git name had not been configured, and **"Kevinchen0725"** is Kevin's GitHub account. **"aravi2028"** is Ankith Ravikumar, **"rkare4"** is Rohan Kare.

- **Ankith Ravikumar:** ethics and licensing review, record-linkage design, repository owner, and compilation of this final report.
- **Rohan Kare:** status report, the analysis script [analysis.py](analysis.py), the [analysis report](analysisofcleaned_tracks.md), and the three figures in [figures/](figures/).
- **Kevin Chen:** stratified sampling ([sample_profiling.ipynb](sample_profiling.ipynb)); MusicBrainz and Last.fm collection notebooks and parsers; integration ([new_integration.py](new_integration.py)); pre- and post-integration quality assessment; data cleaning ([data_cleaning.ipynb](data_cleaning.ipynb)); the Snakemake workflow, Box download step and provenance; requirements; data dictionary, DataCite metadata, and licenses.

## Summary

Streaming platforms publish huge amounts of listening data, yet predicting which songs audiences will like is still difficult. Spotify describes every track with audio features such as danceability, energy, loudness, acousticness, and instrumentalness, along with a 0–100 popularity score. If those features carried strong signal, artists and labels could estimate a song's reception before release. We asked four questions: **(Q1)** Which audio features are associated with Spotify popularity? **(Q2)** How well can audio features predict popularity, and does adding genre, release information, or another platform's listening data improve the prediction? **(Q3)** How closely does Spotify popularity agree with Last.fm listener and play counts? **(Q4)** How well do Spotify genre labels agree with Last.fm user tags?

Answering these questions required a data curation project as much as an analysis. We combined three complementary sources. A Spotify-derived track dataset from Hugging Face provides audio features, genre, and popularity. MusicBrainz provides recording identifiers, ISRCs, and first-release dates. Last.fm provides listener counts, play counts, and user tags. Each source names and versions recordings differently, so we built a chain of steps where each one feeds the next: profiling and stratified sampling, rate-limited API collection with cached raw responses, parsing with match-confidence labels, a pre-integration quality assessment, integration on the Spotify `track_id`, a post-integration quality assessment, cleaning that addresses the issues found, and analysis. A [Snakemake workflow](Snakefile) runs every stage from acquisition through analysis and records provenance.

The final [cleaned table](data/processed/cleaned_tracks.csv) contains 5,497 tracks across 113 genres. Of these, 3,812 have a High- or Medium-confidence MusicBrainz match, 5,407 were found on Last.fm, and 3,790 are linked in all three sources. The sample was designed to cover genres evenly; it is not a random sample of Spotify as a whole.

The main finding is that audio features alone say little about popularity. Among tracks with popularity above zero, the strongest single association was instrumentalness (Spearman ρ = −0.180), and five-fold cross-validated linear regression on audio features explained only 6.2% of the variance (R² = 0.062). Adding genre raised R² to 0.431, so genre carries much more signal than the audio features themselves. Spotify popularity and Last.fm listeners agree only moderately (ρ = 0.345), and Spotify genres matched a Last.fm tag for about half of the small set of tagged tracks. We also found that 580 tracks with a Spotify popularity of zero include well-known songs. Popularity belongs to one specific `track_id`, so compilation and re-release copies can score near zero.

These results matter for anyone who hopes to use audio features to forecast success. In this sample, what kind of music a track is, and how large its existing audience already is, say far more than how it sounds on Spotify's feature scales. The results also show why curation choices matter. Which copy of a duplicated song is kept, how zero popularity is treated, and which cross-platform matches are trusted all change the numbers, so every one of these decisions is recorded as a flag or a documented rule rather than applied silently.

The project's lasting value lies less in a predictive model than in a documented, reproducible pipeline. Anyone can rerun it from a fresh clone with one command. Its confidence flags, quality checks, data dictionary, metadata, and provenance record make the strengths and the limits of the linked data visible to future users.

## Data profile

Our work follows the **USGS Science Data Lifecycle Model** discussed in class. *Plan:* [ProjectPlan.md](ProjectPlan.md) set out the questions, sources, roles, and constraints. *Acquire:* [download_spotify.py](download_spotify.py), the two collection notebooks, and [fetch_raw_data.py](fetch_raw_data.py). *Process:* parsing, integration, and cleaning. *Analyze:* [analysis.py](analysis.py). *Preserve and publish/share:* the GitHub release, the Box archive of raw responses, and [Datacite.json](Datacite.json). The cross-cutting activities are covered too. *Describe:* the [data dictionary](data_dictionary.md) and this report. *Manage quality:* the pre- and post-integration assessments. *Back up and secure:* cached raw JSON, SHA-256 checks, and the API key excluded through [.gitignore](.gitignore).

### Storage and organization

Data moves through three folders, named by processing stage:

- `data/raw/` holds one JSON file per Spotify `track_id` for each API (`data/raw/musicbrainz/recordings/<track_id>.json` and `data/raw/lastfm/recordings/<track_id>.json`), stored exactly as returned. These 11,300 semi-structured files are not committed (see licensing below). They are archived on Box and restored by the workflow.
- `data/interim/` holds one flat CSV per source after parsing: [musicbrainz_recordings.csv](data/interim/musicbrainz_recordings.csv) and [lastfm_recordings.csv](data/interim/lastfm_recordings.csv).
- `data/processed/` holds the integrated table as CSV ([integrated_tracks.csv](data/processed/integrated_tracks.csv)) and as a relational SQLite database ([integrated.db](data/processed/integrated.db), tables `tracks` and `tracks_clean`), the [cleaned table](data/processed/cleaned_tracks.csv), and quality outputs in [data/processed/quality/](data/processed/quality/).

Collection logs are in [logs/](logs/), analysis outputs in [results/](results/) and [figures/](figures/), and the provenance record in [data/provenance.json](data/provenance.json). Superseded early work is kept in [legacy/](legacy/).

### Spotify-derived tracks (Hugging Face)

**Location:** [huggingface_spotify.csv](huggingface_spotify.csv) (20 MB, committed), downloaded by [download_spotify.py](download_spotify.py) from the [Spotify Tracks Dataset](https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset) and checked against a recorded SHA-256 hash. **Structure:** one CSV with 114,000 rows, 20 columns, and 114 genres. Each row is a track in one genre, so the same `track_id` can appear several times. **Content:** the 22-character Spotify `track_id`, artists (`;`-separated), album and track names, popularity (0–100), duration, explicit flag, eleven audio features, and `track_genre`.

[sample_profiling.ipynb](sample_profiling.ipynb) profiles the file and removes rows missing artist, album, or track names. It keeps one row per `track_id`, choosing the highest popularity (89,740 tracks). It then draws a stratified sample of up to 500 tracks per genre with `random_state=15`, giving [new_spotify_stratified_sample.csv](new_spotify_stratified_sample.csv): 53,942 rows in 113 genres, since one genre lost its tracks to deduplication. The API collection uses the first 50 tracks of each genre: **5,650 tracks**. This source answers Q1 and Q2 directly and provides the linkage key.

**Ethical and legal constraints:** Hugging Face labels the dataset BSD, but the content derives from Spotify, whose Developer Terms also apply. The course instructor approved using and redistributing this file within this course repository. No personal data is involved.

### MusicBrainz

**Location:** raw JSON in `data/raw/musicbrainz/recordings/` (from Box); parsed table [data/interim/musicbrainz_recordings.csv](data/interim/musicbrainz_recordings.csv). **Collection:** [new_musicbrainz_collection_script.ipynb](new_musicbrainz_collection_script.ipynb) queries the WS/2 recording search with `recording:"<title>" AND artist:"<first artist>"` (limit 5). It respects the one-request-per-second limit, sends an identifying User-Agent, retries "server busy" responses, caches each response, and logs every request to [logs/musicbrainz_collect.log](logs/musicbrainz_collect.log). **Content:** candidate recording MBIDs, titles, search scores, lengths, artist credits and MBIDs, first-release dates, and ISRCs. [new_musicbrainz_parse.py](new_musicbrainz_parse.py) chooses the best candidate and assigns `mb_confidence` (High, Medium, Low, or no_match; see the [data dictionary](data_dictionary.md)). MusicBrainz supplies release years and independent identifiers that test whether a Spotify record is the recording we think it is (Q2 and quality).

**Constraints:** MusicBrainz core data is CC0. The search score is supplementary data under CC BY-NC-SA 3.0, used here non-commercially with attribution. MusicBrainz data courtesy of the MetaBrainz Foundation.

### Last.fm

**Location:** raw JSON in `data/raw/lastfm/recordings/` (from Box); parsed table [data/interim/lastfm_recordings.csv](data/interim/lastfm_recordings.csv). **Collection:** [new_lastfm_collection_script.ipynb](new_lastfm_collection_script.ipynb) calls `track.getInfo` with autocorrect, at most five requests per second, with retries and a log ([logs/lastfm_collect.log](logs/lastfm_collect.log)). [new_lastfm_parse.py](new_lastfm_parse.py) extracts the matched name and artist, track and artist MBIDs, album, duration, listeners, playcount, up to five top tags, and the URL. Last.fm provides an independent popularity measure (Q3), user tags (Q4), and a predictor (Q2).

**Constraints:** the [Last.fm API Terms](https://www.last.fm/api/tos) allow non-commercial use with attribution. The API key is personal, so it is stored in `lastfmapi_key.txt`, which is git-ignored. Reproduction does not need it because the raw responses come from Box. Raw responses are not committed to GitHub. Powered by Last.fm / AudioScrobbler.

Field-level license terms are in [DATA_LICENSE.md](DATA_LICENSE.md); our code is under the [MIT License](LICENSE).

### Integration schema

```
Spotify sample (track_id) ──┬── track_id ── MusicBrainz parsed (recording_mbid, artist_mbid, mb_confidence)
                            └── track_id ── Last.fm parsed (lastfm_artist_mbid, listeners, tags)
                 cross-check: artist_mbid (MusicBrainz) = lastfm_artist_mbid (Last.fm)
```

[new_integration.py](new_integration.py) performs left joins from the 5,650-track sample to both parsed tables on `track_id`. The ID was carried through collection because every raw file is named by it. The script then assigns `lastfm_confidence` and sets `linked_all_sources` when both confidences are High or Medium. It writes [integrated_tracks.csv](data/processed/integrated_tracks.csv) and the `tracks` table in [integrated.db](data/processed/integrated.db). This is a genuine join of different information about the same recording, not a concatenation.

## Data quality

We assessed four dimensions before integration ([pre_integration_quality_assessment.ipynb](pre_integration_quality_assessment.ipynb) → [pre_integration_quality.csv](data/processed/quality/pre_integration_quality.csv), 34 checks) and again after integration ([quality_assessment.ipynb](quality_assessment.ipynb) → [post_integration_quality.csv](data/processed/quality/post_integration_quality.csv), plus [match rates by genre](data/processed/quality/match_rates_by_genre.csv), [missingness](data/processed/quality/missingness.csv), and a [hand check](data/processed/quality/hand_check_labeled.csv)).

### Pre-integration

**Accuracy.** In the 5,650-track Spotify sample, no audio feature fell outside 0–1 and no popularity fell outside 0–100. However, 9 tracks had tempo 0 and 10 had time signature 0, which are impossible for real music. Every MusicBrainz best candidate had search score 100, but a perfect text score does not guarantee the right version. Only 85.9% of matches with a known length were within 5 seconds of the Spotify duration. Last.fm returned the Spotify first artist for 97.7% of found tracks, and no track had fewer plays than listeners.

**Completeness.** The Spotify sample had no missing cells and all 113 genres had 50 tracks, but 703 tracks had popularity 0. MusicBrainz returned at least one candidate for 77.4% of tracks; 96.2% of those had a release date but only 48.4% had an ISRC. Last.fm found 98.4% of tracks, but only 4.8% of found tracks had top tags and 57.7% had a track MBID.

**Timeliness.** The Hugging Face dataset does not state when popularity was captured, so popularity is a snapshot of unknown date. The logs show MusicBrainz was collected November 29–30, 2026 and Last.fm on December 1, 2026. Matched recordings were first released between 1959 and 2026.

**Consistency.** No `track_id` was duplicated or malformed. However, 153 title-and-artist pairs appeared under different `track_id`s (album and compilation copies). All recording MBIDs were valid UUIDs, and release dates came at three precisions (day 3,321; year 807; month 80).

**Feasibility.** Integration was feasible because every source record is keyed by the same Spotify `track_id`. 100% of sampled IDs were present in both parsed tables, and MusicBrainz and Last.fm independently returned the same artist MBID for 3,693 tracks. The join itself therefore cannot fail. The remaining risk is whether each API matched the right recording, and the confidence labels capture that.

### Post-integration

**Accuracy.** We hand-checked a targeted sample of 20 Low- and 20 Medium-confidence MusicBrainz matches: 16 were correct, 17 were the same song in a different version (live, remaster, or edit), 6 were wrong, and 1 was unsure. This sample targets the weakest matches, so it is not an estimate of overall precision. It does show that Low matches are usually the right song but the wrong version, which is why only High and Medium matches feed `release_year`. Last.fm durations were within 5 seconds of Spotify for 82.7% of tracks that have one.

**Completeness.** The join kept exactly one row per sampled track (5,650). 70.0% had a High or Medium MusicBrainz match, 98.4% were found on Last.fm, and 69.6% were linked in all three sources. 14 genres had MusicBrainz match rates below 50%, mostly non-English genres, so analyses using MusicBrainz fields under-represent them.

**Timeliness.** Matched recordings span 1959–2026 (median 2016), and 29.6% were released in 2020 or later. Because the three sources were observed at different times, Spotify popularity and Last.fm counts are not simultaneous measurements.

**Consistency.** There were no duplicate `track_id`s after the join. Where both sources supplied an artist MBID, MusicBrainz and Last.fm agreed 92.4% of the time. The 153 duplicate songs remained and were resolved in cleaning.

Together these checks show integration was reasonably successful. Linkage is complete at the record level, two independent sources agree on artists more than 90% of the time, and the problems that remain are measured and flagged rather than hidden.

## Data cleaning

Cleaning happens in two places. Light cleaning before integration made sampling and matching possible; the main cleaning happens after integration in [data_cleaning.ipynb](data_cleaning.ipynb), which writes [cleaned_tracks.csv](data/processed/cleaned_tracks.csv) and the `tracks_clean` table. Each operation addresses an issue found in the quality assessment:

1. **Rows missing names (before sampling).** Rows without artist, album, or track names cannot be searched in either API, so [sample_profiling.ipynb](sample_profiling.ipynb) removes them.
2. **Repeated `track_id`s across genres (before sampling).** The source lists a track once per genre. We kept one row per `track_id` with the highest popularity so that each recording is sampled once.
3. **Title normalization (during collection and parsing).** Spotify titles carry suffixes such as " - Remastered 2011" or " (feat. …)" that cause search misses. Queries and name comparisons use the title before " - " and " (", and comparisons are case-insensitive.
4. **Match uncertainty (during parsing and integration).** Instead of deleting doubtful matches, we labeled them with `mb_confidence` and `lastfm_confidence`, guided by the duration and artist-agreement checks. Analyses decide which levels to trust.
5. **Duplicate songs (consistency, 153 pairs).** For the same title and artist under different `track_id`s, we kept the copy with the highest popularity. Rows went from 5,650 to 5,497. Different versions can differ in popularity and metadata, so this is a deliberate choice that favors the main release.
6. **Impossible values (accuracy).** Tempo 0 (9 tracks) and time signature 0 (10 tracks) were set to missing rather than kept as false zeros.
7. **Types and units.** Listeners and playcount were stored as integers, duration converted to seconds (`duration_s`), and `log_listeners`/`log_playcount` added because the counts are heavily skewed.
8. **Release year (accuracy and completeness).** `release_year` was taken from `first_release_date` only for High/Medium matches, because the hand check showed Low matches are often other versions. `release_date_precision` records whether the date was day, month, or year.
9. **Tags (consistency).** Last.fm tags were lowercased and spacing around separators removed, so "Rock" and "rock " count as one tag in Q4.
10. **Zero popularity (completeness and accuracy).** The 580 tracks with popularity 0 that remained were kept but flagged with `popularity_zero`, because zero is a valid observed score and the evidence did not justify deleting them.

All operations are code in the workflow, so rerunning it reproduces the cleaned table exactly. The [data dictionary](data_dictionary.md) documents every resulting column.

## Findings

All numbers come from [analysis.py](analysis.py), stored in [results/analysis_results.json](results/analysis_results.json); the [analysis report](analysisofcleaned_tracks.md) has full tables. Q1 and Q2 exclude the 580 zero-popularity tracks. Their median Last.fm listener count (13,829) is more than double that of other tracks (5,594), and they include songs like "Zombie" by The Cranberries, so zero usually marks a secondary copy rather than an unpopular song.

**Q1: Audio features and popularity.** Among the 4,917 tracks with popularity above zero, every Spearman correlation was weak. Instrumentalness had the strongest association (ρ = −0.180), followed by energy (−0.082), loudness (0.073), speechiness (−0.070), and danceability (0.069). Interaction terms (energy × valence, acousticness × loudness) raised linear R² only to 0.034. Within genres, effects often reversed direction. Among 101 genres with enough tracks, danceability correlated clearly positively with popularity in 20 and negatively in 8, and energy was positive in 14 but negative in 19. In k-pop, energy (0.39) and loudness (0.63) were strongly positive, while in hard-rock danceability was strongly negative (−0.57). Pooling all genres averages these opposite effects toward zero, which helps explain the weak overall correlations. The most popular genres in the sample were pop (mean popularity 61.8), k-pop (60.2), and pop-film (59.8); the least popular were detroit-techno (10.1) and chicago-house (11.1).

![Spearman correlations between audio features and Spotify popularity](figures/q1_feature_correlations.png)

*Figure 1. Spearman correlation of each audio feature with Spotify popularity ([analysis.py](analysis.py)).*

**Q2: Prediction.** With five-fold cross-validation, audio features alone gave R² = 0.062 for linear regression and 0.118 for a random forest (n = 4,908). Adding explicit status barely helped (0.070). Adding genre raised linear R² to 0.431. Adding MusicBrainz release year did not improve it further (0.422, n = 3,265), and adding Last.fm log listeners reached 0.531 (n = 3,246). On a common set of 3,248 tracks, random-forest R² rose from 0.126 (audio only) to 0.263 (+ genre) and 0.447 (+ listeners), confirming the order of importance. In the audio-only random forest, no single feature dominated: instrumentalness (0.116), acousticness (0.110), and duration (0.102) had the highest importances. Listener counts are measured after release, so they show how much existing audience data helps, not a pre-release predictor.

![Cross-validated R² by model and feature set](figures/q2_model_r2.png)

*Figure 2. Cross-validated R² by feature set and model.*

**Q3: Spotify vs. Last.fm.** Across 5,407 tracks found on Last.fm, Spotify popularity correlated with listeners at ρ = 0.345 and with play counts at ρ = 0.376. Excluding zero-popularity tracks raised the listener correlation to 0.471. Listeners and plays agree almost perfectly with each other (ρ = 0.99). Agreement varied by genre from ρ = −0.23 (brazil) to 0.82 (study), consistent with the two platforms having different audiences.

![Spotify popularity vs. Last.fm listeners](figures/q3_spotify_vs_lastfm.png)

*Figure 3. Spotify popularity against Last.fm listeners (log scale).*

**Q4: Genres vs. tags.** Only 231 cleaned tracks had Last.fm tags. Among them, the Spotify genre exactly matched one of the tags 48.9% of the time and partially matched 65.8% of the time, but it was the top tag only 18.2% of the time. Agreement varied by genre, from 100% for k-pop and synth-pop to 20% for garage, although these groups contain only 5–14 tracks each. Users tag mostly with broad labels ("rock", "pop", "alternative"), while Spotify uses 113 fine-grained genres. Tagged tracks are far more popular than average (median 1,032,938 listeners vs. 5,948 overall), so this subset is not representative.

## Future work

**Lessons learned.** The most important lesson was that the curation steps decide what the analysis can say. The headline result, that audio features explain little of popularity, depends on decisions made long before modeling. Examples include which copy of a duplicated song to keep, how to treat a zero popularity score, and which MusicBrainz matches are trustworthy enough to supply a release year. Recording those decisions as flags and confidence labels, instead of silently dropping rows, let us measure their effect and report results both ways.

A second lesson concerns collection. Caching every raw API response as its own file named by `track_id` made collection restartable after network errors and server-busy responses. It made parsing a separate, fast, repeatable step, and it let us archive the exact inputs on Box so others can reproduce our results without API keys or hours of rate-limited requests. Early versions that parsed while collecting, or that cached failed responses, were much harder to debug. Rate limits also shaped the design: they are the reason the enrichment sample is 50 tracks per genre rather than the full 500 we sampled.

Third, reproducibility has to be tested, not assumed. Several workflow bugs, including missing marker files, a step whose outputs were not declared, and an absolute path in analysis code, appeared only when we ran the pipeline from a clean state. Building the Snakemake workflow earlier would have caught them sooner.

Finally, we learned to keep different measures apart. Spotify popularity, Last.fm listeners, and Last.fm plays are related but measure different audiences over different periods, and their moderate agreement is a finding in its own right rather than a data error.

**Improving linkage.** The largest opportunity is to validate and improve record linkage. A random, stratified manual review across confidence levels and genres would estimate match precision directly, unlike our targeted check of the weakest matches. Additional evidence could raise match rates in the 14 poorly covered genres: ISRC lookups (`/isrc/` endpoint), MusicBrainz release-group and artist-alias searches, and transliterated titles for non-Latin scripts.

**Better coverage of tags and versions.** Only 4.8% of Last.fm tracks had track-level tags. Collecting artist-level tags (`artist.getTopTags`) would make the Q4 comparison far more representative. Grouping Spotify `track_id`s that point to the same MusicBrainz recording or work would let us study popularity at the song level instead of the copy level, which would also address the zero-popularity problem.

**Stronger analysis.** Comparisons of feature sets should be run on a common set of tracks, with confidence intervals and genre-specific estimates that account for small group sizes. A real pre-release test would train on older releases and evaluate on newly released tracks, using only information available before release. Mixed models with genre as a grouping factor could test whether feature effects really reverse across genres.

**Timeliness and reuse.** Recollecting the same tracks later would allow a study of how popularity and listener counts change over time. For long-term reuse, the dataset could be deposited in a repository with a DOI, such as Zenodo or the Illinois Data Bank, using the existing DataCite metadata.

## Challenges

**Matching the same recording across platforms.** The hardest problem was deciding whether three records describe the same recording. A popular song exists as a studio original, remasters, live recordings, radio edits, and compilation copies, each with its own Spotify `track_id` and MusicBrainz recording. Titles carry inconsistent suffixes ("- Remastered 2011", "(feat. …)", "From \"…\""), artists are credited differently, and non-Latin titles are sometimes transliterated. Our hand check showed that 17 of 40 weak matches were the right song in a different version. We handled this with title normalization, duration comparison, artist MBID cross-checks between MusicBrainz and Last.fm, and explicit confidence labels. These reduce the risk but cannot eliminate it.

**API reliability and rate limits.** MusicBrainz allows about one request per second and frequently returned HTTP 503 "server busy" errors during collection. Our first runs lost many requests to these errors, so we added retries with waiting, logged every request, and reran collection until every track had a valid response. Collecting 5,650 tracks took parts of two days. Last.fm was faster but needed handling of "track not found" and temporary errors.

**Query and caching bugs.** Several early bugs produced plausible-looking but wrong data:

- An unquoted format parameter returned HTTP 406 errors.
- A wrong search field (`artists:` instead of `artist:`) silently returned zero results for every track.
- A typo in a folder name split the cache.
- Responses from failed requests were cached as if they were real "no match" results, so rerunning collection skipped them.

We found these by comparing match rates against expectations and inspecting raw JSON, then deleted and recollected the affected responses. This taught us to validate collected data immediately rather than after the whole run.

**Interpreting zero popularity.** Some tracks with Spotify popularity 0 have millions of Last.fm listeners. Treating zero as "unpopular" would have distorted the models, while deleting the rows would have changed the population without justification. We flagged them, investigated with Last.fm data, and reported results with and without them.

**Sparse and uneven enrichment.** Last.fm tags were nearly empty at the track level, and MusicBrainz coverage was much weaker for some non-English genres. These gaps limit Q4 and any analysis restricted to matched tracks, so we documented them by genre in [match_rates_by_genre.csv](data/processed/quality/match_rates_by_genre.csv) rather than generalizing.

**Reproducibility and integrity.** Making the pipeline run from a fresh clone required separating acquisition, parsing, quality, integration, cleaning, and analysis into single-purpose scripts. It also required declaring every output so Snakemake could order the steps, replacing absolute paths, and hosting raw responses on Box with a SHA-256-verified download. Early in the project we also removed an earlier AI-generated pipeline (commit "deleted all AI-generated files…") and rebuilt the stages ourselves.

**Licensing.** The three sources have different terms: Spotify-derived content, CC0 and CC BY-NC-SA MusicBrainz data, and the Last.fm API terms. We obtained instructor approval for the Spotify file, kept the API key and raw API responses out of GitHub, and documented field-level terms in [DATA_LICENSE.md](DATA_LICENSE.md).

## Reproducing

Tested from a fresh clone on macOS with Python 3.11.7. Steps:

```bash
git clone https://github.com/aravi2028/IS-477-Final-Project-JARC.git
cd IS-477-Final-Project-JARC
git checkout final-project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
snakemake --cores 1
```

No Last.fm API key and no manual steps are needed. The [Snakefile](Snakefile) runs these single-purpose steps in order:

1. `fetch_raw_api_data`: [fetch_raw_data.py](fetch_raw_data.py) downloads the raw API archive from Box ([shareable link](https://uofi.box.com/shared/static/j7vduyrfodvo0w7a53db7lxbtym5jqwh.zip)), verifies its SHA-256, and extracts it to `data/raw/musicbrainz/recordings/` and `data/raw/lastfm/recordings/`. To download manually, save the zip in the project folder and unzip it there so these two folders are created.
2. `download_spotify`: [download_spotify.py](download_spotify.py) downloads the Hugging Face CSV and checks its SHA-256. Because the CSV is committed, Snakemake skips this step unless the file is deleted or `--forceall` is used.
3. `sample`: [sample_profiling.ipynb](sample_profiling.ipynb) creates the stratified sample.
4. `collect_musicbrainz` and `collect_lastfm`: the two collection notebooks find all responses already cached from Box and make no API calls.
5. `parse_musicbrainz` and `parse_lastfm`: the two parsers produce the interim CSVs.
6. `pre_integration_quality`: runs the pre-integration assessment.
7. `integrate`: [new_integration.py](new_integration.py) produces the integrated CSV and SQLite database.
8. `quality`: runs the post-integration assessment.
9. `clean`: [data_cleaning.ipynb](data_cleaning.ipynb) produces the cleaned table.
10. `analysis`: [analysis.py](analysis.py) writes [results/analysis_results.json](results/analysis_results.json) and the figures in [figures/](figures/).
11. `provenance`: [provenance.py](provenance.py) writes [data/provenance.json](data/provenance.json), with SHA-256 hashes, row counts, software versions, and collection windows.

Notebooks are executed with `jupyter nbconvert`, and executed copies go to `logs/executed/`. Because processed outputs are committed, Snakemake may report that nothing needs to be done. To rerun every stage, use `snakemake --cores 1 --forceall`. Dependencies are pinned in [requirements.txt](requirements.txt), and the full environment is recorded in [pip_freeze.txt](pip_freeze.txt). Metadata: [Datacite.json](Datacite.json) (DataCite) and the [data dictionary](data_dictionary.md). Licenses: code under the [MIT License](LICENSE), data per [DATA_LICENSE.md](DATA_LICENSE.md).

### Use of AI tools

An earlier version of the pipeline was AI-generated and was deleted on November 29, 2026 (see the Git history). The current scripts and notebooks were written by the team. Kevin used an AI assistant (Claude, Anthropic) for planning and debugging help. All numbers in this report come from the committed outputs of the workflow.

## References

- Pandya, M. (2022). *Spotify Tracks Dataset* [Data set]. Hugging Face. https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset (accessed November 2026).
- MetaBrainz Foundation. *MusicBrainz Database* and *MusicBrainz API (WS/2)*. https://musicbrainz.org/doc/MusicBrainz_API (accessed November 29–30, 2026). Data license: https://musicbrainz.org/doc/About/Data_License
- Last.fm Ltd. *Last.fm API: track.getInfo*. https://www.last.fm/api/show/track.getInfo (accessed December 1, 2026). Terms of Service: https://www.last.fm/api/tos
- Spotify AB. *Spotify Developer Terms* and *Developer Policy*. https://developer.spotify.com/terms, https://developer.spotify.com/policy
- U.S. Geological Survey. *Science Data Lifecycle Model*. https://www.usgs.gov/data-management/data-lifecycle
- Van Rossum, G., & Drake, F. L. (2009). *Python 3 Reference Manual*. CreateSpace. Python 3.11.7.
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. pandas 2.1.4.
- Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. NumPy 1.26.3.
- Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272. SciPy 1.11.4.
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. scikit-learn 1.3.2.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. matplotlib 3.8.0.
- Mölder, F., et al. (2021). Sustainable data analysis with Snakemake. *F1000Research*, 10, 33. Snakemake 9.27.2.
- Kluyver, T., et al. (2016). Jupyter Notebooks: A publishing format for reproducible computational workflows. *Positioning and Power in Academic Publishing*, 87–90. nbconvert 7.10.0, ipykernel 6.25.0.
- Reitz, K. *Requests: HTTP for Humans*. https://requests.readthedocs.io. requests 2.31.0.
- SQLite Consortium. *SQLite*. https://www.sqlite.org

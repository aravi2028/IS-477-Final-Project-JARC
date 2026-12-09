# Decoding Hits: Audio Features and Music Popularity Across Spotify, MusicBrainz, and Last.fm

## Contributors

- Ankith Ravikumar
- Rohan Kare
- Kevin Chen
- Jonah Miller

The [project plan](ProjectPlan.md) describes the team's planned responsibilities. **Team: add each member's final contributions before submission.**

## Summary

How strongly do the audio features of a song relate to its popularity? Can they predict popularity, and does information from other music platforms improve that prediction? We investigated these questions by bringing together a Spotify-derived track dataset, MusicBrainz recording metadata, and Last.fm listener counts and tags. We also compared Spotify popularity with Last.fm listening measures and compared Spotify genre labels with Last.fm tags.

This is a data curation project as well as an analysis. Each source represents music differently: Spotify provides track-level audio features and a popularity score; MusicBrainz describes recordings and supplies identifiers and release information; and Last.fm supplies listener counts, play counts, and user-generated tags. Names, identifiers, versions, coverage, and collection dates do not always agree. We therefore assessed source quality, sampled tracks, collected and parsed API responses, assigned match-confidence categories, integrated records, checked the integrated data, and cleaned the resulting table before analysis. The [workflow](Snakefile), [quality results](data/processed/quality/), and [data dictionary](data_dictionary.md) document these stages.

The final [cleaned table](data/processed/cleaned_tracks.csv) contains 5,497 tracks across 113 genres. Of these, 3,812 have a high- or medium-confidence MusicBrainz match, 5,407 were found on Last.fm, and 3,790 are classified as linked across all three sources. These categories describe the matching rules and do not establish that every match is correct. The sample was designed to cover genres; it is not a representative random sample of Spotify as a whole.

Individual audio features had weak rank correlations with Spotify popularity. Among tracks with popularity above zero, instrumentalness had the strongest reported individual association, with Spearman ρ = −0.180. Five-fold cross-validation gave an R² of 0.062 for linear regression using audio features alone, compared with 0.431 when explicit status and genre were also included. These models used 4,908 tracks. Genre therefore contributed substantially to prediction in this sample, though the results do not establish a causal effect or guarantee performance on new releases. Spotify popularity and Last.fm listeners had a moderate rank correlation of 0.345 across all 5,407 Last.fm matches. The [analysis code](analysis.py), [results](results/analysis_results.json), [figures](figures/), and [analysis report](analysisofcleaned_tracks.md) contain the calculations.

Our data lifecycle follows acquisition, assessment, cleaning and sampling, integration, post-integration quality assessment, analysis, and documentation for reuse. Some cleaning occurs before integration and some afterward. The results should be interpreted in light of uncertain recording matches, incomplete tags and release dates, potentially different snapshot dates, and unresolved source-use questions described below.

## Data profile

### Spotify-derived tracks

The [source CSV](huggingface_spotify.csv) comes from the [Spotify Tracks Dataset on Hugging Face](https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset). The team's initial profile reports 114,000 rows, 20 columns, and 114 genres. It contains identifiers and names, genre, popularity, duration, explicit status, and audio features such as danceability, energy, loudness, acousticness, and instrumentalness. The [sampling notebook](sample_profiling.ipynb) produces the [sample](new_spotify_stratified_sample.csv). The 5,650-record enrichment sample has 50 tracks for each of 113 genres.

The Hugging Face page labels the dataset BSD, but that label alone does not resolve the provenance and redistribution rights of all Spotify-derived content. The [status report](StatusReport.md) identifies this as an open question. Confirm applicable permissions and terms before release; the code license does not grant data rights.

### MusicBrainz

MusicBrainz is a community-maintained music database. Recording searches supply candidate recording and artist identifiers, titles, release dates, and ISRCs. The [collection notebook](new_musicbrainz_collection_script.ipynb) and [parser](new_musicbrainz_parse.py) produce the [interim table](data/interim/musicbrainz_recordings.csv). The pre-integration assessment covers 5,650 sampled tracks. MusicBrainz was collected November 29–30, 2026, according to the [quality results](data/processed/quality/pre_integration_quality.csv).

MusicBrainz core data is available under CC0; supplementary material, including search index data, has different terms. See the [MusicBrainz license](https://musicbrainz.org/doc/About/Data_License) and our [field-level data license](DATA_LICENSE.md). MusicBrainz data courtesy of the MetaBrainz Foundation.

### Last.fm

Last.fm supplies listener counts, play counts, track and artist names, identifiers when available, and user tags. The [collection notebook](new_lastfm_collection_script.ipynb) and [parser](new_lastfm_parse.py) produce the [interim table](data/interim/lastfm_recordings.csv). The quality report records collection on December 1, 2026. Listener counts and Spotify popularity measure different populations and time periods; they should not be treated as identical measures. Last.fm data: Powered by Last.fm / AudioScrobbler.

The [Last.fm API terms](https://www.last.fm/api/tos) apply to its data. Our [license review](StatusReport.md) notes that academic-use confirmation and permission for intended public outputs remained open at that milestone. Confirm these and any field-level release decisions before submission. The [data license](DATA_LICENSE.md) describes the team's understanding of source-specific conditions.

### Integration and storage

The [integration script](new_integration.py) joins parsed API outputs to the sampled Spotify records using the Spotify `track_id` carried through collection. MusicBrainz candidates are selected from recording searches, and Last.fm matches are assessed using names and, when available, artist identifiers. The [integrated CSV](data/processed/integrated_tracks.csv) and [SQLite database](data/processed/integrated.db) store the result; [cleaned_tracks.csv](data/processed/cleaned_tracks.csv) is the final analysis table, with 46 documented columns. The [data dictionary](data_dictionary.md) defines fields, missing values, and confidence rules. Raw API responses are stored separately in a Box archive and restored under `data/raw/` by [fetch_raw_data.py](fetch_raw_data.py).

## Data quality

We assessed accuracy, completeness, timeliness, and consistency both before and after integration. The full checks are in the [pre-integration](data/processed/quality/pre_integration_quality.csv) and [post-integration](data/processed/quality/post_integration_quality.csv) results.

**Accuracy.** In the 5,650-track Spotify sample, the assessment found no audio features outside the 0–1 range and no popularity values outside 0–100. It flagged nine zero tempos and ten zero time signatures. Range checks detect implausible values but do not prove accuracy. For MusicBrainz candidates with a known length, 85.9% were within five seconds of the Spotify duration. For Last.fm records with a duration, 82.7% were within five seconds. A targeted hand check of 20 low- and 20 medium-confidence MusicBrainz candidates classified 16 as correct, 17 as a different version, six as incorrect, and one as unsure. This deliberately selected sample is not an estimate of overall match precision; see the [labeled checks](data/processed/quality/hand_check_labeled.csv).

**Completeness.** Before integration, MusicBrainz returned at least one candidate for 77.4% of tracks and Last.fm found 98.4%. Only 4.8% of found Last.fm records had top tags. After integration, 70.0% had a high- or medium-confidence MusicBrainz match, 98.4% were found on Last.fm, and 69.6% were classified as linked across all three. Fourteen genres had MusicBrainz match rates below 50%. After deduplication, the analysis table has 5,497 rows; 231 have tags. These figures use different stages and denominators, so they should not be compared as though they describe the same table. See [genre match rates](data/processed/quality/match_rates_by_genre.csv) and [missingness](data/processed/quality/missingness.csv).

**Timeliness.** The Spotify popularity snapshot date is not stated in the assessment; popularity can change. MusicBrainz and Last.fm were collected on different dates, and their counts and metadata can change too. High- or medium-confidence MusicBrainz matches span release years 1959–2026, with a median of 2016. A release year describes the recording, not the date on which its metadata was collected. Differences in observation dates limit comparisons of the platforms.

**Consistency.** The integrated table had no duplicate Spotify track IDs, but 153 title-and-artist pairs occurred under different IDs. Where both sources supplied an artist MBID, MusicBrainz and Last.fm agreed 92.4% of the time. Last.fm artist names matched Spotify's first artist for 97.7% of found tracks. Name or artist-ID agreement does not establish that the recording version is correct. The final cleaning step resolved the 153 duplicate title-and-artist cases by retaining the most popular copy.

The join preserves one row per sampled Spotify track, and coverage and agreement provide evidence that integration is useful for exploratory analysis. Nevertheless, missing matches, version disagreements, unequal genre coverage, and the targeted hand-check results limit confidence in individual links and in population-wide conclusions.

## Data cleaning

The [sampling notebook](sample_profiling.ipynb) profiles and deduplicates the original Spotify data before sampling. The status report describes removing exact duplicates and a row missing identifying names, then keeping one record per track ID while retaining other genre assignments. The sample uses seed 42.

The [MusicBrainz parser](new_musicbrainz_parse.py) chooses a candidate using search score and duration and assigns a confidence category. The [integration script](new_integration.py) assigns Last.fm confidence using normalized names and available identifiers. These flags record uncertainty rather than proving matches.

After integration, the [cleaning notebook](data_cleaning.ipynb) reduced 5,650 rows to 5,497 by keeping the highest-popularity record for duplicate title-and-artist pairs with different track IDs. It replaced zero tempo and zero time signature with missing values, standardized Last.fm tag case and separator spacing, converted listener and play counts, and added derived fields such as duration in seconds, log counts, release year, match flags, and a popularity-zero flag. The [data dictionary](data_dictionary.md) documents the resulting fields. Keeping the most popular duplicate is a substantive selection rule: different versions can have different popularity and metadata.

## Findings

The [analysis](analysisofcleaned_tracks.md) uses Spearman rank correlations and five-fold cross-validated models. For the audio-feature correlations and models it excludes 580 tracks with Spotify popularity zero, because the team identified potential version-specific scoring issues. This exclusion changes the population analyzed; zero is a valid observed score and the proposed explanation has not been proven for every record.

![Spearman correlations between audio features and Spotify popularity](figures/q1_feature_correlations.png)

*Figure 1. Audio-feature correlations with Spotify popularity. Source: [analysis code](analysis.py); see the [analysis report](analysisofcleaned_tracks.md) for methods and sample details.*

Among the 4,917 tracks with popularity above zero, the strongest reported individual feature correlation was instrumentalness (ρ = −0.180); energy was −0.082 and danceability 0.069. These small correlations describe association, not causation. Some genre-specific correlations differed in direction, but subgroup estimates should be interpreted cautiously.

In five-fold cross-validation, a linear model using audio features explained 6.2% of observed popularity variance (R² = 0.062; n = 4,908); a random forest explained 11.8%. Adding explicit status and genre raised linear R² to 0.431. A model also including release year and Last.fm listeners achieved R² = 0.531 on 3,246 tracks. Since the sample changes across feature sets, these scores are not a controlled comparison of each added feature. Last.fm listeners are an existing measure of audience activity and are not a pre-release predictor. The [model comparison figure](figures/q2_model_r2.png) and [results JSON](results/analysis_results.json) provide further detail.

Across 5,407 tracks found on Last.fm, Spotify popularity correlated with Last.fm listeners at ρ = 0.345 and play counts at ρ = 0.376. The listener correlation was 0.471 after excluding zero-popularity tracks. This is moderate agreement between different platform measures, not proof that either measure is an error. See the [comparison figure](figures/q3_spotify_vs_lastfm.png).

Only 231 cleaned tracks had Last.fm tags. On that subset, 48.9% had an exact match between the Spotify genre and one of the tags, and 65.8% had a partial match. The tagged subset is selective, so these percentages should not be generalized to all tracks or genres.

## Future work

The biggest opportunity is to improve and validate record linkage. A stratified, randomly selected manual review across confidence levels and genres could estimate match accuracy and show where version errors are concentrated. Confirmed ISRCs, duration, artist credits, and service links could provide additional evidence, while retaining ambiguous records and documenting decisions. More complete Last.fm tag collection, if permitted, would help determine whether the small tagged subset changes the genre comparison.

Future analysis could evaluate models on a common set of tracks when comparing added features, report uncertainty for genre-specific estimates, and use a held-out time period or newly released tracks for a stronger test of generalization. A truly pre-release model must use only information available before release; Last.fm listener counts and post-release popularity cannot serve as pre-release features. Genre labels and Spotify's audio features should also be checked for availability and timing before making operational claims.

For reuse, the team could maintain fixed input snapshots, verified hashes, collection timestamps, a complete data dictionary, and a tested automated pipeline. Clarifying source permissions and documenting how the Box archive can be accessed would strengthen long-term reproducibility. The results also show the importance of retaining missingness and confidence indicators: excluding unmatched records without describing differences in coverage can change the question being answered.

## Challenges

Different identifiers and naming conventions make it difficult to determine whether records describe the same recording. A title can exist as a live performance, remaster, compilation version, or re-release. The hand check shows that a candidate can be related to the intended song while still representing a different version. The team addressed uncertainty with confidence flags, duration comparisons, and manual review, but those checks cannot eliminate all errors.

API limits and temporary failures made collection time-consuming. Collection logs, caching, and retry behavior support recovery and provenance; the raw archive provides a snapshot for reproduction. The sample reduces the number of requests but also limits generalization. Uneven MusicBrainz coverage across genres can bias analyses that use only matched tracks.

Spotify's zero popularity values posed another interpretation problem. Some tracks with zero Spotify popularity still had substantial Last.fm listener counts. The team flagged these records and reported the cross-platform comparison both with and without them. Treating all zeros as errors would require stronger evidence; excluding them also changes the analysis population.

Finally, the sources have different licenses and policies. The team's [data license](DATA_LICENSE.md) separates code and data terms, while the [status report](StatusReport.md) identifies unresolved questions about Spotify provenance and Last.fm academic use. Those questions should be resolved before the final public release.

## Reproducing

The [Snakefile](Snakefile) defines stages for acquisition, sampling, API collection and parsing, quality assessment, integration, cleaning, analysis, and provenance. Requirements are pinned in [requirements.txt](requirements.txt). The API snapshot download script contains a Box direct link and verifies its SHA-256 digest. The Spotify download script also checks its snapshot hash, though a mismatch produces a warning rather than stopping the workflow.

```bash
git clone https://github.com/aravi2028/IS-477-Final-Project-JARC.git
cd IS-477-Final-Project-JARC
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
snakemake --cores 1
```

The workflow retrieves the archived raw API responses using [fetch_raw_data.py](fetch_raw_data.py), verifies the archive hash, and extracts them into `data/raw/musicbrainz/recordings/` and `data/raw/lastfm/recordings/`. The direct [Box archive](https://uofi.box.com/shared/static/j7vduyrfodvo0w7a53db7lxbtym5jqwh.zip) must remain accessible to reviewers. The pipeline's declared outputs include [analysis results](results/analysis_results.json), [post-integration quality results](data/processed/quality/post_integration_quality.csv), and [provenance](data/provenance.json); figures are written under `figures/`.

**Reproduction status:** These commands describe the committed workflow; they have not been tested end to end for this draft. Before submission, the team should run them in a clean environment, state the tested Python version, verify Box access and API credential requirements, and resolve any missing inputs, notebook or dependency failures. Existing tracked outputs may cause Snakemake to skip stages, so a clean reproduction should verify that the acquisition-through-analysis stages actually run.

## References

- Maharshi Pandya. [Spotify Tracks Dataset](https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset). Hugging Face. Dataset and access dates should be recorded.
- MusicBrainz. [MusicBrainz API](https://musicbrainz.org/doc/MusicBrainz_API) and [Data License](https://musicbrainz.org/doc/About/Data_License).
- Last.fm. [API documentation](https://www.last.fm/api) and [API Terms of Service](https://www.last.fm/api/tos).
- Spotify. [Developer Terms](https://developer.spotify.com/terms) and [Developer Policy](https://developer.spotify.com/policy).
- Project software and versions: [requirements.txt](requirements.txt); additional environment snapshot: [pip_freeze.txt](pip_freeze.txt).

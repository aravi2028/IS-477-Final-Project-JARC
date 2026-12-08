# Analysis (Task 13)

This section covers the analysis of `data/processed/cleaned_tracks.csv`. It answers the four analysis questions from the project plan: feature correlations (Q1), regression with and without added features (Q2), Spotify vs. Last.fm popularity (Q3), and agreement between Spotify genres and Last.fm tags (Q4).

## Data used

| Item                                            | Value         |
| ----------------------------------------------- | ------------- |
| Tracks (unique `track_id`)                    | 5,497         |
| Genres                                          | 113           |
| Matched to MusicBrainz (High/Medium confidence) | 3,812 (69.3%) |
| Matched to Last.fm                              | 5,407 (98.4%) |
| Linked across all three sources                 | 3,790 (68.9%) |
| Tracks with Spotify popularity = 0              | 580 (10.6%)   |
| Tracks with Last.fm top tags                    | 231 (4.2%)    |

**Popularity = 0.** We flagged 580 tracks with a popularity of 0 (`popularity_zero`). These tracks are not unpopular songs. Their median Last.fm listener count is **13,829**, compared with **5,594** for tracks with popularity above 0. Several are well-known songs, such as "Zombie" by The Cranberries and "Born This Way" by Lady Gaga. The most likely cause is that the Spotify score belongs to one specific `track_id`, so a compilation or re-release copy of a hit can score near 0 while the main version gets the plays. For this reason, the correlations and models in Q1 and Q2 use only tracks with popularity > 0 (n = 4,917). Q3 reports results both with and without them.

## Q1: Which audio features are related to popularity?

We used Spearman correlations, which are rank-based, because popularity and several features (instrumentalness, speechiness, liveness) are skewed.

| Feature          | ρ (all tracks) | ρ (popularity > 0) |
| ---------------- | --------------- | ------------------- |
| instrumentalness | -0.131          | **-0.180**    |
| energy           | -0.023          | -0.082              |
| loudness         | 0.069           | 0.073               |
| speechiness      | -0.042          | -0.070              |
| danceability     | 0.066           | 0.069               |
| liveness         | -0.022          | -0.062              |
| acousticness     | 0.006           | 0.057               |
| duration (s)     | -0.003          | -0.042              |
| tempo            | -0.009          | -0.034              |
| mode             | -0.029          | -0.010              |
| valence          | 0.002           | -0.007              |
| key              | 0.000           | -0.006              |

<img alt="image" src="figures/q1_feature_correlations.png" width="597" height="396">

**Findings**

- Every audio feature has a weak relationship with popularity on its own. The strongest is **instrumentalness** (ρ = -0.18): tracks with vocals tend to be more popular. Loudness and danceability have small positive relationships. Valence, key, and mode have essentially none.
- **Interactions.** The plan asked about energy × valence and acousticness × loudness. We fit a linear model on standardized features with both interaction terms. Both are statistically significant: energy × valence has β = +1.05 (t = 3.75), and acousticness × loudness has β = -0.73 (t = -2.83). This means high energy is penalized less when a track is also positive (high valence). However, the full model explains only **3.4%** of the variance in popularity, so these effects are real but small.
- **Genre changes the direction of effects.** Across the 101 genres with at least 30 tracks, danceability is clearly positive (ρ > 0.2) in 20 genres and clearly negative (ρ < -0.2) in 8. For example, it is +0.60 in hardcore and +0.37 in EDM, but -0.57 in hard rock and -0.38 in blues. Energy is positive in 14 genres and negative in 19. In K-pop, loudness (ρ = 0.63) and low acousticness (ρ = -0.65) are strongly tied to popularity, but that pattern does not hold in most other genres. This explains why the pooled correlations are close to zero: effects in opposite directions cancel each other out.

## Q2: How well can popularity be predicted?

We compared nested feature sets using 5-fold cross-validated R² with two models: linear regression and a random forest (300 trees, minimum 5 samples per leaf). All runs use tracks with popularity > 0.

| Feature set                  | n     | Linear R²      | Random forest R² |
| ---------------------------- | ----- | --------------- | ----------------- |
| Audio features only          | 4,908 | 0.062           | 0.118             |
| + explicit                   | 4,908 | 0.070           | 0.122             |
| + genre (one-hot)            | 4,908 | **0.431** | 0.310             |
| + release year (MusicBrainz) | 3,265 | 0.422           | 0.235             |
| + Last.fm log listeners      | 3,246 | **0.531** | 0.445             |

<img alt="image" src="figures/q2_model_r2.png" width="583" height="408">

Adding release year means dropping tracks without a MusicBrainz date, so the sample shrinks. To check that this change in sample was not driving the results, we re-ran every feature set (random forest) on the same 3,248 tracks: 0.126 → 0.127 → 0.263 → 0.239 → 0.447. The conclusions do not change.

**Findings**

- **Audio features alone are weak predictors.** They explain about 6% of the variance with a linear model and about 12% with a random forest. The random forest does better because it can capture the non-linear, genre-dependent effects seen in Q1. In the random forest, feature importance is spread fairly evenly: instrumentalness (0.116), acousticness (0.110), duration (0.102), energy (0.100), and loudness (0.099) lead, while key and mode contribute little.
- **Genre is the biggest single improvement.** With genre included, linear R² rises from 0.07 to 0.43. Much of what looks like an audio-feature effect is really a genre-level difference in average popularity. Pop, K-pop, and Latino average about 60, while Detroit techno and Chicago house average 10–11.
- **Release year adds nothing** once genre is included.
- **Last.fm listeners add the most,** but this is mostly another measure of popularity, not a pre-release predictor (see Q3). It answers "do other platforms agree?" more than "can we predict a hit before release?"
- **Answer to the research question.** Using only information available before release (audio features, explicit flag, genre), the best model explains about **43%** of the variance in Spotify popularity, and most of that comes from genre. Audio features by themselves are not enough to predict how popular a track will be.

## Q3: Does Spotify popularity agree with Last.fm?

| Comparison (n = 5,407 matched tracks)                     | Spearman ρ     |
| --------------------------------------------------------- | --------------- |
| Spotify popularity vs. Last.fm listeners (all)            | 0.345           |
| Spotify popularity vs. Last.fm playcount (all)            | 0.376           |
| Spotify popularity vs. Last.fm listeners (popularity > 0) | **0.471** |
| Last.fm listeners vs. Last.fm playcount                   | 0.990           |

<img alt="image" src="figures/q3_spotify_vs_lastfm.png" width="593" height="435">

**Findings**

- The two platforms agree only moderately (ρ ≈ 0.35–0.47). Removing the popularity-0 tracks raises the agreement noticeably, which supports treating those tracks as an artifact of Spotify's per-`track_id` scoring rather than true unpopularity.
- Listeners and playcount on Last.fm are almost the same measure (ρ = 0.99), so using only one of them in the models is enough.
- **Agreement varies widely by genre.** The median genre ρ is 0.35. Agreement is high in study (0.82), garage (0.77), K-pop (0.76), minimal techno (0.74), and reggaeton (0.74). It is near zero or negative in Brazil (-0.23), party (-0.16), ska, electro, and pagode.
- **Where they disagree most.** Tracks that are popular on Spotify but almost absent from Last.fm are mostly Indian film music, Chinese TV-drama songs, and lo-fi remakes (for example, "Vikram - Title Track" has a popularity of 74 but only 40 Last.fm listeners). Last.fm's user base is concentrated in Western, rock-leaning listeners. Tracks that are popular on Last.fm but near 0 on Spotify are classic hits filed under re-release IDs (The Cranberries, Bon Jovi, CCR).
- Tracks without a confident MusicBrainz match show slightly stronger agreement (ρ = 0.46) than matched tracks (0.33). MusicBrainz coverage is therefore not biased toward the "easy" tracks for this comparison.

## Q4: Do Spotify genres agree with Last.fm tags?

Last.fm returned top tags for only **231 tracks** (49 genres). These are mostly well-known songs: their median listener count is about 1.03 million, compared with about 5,900 for all matched tracks, and their mean popularity is 51.5, compared with 34.9 overall. **This result describes popular Western tracks, not the full sample.**

We normalized genre names and tags (lowercase, punctuation removed) and measured three levels of agreement:

| Agreement level                                | % of tracks |
| ---------------------------------------------- | ----------- |
| Spotify genre is the #1 Last.fm tag            | 18.2%       |
| Spotify genre appears exactly in the tags      | 48.9%       |
| Partial match (e.g., `alt-rock` ↔ `rock`) | 65.8%       |

**Findings**

- The genre labels agree with crowd tags only about half the time on an exact match. The most common tags are broad: rock (91), pop (77), alternative (45), alternative rock (36), indie (26). Listeners tag at a much coarser level than Spotify's 113 genres.
- The genres with the best agreement are distinct, well-known styles: K-pop and synth-pop (100%), punk (90%), indie-pop (89%). Agreement is weakest for broad or ambiguous labels: garage (20%), emo (38%), dance (43%), and soul (43%). Group sizes here are 5–14 tracks, so these percentages are rough.
- Many tags describe something other than genre: artist names (e.g., "pearl jam"), decades ("90s"), and descriptors such as "female vocalists". This is a limit on using Last.fm tags as a genre check.

## Limitations

- The integrated sample (about 50 tracks per genre) is balanced by genre, not representative of Spotify as a whole, so averages pooled across genres give each genre equal weight.
- Spotify popularity depends on how recently a track was played and on its specific `track_id`. That makes it a noisy target, as the popularity-0 group shows.
- 31% of tracks lack a High/Medium-confidence MusicBrainz match, and 33% have no usable release year, so the Q2 models with release year use a smaller sample.
- Q4 rests on 231 tracks with tags, all biased toward popular tracks.
- All results are correlational. Nothing here shows that changing an audio feature would change popularity.

## Summary

Audio features on their own explain little of a track's Spotify popularity (R² ≈ 0.06–0.12). Their effects are small and often reverse direction between genres. Genre is the strongest pre-release predictor, raising R² to about 0.43. Spotify and Last.fm agree only moderately on what is popular (ρ ≈ 0.35–0.47), and agreement drops for non-Western music. Spotify genres and Last.fm tags match about half the time. To predict popularity before release, it makes more sense to model within each genre than to pool all tracks together.

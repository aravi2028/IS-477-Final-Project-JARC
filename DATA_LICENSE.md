
# Data License

The data files in this repository combine three sources. There is no single license for the dataset
as a whole: each group of fields keeps the terms of its source. The MIT License in `LICENSE` covers
our code only and gives no rights to any data.

| Fields (see data_dictionary.md)                                                                                                                                                                                                                                    | Source                                               | Terms                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `track_id`, `artists`, `album_name`, `track_name`, `popularity`, `duration_ms`, `explicit`, audio features, `track_genre`                                                                                                                          | Spotify, via the Hugging Face Spotify Tracks Dataset | Labeled "bsd" on Hugging Face; Spotify-derived content is also subject to Spotify's Developer Terms. Use and redistribution in this course repository were for personal use. |
| `recording_mbid`, `mb_title`, `mb_artist`, `artist_mbid`, `first_release_date`, `isrcs`                                                                                                                                                                | MusicBrainz core data                                | CC0 1.0 (public domain)                                                                                                                                                      |
| `mb_score`                                                                                                                                                                                                                                                       | MusicBrainz search index (supplementary data)        | CC BY-NC-SA 3.0: credit MetaBrainz, non-commercial use only, share adaptations under the same license                                                                        |
| `lastfm_name`, `lastfm_artist`, `lastfm_mbid`, `lastfm_artist_mbid`, `listeners`, `playcount`, `top_tags`                                                                                                                                            | Last.fm API                                          | Last.fm API Terms of Service: non-commercial, attribution to Last.fm required, no sublicensing, 100 MB storage cap                                                           |
| `mb_confidence`, `lastfm_confidence`, `lastfm_found`, `linked_all_sources`, `mb_matched`, `lastfm_matched`, `release_year`, `release_date_precision`, `duration_s`, `log_listeners`, `log_playcount`, `popularity_zero`; all documentation | Created by our team                                  | CC BY 4.0, only for our own contribution. Values derived from the sources above remain subject to those sources' terms.                                                      |

Raw API responses are not in the repository; they are shared through UIUC Box for reproducibility.

- Spotify data: maharshipandya, *Spotify Tracks Dataset*, Hugging Face.
- MusicBrainz data courtesy of the MetaBrainz Foundation (musicbrainz.org).
- Last.fm data: Powered by Last.fm / AudioScrobbler.

Users are responsible for complying with each source's terms

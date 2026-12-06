#Data License

The data files in this repository comes from three sources (Huggingface, Musicbrainz, and lastfm). Therefore, there will be three different licenses.
The MIT License in the MIT_license file is for code only, and data rights require another License file.

| Fields (see data_dictionary.md) | Source | Terms |
| `track_id`, `artists`, `album_name`, `track_name`, `popularity`, `duration_ms`, `explicit`, audio features, `track_genre` | Spotify, via the Hugging Face Spotify Tracks Dataset | Labeled "bsd" on Hugging Face, but Spotify's Developer Terms and Developer Policy may also apply to Spotify-derived content. **Permission for redistribution only allows personal, non-commercial use**|
| `recording_mbid`, `mb_title`, `mb_artist`, `artist_mbid`, `first_release_date`, `isrcs` | MusicBrainz core data | CC0 1.0 (public domain) |
| `mb_score` | MusicBrainz search index (supplementary data) | CC BY-NC-SA 3.0: credit MetaBrainz, non-commercial use only, share adaptations under the same license |
| `lastfm_name`, `lastfm_artist`, `lastfm_mbid`, `lastfm_artist_mbid`, `listeners`, `playcount`, `top_tags` | Last.fm API | Last.fm API Terms of Service: non-commercial, attribution to Last.fm required, no sublicensing, 100 MB storage cap.|
| `mb_confidence`, `lastfm_confidence`, `lastfm_found`, `linked_all_sources`, `mb_matched`, `lastfm_matched`, `release_year`, `release_date_precision`, `duration_s`, `log_listeners`, `log_playcount`, `popularity_zero`; all documentation | Created by our team | CC BY 4.0, *only for our own contribution*. Values derived from the sources above remain subject to those sources' terms. |

- Spotify data: maharshipandya, *Spotify Tracks Dataset*, Hugging Face.
- MusicBrainz data courtesy of the MetaBrainz Foundation (musicbrainz.org).
- Last.fm data: Powered by Last.fm / AudioScrobbler.

Users are responsible for complying with each source's terms

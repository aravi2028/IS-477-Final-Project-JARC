NB = "jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 --output-dir logs/executed"

rule all:
    input:
        "data/processed/cleaned_tracks.csv",
        "data/processed/quality/match_rates_by_genre.csv",
        "data/provenance.json"

rule download_spotify:
    output: "huggingface_spotify.csv"
    shell: "python download_spotify.py"

rule sample:
    input: "huggingface_spotify.csv", "sample_profiling.ipynb"
    output: "new_spotify_stratified_sample.csv"
    shell: f"{NB} sample_profiling.ipynb"

rule collect_musicbrainz:
    input: "new_spotify_stratified_sample.csv", "new_musicbrainz_collection_script.ipynb"
    output: "data/raw/musicbrainz/collection_complete.txt"
    shell: f"{NB} new_musicbrainz_collection_script.ipynb"

rule parse_musicbrainz:
    input: "data/raw/musicbrainz/collection_complete.txt", "new_musicbrainz_parse.py"
    output: "data/interim/musicbrainz_recordings.csv"
    shell: "python new_musicbrainz_parse.py"

rule collect_lastfm:
    input: "new_spotify_stratified_sample.csv", "new_lastfm_collection_script.ipynb", "lastfmapi_key.txt"
    output: "data/raw/lastfm/collection_complete.txt"
    shell: f"{NB} new_lastfm_collection_script.ipynb"

rule parse_lastfm:
    input: "data/raw/lastfm/collection_complete.txt", "new_lastfm_parse.py"
    output: "data/interim/lastfm_recordings.csv"
    shell: "python new_lastfm_parse.py"

rule integrate:
    input:
        "new_spotify_stratified_sample.csv",
        "data/interim/musicbrainz_recordings.csv",
        "data/interim/lastfm_recordings.csv",
        "new_integration.py"
    output: "data/processed/integrated_tracks.csv", "data/processed/integrated.db"
    shell: "python new_integration.py"

rule quality:
    input: "data/processed/integrated_tracks.csv", "quality_assessment.ipynb"
    output:
        "data/processed/quality/match_rates_by_genre.csv",
        "data/processed/quality/missingness.csv",
        "data/processed/quality/hand_check_sample.csv"
    shell: f"{NB} quality_assessment.ipynb"

rule clean:
    input: "data/processed/integrated_tracks.csv", "data_cleaning.ipynb"
    output: "data/processed/cleaned_tracks.csv"
    shell: f"{NB} data_cleaning.ipynb"

rule provenance:
    input:
        "data/processed/cleaned_tracks.csv",
        "data/processed/quality/match_rates_by_genre.csv",
        "provenance.py"
    output: "data/provenance.json"
    shell: "python provenance.py"
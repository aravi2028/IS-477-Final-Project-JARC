import hashlib
import requests

url = "https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset/resolve/main/dataset.csv"
out = "huggingface_spotify.csv"
expected = "b202fa49909b2d5cef71a04b1d21243cfeb36414535f2ca9272aa646721177bd"

res = requests.get(url, timeout = 120)
res.raise_for_status()

with open(out, "wb") as f:
    f.write(res.content)

digest = hashlib.sha256(res.content).hexdigest()
print("Saved", out, "-", len(res.content), "bytes")
if digest == expected:
    print("Checksum matches the version used in this project")
else:
    print("WARNING: checksum differs, the dataset on Hugging Face may have changed")
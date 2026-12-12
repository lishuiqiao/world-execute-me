"""Stage the two editions of Tidal Loop for GitHub Pages."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copyfile, copyfileobj
import subprocess
import tempfile
import time
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "TidalLoop"
TAG = "tidal-pages-media-v1"
DIGEST = "fda3660398591f85b61fa40a540561fd5c669ed2513ff219b9da46392d0f8c1b"
MOVIE = "DeepSeek-ASCII.mp4"
SHELL = (
    "index.html tide.css current.js cover.js orbit.svg atlas.js weave.js player.js "
    "three.min.js three-LICENSE.txt orrery.js instrument.js optical.js "
    "keepsakes.html keepsakes.css keepsakes.js motion.js stamps.js"
).split()
SHELL.extend(f"still{i}.webp" for i in range(12))
SHELL.extend(f"memory-{i}.{ext}" for i in range(3) for ext in ("js", "webp"))
MEDIA = [MOVIE] + [
    f"strips/a{i:03}.webp" for i in [*range(213), *range(500, 527)]
]


def releases():
    return "repos/" + os.environ["GITHUB_REPOSITORY"] + "/releases"


def draft():
    # The by-tag endpoint only returns published releases.
    rows = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", releases() + "?per_page=100"
    ]))
    matches = [r for page in rows for r in page if r["tag_name"] == TAG]
    if not matches:
        return None
    entry = matches[0]
    if len(matches) != 1 or not entry["draft"] or DIGEST not in (entry["body"] or ""):
        raise RuntimeError("Unexpected media release, refusing to modify it")
    return entry


def fetch(bundle):
    entry = draft()
    if not entry:
        raise RuntimeError("No media draft. Restore the upload before publishing the film.")
    parts = sorted(entry["assets"], key=lambda a: a["name"])
    if not parts:
        raise RuntimeError("The media draft is empty")
    with bundle.open("wb") as out:
        for i, asset in enumerate(parts):
            if asset["name"] != f"movie-{i:03}.part" or asset["state"] != "uploaded":
                raise RuntimeError("Incomplete media draft")
            start = out.tell()
            for attempt in range(3):
                out.seek(start)
                out.truncate()
                result = subprocess.run([
                    "gh", "api", "-H", "Accept: application/octet-stream",
                    f"{releases()}/assets/{asset['id']}"
                ], stdout=out)
                if result.returncode == 0 and out.tell() - start == asset["size"]:
                    break
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError(f"Failed to download {asset['name']}")
            print(f"Received part {i + 1} of {len(parts)}", flush=True)


def verify(bundle):
    digest = sha256()
    with bundle.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != DIGEST:
        raise RuntimeError("Media checksum mismatch")


def restore(bundle, repo):
    """Restage a verified local backup only when explicitly requested."""
    verify(bundle)
    with tempfile.TemporaryDirectory() as folder, bundle.open("rb") as src:
        parts = []
        for chunk in iter(lambda: src.read(12 * 1024 * 1024), b""):
            part = Path(folder) / f"movie-{len(parts):03}.part"
            part.write_bytes(chunk)
            parts.append(str(part))
        subprocess.run([
            "gh", "release", "create", TAG, "--repo", repo, "--draft", "--prerelease",
            "--title", "Tidal Loop - Pages media (keep as draft)",
            "--notes", "Staged for Pages. SHA-256 " + DIGEST, *parts
        ], check=True)


def unpack(bundle, site):
    verify(bundle)
    with ZipFile(bundle) as files:
        if sorted(files.namelist()) != sorted(MEDIA):
            raise RuntimeError("Unexpected media files")
        (site / "strips").mkdir()
        for name in MEDIA:
            with files.open(name) as src, (site / name).open("xb") as dst:
                copyfileobj(src, dst, 1024 * 1024)


def build(site, film, bundle):
    # Never reuse a build folder. A withdrawal must not retain a previous MP4.
    site.mkdir(parents=True, exist_ok=False)
    for name in SHELL:
        copyfile(SOURCE / name, site / name)
    if film:
        with tempfile.TemporaryDirectory() as folder:
            if bundle is None:
                bundle = Path(folder) / "tidal.zip"
                fetch(bundle)
            unpack(bundle, site)
        cfg = site / "current.js"
        data = cfg.read_text(encoding="utf-8")
        if data.count("window.tidalProject=true;") != 1:
            raise RuntimeError("Expected the project viewer from the main branch")
        cfg.write_text(data.replace("window.tidalProject=true;", "window.tidalWebFilm=true;"),
                       encoding="utf-8")
    elif "window.tidalProject=true;" not in (site / "current.js").read_text(encoding="utf-8"):
        raise RuntimeError("Missing project viewer")
    revision = os.environ.get("GITHUB_RUN_ID", "local") + ("-film" if film else "-viewer")
    for name in ("index.html", "keepsakes.html"):
        page = site / name
        data = page.read_text(encoding="utf-8")
        page.write_text(data.replace("harbour45", revision), encoding="utf-8")
    print("Staged", len(SHELL), "player files and", len(MEDIA) if film else 0, "media files")


def remove_upload():
    entry = draft()
    if entry is None:
        print("No upload remains")
        return
    subprocess.run(["gh", "api", "--method", "DELETE", f"{releases()}/{entry['id']}"],
                   check=True)
    print("Removed the Tidal Loop upload")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("publish", "withdraw", "remove-upload", "restore"))
    cli.add_argument("--site", type=Path, default=ROOT / "_site")
    cli.add_argument("--bundle", type=Path, help="Local ZIP for a test build or restoration")
    cli.add_argument("--repo", help="Explicit owner/repository for restoring a draft")
    args = cli.parse_args()
    if args.mode == "restore":
        if not args.bundle or not args.repo:
            cli.error("restore requires --bundle and --repo")
        restore(args.bundle, args.repo)
    elif args.mode == "remove-upload":
        remove_upload()
    else:
        build(args.site, args.mode == "publish", args.bundle)

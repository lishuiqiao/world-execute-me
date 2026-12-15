"""Stage world.reflect(us); or the original Tidal Loop project viewer for GitHub Pages."""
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
REFLECT_TAG = "world-reflect-us-pages-v1"
REFLECT_DIGEST = "e5339fc55e2a1b3c8c64d0e141af81567a2dd71d3138da3b5d617e44d719963e"
MOVIE = "DeepSeek-ASCII.mp4"
PORTAL = "https://world-reflect-us.lishuiqiao.workers.dev/"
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


def draft(tag, digest):
    # The by-tag endpoint only returns published releases.
    rows = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", releases() + "?per_page=100"
    ]))
    matches = [r for page in rows for r in page if r["tag_name"] == tag]
    if not matches:
        return None
    entry = matches[0]
    if len(matches) != 1 or not entry["draft"] or digest not in (entry["body"] or ""):
        raise RuntimeError("Unexpected media release, refusing to modify it")
    return entry


def fetch(bundle, tag, digest):
    entry = draft(tag, digest)
    if not entry:
        raise RuntimeError("No media draft. Restore the upload before publishing the film.")
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        f"{releases()}/{entry['id']}/assets?per_page=100",
    ]))
    parts = sorted((a for page in pages for a in page), key=lambda a: a["name"])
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


def verify(bundle, expected):
    digest = sha256()
    with bundle.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise RuntimeError("Media checksum mismatch")


def restore(bundle, repo, tag, digest):
    """Restage a verified local backup only when explicitly requested."""
    verify(bundle, digest)
    with tempfile.TemporaryDirectory() as folder, bundle.open("rb") as src:
        parts = []
        for chunk in iter(lambda: src.read(12 * 1024 * 1024), b""):
            part = Path(folder) / f"movie-{len(parts):03}.part"
            part.write_bytes(chunk)
            parts.append(str(part))
        subprocess.run([
            "gh", "release", "create", tag, "--repo", repo, "--draft", "--prerelease",
            "--title", f"{tag} - Pages media (keep as draft)",
            "--notes", "Staged for Pages. SHA-256 " + digest, *parts
        ], check=True)


def unpack(bundle, site):
    verify(bundle, DIGEST)
    with ZipFile(bundle) as files:
        if sorted(files.namelist()) != sorted(MEDIA):
            raise RuntimeError("Unexpected media files")
        (site / "strips").mkdir()
        for name in MEDIA:
            with files.open(name) as src, (site / name).open("xb") as dst:
                copyfileobj(src, dst, 1024 * 1024)


def add_reflection(bundle, site):
    """Only overlay the web player and the explicitly named entry points."""
    verify(bundle, REFLECT_DIGEST)
    shared = {
        "index.html", "cover.js", "player.js", "weave.js", "keepsakes.html",
        "keepsakes.js", "world-reflect-us.jpg", "从片尾开始.html", "潮汐回环.html",
    }
    required = shared | {
        "bloom/index.html", "bloom/web/media/film.mp4", "bloom/web/media/glass.mp4",
        "bloom/web/media/behind.mp4", "mirror/harbour.js", "mirror/descent.js",
        "mirror/ascent.js", "mirror/sea.js",
    }
    with ZipFile(bundle) as files:
        names = set(files.namelist())
        if not required <= names or len(names) != len(files.infolist()):
            raise RuntimeError("Incomplete or duplicate companion files")
        for name in sorted(names):
            if (name not in shared and not name.startswith(("bloom/", "mirror/"))) or (
                "\\" in name or ":" in name
                or any(not s or s.startswith(".") for s in name.split("/"))
            ):
                raise RuntimeError(f"Unexpected companion path: {name}")
            dst = site / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with files.open(name) as src, dst.open("wb" if name in shared else "xb") as out:
                copyfileobj(src, out, 1024 * 1024)
        print("Staged", len(names), "world.reflect(us); files")


def build(site, film, bundle, reflect_bundle):
    # Never reuse a build folder. A withdrawal must not retain a previous MP4.
    site.mkdir(parents=True, exist_ok=False)
    for name in SHELL:
        copyfile(SOURCE / name, site / name)
    if film:
        with tempfile.TemporaryDirectory() as folder:
            if bundle is None:
                bundle = Path(folder) / "tidal.zip"
                fetch(bundle, TAG, DIGEST)
            unpack(bundle, site)
            if reflect_bundle is None:
                reflect_bundle = Path(folder) / "reflect.zip"
                fetch(reflect_bundle, REFLECT_TAG, REFLECT_DIGEST)
            add_reflection(reflect_bundle, site)
        # A viewer can draw before the 3D flower arrives on a slow connection.
        # printTo() already selects the embedded flower when WebGL isn't ready.
        postcard = site / "bloom/web/coda.js"
        code = postcard.read_text(encoding="utf-8")
        wait = "    if(!Cabinet.ready){note('花瓣仍在载入，请稍候');return}\n"
        if code.count(wait) != 1 or "lily.src=window.BloomFallback;" not in code:
            raise RuntimeError("Unexpected postcard implementation in companion archive")
        postcard.write_bytes(code.replace(
            wait, "    // The embedded flower also works while its 3D model is still arriving.\n"
        ).encode("utf-8"))
        cfg = site / "current.js"
        data = cfg.read_text(encoding="utf-8")
        if data.count("window.tidalProject=true;") != 1:
            raise RuntimeError("Expected the project viewer from the main branch")
        cfg.write_text(data.replace("window.tidalProject=true;", "window.tidalWebFilm=true;"),
                       encoding="utf-8")
    elif "window.tidalProject=true;" not in (site / "current.js").read_text(encoding="utf-8"):
        raise RuntimeError("Missing project viewer")
    revision = os.environ.get("GITHUB_RUN_ID", "local") + ("-film" if film else "-viewer")
    documents = ["index.html", "keepsakes.html"]
    if film:
        documents.append("bloom/index.html")
    for name in documents:
        page = site / name
        data = page.read_text(encoding="utf-8")
        if film and name == "index.html":
            # The full fallback player and the public portal share one social card.
            original = "https://lishuiqiao.github.io/world-execute-me/"
            if data.count(original) != 4:
                raise RuntimeError("Unexpected share metadata in the companion archive")
            data = data.replace(original, PORTAL)
        page.write_text(data.replace("harbour45", revision), encoding="utf-8")
    copyfile(site / "index.html", site / "world-reflect-us.html")
    total = sum(p.stat().st_size for p in site.rglob("*") if p.is_file())
    if total >= 1_000_000_000:
        raise RuntimeError(f"Pages build exceeds the size limit: {total} bytes")
    print("Pages build:", total, "bytes")
    print("Staged", len(SHELL), "player files and", len(MEDIA) if film else 0, "media files")


def remove_upload(tag, digest):
    entry = draft(tag, digest)
    if entry is None:
        print("No upload remains")
        return
    subprocess.run(["gh", "api", "--method", "DELETE", f"{releases()}/{entry['id']}"],
                   check=True)
    print("Removed draft", tag)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("publish", "withdraw", "remove-upload", "restore"))
    cli.add_argument("--site", type=Path, default=ROOT / "_site")
    cli.add_argument("--bundle", type=Path, help="Local ZIP for a test build or restoration")
    cli.add_argument("--reflect-bundle", type=Path, help="Local world.reflect(us); companion ZIP")
    cli.add_argument("--repo", help="Explicit owner/repository for restoring a draft")
    args = cli.parse_args()
    if args.mode == "restore":
        if not (args.bundle or args.reflect_bundle) or not args.repo:
            cli.error("restore requires --repo and at least one backup bundle")
        if args.bundle:
            restore(args.bundle, args.repo, TAG, DIGEST)
        if args.reflect_bundle:
            restore(args.reflect_bundle, args.repo, REFLECT_TAG, REFLECT_DIGEST)
    elif args.mode == "remove-upload":
        remove_upload(REFLECT_TAG, REFLECT_DIGEST)
        remove_upload(TAG, DIGEST)
    else:
        build(args.site, args.mode == "publish", args.bundle, args.reflect_bundle)

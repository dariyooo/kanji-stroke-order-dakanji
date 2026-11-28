import shutil
import tarfile
from pathlib import Path, PurePosixPath

from dalang_dict import GitHubRepo, build_index, fetch, package_dictionary

GITHUB_REPO = "dariyooo/kanji-stroke-order-dakanji"
# DaKanji's database build downloads `kanjivg-dadb.zip`, so the asset keeps its name
ASSET = "kanjivg-dadb"
TITLE = "KanjiVG"
SVG_DIR = Path("tmp/kanjivg")

# TODO: go back to a KanjiVG release (GitHubReleaseAsset, `kanjivg-*-all.zip`) once one names 橅 in `06a45.svg`,
# r20260714 names 機 with 橅's strokes, KanjiVG fixed it in 0a2aa9a240cc.
# `branch` is the commit itself: the Update workflow asks for the newest commit changing `kanji/` up to it, which is
# this one, so the lock stays. Set `branch="master"` to follow KanjiVG again.
KANJIVG = GitHubRepo(
    "kanjivg.tar.gz",
    repo="KanjiVG/kanjivg",
    branch="9b39713b8901dbd8ac7fc69d27935168e3e44553",
    path="kanji",
    used_for="stroke order SVGs of every character and its variants",
)

INDEX_FIELDS = {
    "sourceLanguage": "ja",
    "author": "Ulrich Apel (KanjiVG)",
    "url": f"https://github.com/{GITHUB_REPO}",
    "description": "Stroke order of the kanji and kana from KanjiVG for DaKanji.",
    "attribution": "KanjiVG © Ulrich Apel and contributors, CC BY-SA 3.0.",
}


def extract_svgs(archive: Path, target: Path) -> dict[str, Path]:
    """Extracts the SVG files of the `kanji/` folder of a KanjiVG tarball into `target`, returns them by file name."""
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    svgs = {}
    with tarfile.open(archive) as tarf:
        for member in tarf.getmembers():
            parts = PurePosixPath(member.name).parts
            if not member.isfile() or len(parts) != 3 or parts[1] != "kanji" or not parts[2].endswith(".svg"):
                continue
            file = tarf.extractfile(member)
            assert file is not None
            svgs[parts[2]] = target / parts[2]
            svgs[parts[2]].write_bytes(file.read())
    return dict(sorted(svgs.items()))


def main() -> None:
    svgs = extract_svgs(fetch(KANJIVG), SVG_DIR)

    index = build_index(TITLE, GITHUB_REPO, ASSET, **INDEX_FIELDS)
    package_dictionary(ASSET, index, {}, extra_files=svgs, format="dakanji-stroke-order")

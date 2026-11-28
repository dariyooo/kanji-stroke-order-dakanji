import io
import tarfile

from kanji_stroke_order.build import extract_svgs


def _archive(tmp_path, names):
    archive = tmp_path / "kanjivg.tar.gz"
    with tarfile.open(archive, "w:gz") as tarf:
        for name in names:
            data = name.encode()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tarf.addfile(info, io.BytesIO(data))
    return archive


def test_extracts_svgs_of_the_kanji_folder_flat_and_sorted(tmp_path):
    archive = _archive(
        tmp_path,
        [
            "kanjivg-abc/kanji/05b57.svg",
            "kanjivg-abc/kanji/04e00.svg",
            "kanjivg-abc/README.md",
            "kanjivg-abc/kanjivg.svg",
            "kanjivg-abc/kanji/sub/09999.svg",
        ],
    )
    svgs = extract_svgs(archive, tmp_path / "svgs")
    assert list(svgs) == ["04e00.svg", "05b57.svg"]
    assert svgs["05b57.svg"].read_text() == "kanjivg-abc/kanji/05b57.svg"

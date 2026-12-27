"""Verify the *delivered* files, separately from model and renderer checks.

    python check_release.py
    python check_release.py --hashes
    python check_release.py --pdf path/to/LIMEN.pdf --film path/to/LIMEN-4K.mp4

The film check decodes every frame and audio packet, and examines duration,
format, timestamps and audio level. It requires the scored release. The PDF
check extracts the gate table from the published file, compares to the exact
sweep, and validates outline destinations and link targets without a network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(file):
    with file.open("rb") as f:
        return dict(name=file.name, size=file.stat().st_size,
                    sha256=hashlib.file_digest(f, "sha256").hexdigest())


def verify_files():
    """Fast standard-library check of the four versioned distribution files."""
    names = {"limen.py", "release/LIMEN.pdf", "release/LIMEN.mp4", "release/cover.jpg"}
    results = {}
    for line in (ROOT/"release"/"SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ", 1)
        require(name in names and name not in results, ("unknown or repeated item", name))
        actual = digest(ROOT/name)["sha256"]
        require(actual == expected, ("file differs", name, actual))
        results[name] = actual
    require(set(results) == names, "incomplete file list")
    return results


def paper(path):
    from pypdf import PdfReader
    from limen import sweep
    doc = PdfReader(path, strict=True)
    require(len(doc.pages) == 20, "unexpected page count")
    require([doc.get_destination_page_number(a) for a in doc.outline] == list(range(20)),
            "a bookmark is missing or misdirected")
    ids = {p.indirect_reference.idnum: i for i, p in enumerate(doc.pages, 1)}
    targets = []
    external = set()
    for i, p in enumerate(doc.pages, 1):
        require((p.mediabox.width, p.mediabox.height) == (720, 900), ("size", i))
        require("LIMEN" in p.extract_text(), ("missing live text", i))
        local = []
        for ref in p["/Annots"]:
            a = ref.get_object()
            require(a["/Subtype"] == "/Link", ("annotation", i))
            if "/Dest" in a:
                local.append(ids[a["/Dest"][0].idnum])
            else:
                url = a["/A"]["/URI"]
                require(urlsplit(url).scheme == "https" and urlsplit(url).hostname, ("URL", i))
                external.add(url)
        expected = [2]
        if i != 1:
            expected.append(i % 20 + 1)
        if i == 2:
            expected.extend([3, 7, 10, 12, 16, 19])
        require(local == expected, ("internal navigation", i, local))
        targets.extend(local)
    require(len(external) == 9, "source or repository link missing")
    # Read actual rows in display order. Do not import the typesetting code.
    def cells(line):
        row = line.strip().replace("−", "-").replace("∞", "inf")
        fields = re.split(r"\s{2,}", row)
        fields[0] = fields[0].replace(" ", "")
        return fields
    table = doc.pages[6].extract_text(extraction_mode="layout").splitlines()
    actual = [cells(x) for x in table if re.search(r"\s(empty|point|surface|pinch)\s+\d", x)]
    expected_rows = []
    for piece in sweep():
        s = piece.sample
        row = [piece.label.strip("{}"), s.kind, *s.cells, s.chi, s.genus,
               s.normalization[1] if s.kind == "pinch" else None]
        expected_rows.append(["—" if x is None else str(x) for x in row])
    require(actual == expected_rows, ("gate table differs", actual))
    return dict(**digest(path), pages=len(doc.pages), rows=len(actual),
                internal_links=len(targets), distinct_urls=len(external))


def film(path):
    import imageio_ffmpeg
    # Full decode. The progress key "frame" refers to the first output stream.
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin",
           "-nostats", "-xerror", "-progress", "pipe:1", "-stats_period", "5",
           "-threads", "4", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0",
           "-vf", "showinfo=checksum=0", "-af", "volumedetect",
           "-fps_mode", "passthrough", "-f", "null", "-"]
    out = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", capture_output=True)
    require(out.returncode == 0, out.stderr)
    stats = dict(line.split("=", 1) for line in out.stdout.splitlines() if "=" in line)
    for key, want in {"frame":"2520", "out_time_us":"84000000", "dup_frames":"0",
                      "drop_frames":"0", "progress":"end"}.items():
        require(stats.get(key) == want, (key, stats.get(key)))
    orig = out.stderr.split("Stream mapping:")[0]
    for item in ["00:01:24.00", "Video: h264", "3840x2160", "30 fps",
                 "Audio: aac", "48000 Hz", "stereo"]:
        require(item in orig, ("stream", item))
    # Test every input timestamp in its native time base. Do not infer
    # regular sampling just from the average frame rate or total count.
    base = re.search(r"config in time_base: (\d+)/(\d+)", out.stderr)
    require(base, "missing video time base")
    a, b = map(int, base.groups())
    pts = re.findall(r"\] n:\s*(\d+) pts:\s*(-?\d+) pts_time:\S+\s+duration:\s*(\d+)", out.stderr)
    require(len(pts) == 2520, ("missing frame timestamps", len(pts)))
    for i, reading in enumerate(pts):
        index, stamp, duration = map(int, reading)
        require(i == index and 30 * stamp * a == i * b and 30 * duration * a == b, (i, reading))
    levels = {}
    for k in ("max_volume", "mean_volume"):
        m = re.search(k + r": ([-.0-9]+) dB", out.stderr)
        require(m, "volume reading missing")
        levels[k] = float(m[1])
    require(-50 < levels["mean_volume"] < levels["max_volume"] < 0, levels)
    return dict(**digest(path), frames=int(stats["frame"]), rate=30, seconds=84,
                resolution=[3840, 2160], stereo_Hz=48000, dBFS=levels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, default=ROOT/"release"/"LIMEN.pdf")
    parser.add_argument("--film", type=Path, default=ROOT/"release"/"LIMEN.mp4")
    parser.add_argument("--paper-only", action="store_true")
    parser.add_argument("--hashes", action="store_true",
                        help="only check the files listed in release/SHA256SUMS")
    args = parser.parse_args()
    if args.hashes:
        if args.pdf != ROOT/"release"/"LIMEN.pdf" or args.film != ROOT/"release"/"LIMEN.mp4" or args.paper_only:
            parser.error("--hashes checks the standard distribution only")
        print(json.dumps(verify_files(), indent=2))
        raise SystemExit(0)
    report = {"source": digest(ROOT/"limen.py"), "paper": paper(args.pdf)}
    if not args.paper_only:
        report["film"] = film(args.film)
    print(json.dumps(report, indent=2))

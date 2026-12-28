#!/usr/bin/env python3
# Copyright 2026 Philterd, LLC.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Add one corpus release to a directory of published releases.

    python scripts/publish.py <tag> <site directory>

Writes <site>/<tag>/ from the files committed at the tag, then rewrites
<site>/index.json. A published release is never changed, so this fails if
<site>/<tag>/ exists.
"""

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")

# Cases name their policies and documents relative to the corpus root, so all three are published.
PUBLISHED = ("cases/", "policies/", "documents/")


def order(tag: str) -> tuple[int, ...]:
    return tuple(int(n) for n in TAG.match(tag).groups())


def manifest(version: str, files: dict[str, bytes]) -> dict:
    entries = []
    for name in sorted(files):
        if name.startswith("cases/") and name.endswith(".json"):
            entries.append({"path": name, "type": name.split("/")[1], "cases": len(json.loads(files[name])["cases"])})
    return {"version": version, "cases": sum(e["cases"] for e in entries), "files": entries}


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def index(site: Path) -> dict:
    tags = sorted((p.name for p in site.iterdir() if p.is_dir() and TAG.match(p.name)), key=order, reverse=True)
    versions = [{
        "version": tag[1:],
        "manifest": f"{tag}/manifest.json",
        "zip": f"{tag}/corpus.zip",
        "sha256": hashlib.sha256((site / tag / "corpus.zip").read_bytes()).hexdigest(),
    } for tag in tags]
    return {"latest": tags[0][1:], "versions": versions}


def publish(tag: str, site: Path) -> None:
    if not TAG.match(tag):
        raise SystemExit(f"{tag} is not a vX.Y.Z tag")
    target = site / tag
    if target.exists():
        raise SystemExit(f"{tag} is already published, and a published release is never changed")

    # The archive holds what is committed at the tag, so nothing in the working tree can reach a release.
    archive = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=zip", f"refs/tags/{tag}"],
                             check=True, capture_output=True).stdout
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        files = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}

    version = files["VERSION"].decode("utf-8").strip()
    if tag != f"v{version}":
        raise SystemExit(f"VERSION at {tag} is {version}")

    site.mkdir(parents=True, exist_ok=True)
    partial = site / f".{tag}.partial"
    shutil.rmtree(partial, ignore_errors=True)
    for name, body in files.items():
        if name.startswith(PUBLISHED):
            path = partial / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
    write_json(partial / "manifest.json", manifest(version, files))
    (partial / "corpus.zip").write_bytes(archive)
    digest = hashlib.sha256(archive).hexdigest()
    (partial / "corpus.zip.sha256").write_text(f"{digest}  corpus.zip\n", encoding="ascii")
    partial.rename(target)

    # Without this file GitHub Pages runs the site through Jekyll.
    (site / ".nojekyll").touch()
    write_json(site / "index.json", index(site))
    print(f"published {tag}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: publish.py <tag> <site directory>")
    publish(sys.argv[1], Path(sys.argv[2]).resolve())

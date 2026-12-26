"""A small software bill of materials: every installed distribution that a package
needs, directly or through others, with its version and licence (Lecture 40).

    python3 tools/sbom.py [DISTRIBUTION]          default: scikit-learn
    python3 tools/sbom.py --json [DISTRIBUTION]   the same as CycloneDX-style JSON

It reads the metadata of the installed distributions (importlib.metadata), so it lists
what is installed on this computer, not what a package index offers.
"""

from __future__ import annotations

import json
import re
import sys
from importlib import metadata


def requirements(dist: str) -> list[str]:
    """The names of the distributions that dist requires on this computer: not the
    optional extras, nor those for another system or version of Python (a requirement
    such as `colorama; sys_platform == "win32"` is needed only on Windows)."""
    out = []
    for req in metadata.requires(dist) or []:
        name, _, marker = req.partition(";")
        if marker and not applies(marker.strip()):
            continue
        out.append(re.split(r"[ <>=!~\[(]", name.strip(), maxsplit=1)[0])
    return out


def applies(marker: str) -> bool:
    """Does an environment marker hold here (with no extra asked for)?"""
    try:
        from packaging.markers import Marker
    except ImportError:  # without the packaging library: leave out extras only
        return "extra ==" not in marker
    return Marker(marker).evaluate({"extra": ""})


def licence(dist: str) -> str:
    md = metadata.metadata(dist)
    if md.get("License-Expression"):
        return str(md["License-Expression"])
    text = md.get("License") or ""
    if not text or len(text) > 40:
        classifiers = [
            c.split(" :: ")[-1]
            for c in md.get_all("Classifier") or []
            if c.startswith("License ::")
        ]
        text = (
            classifiers[0]
            if classifiers
            else (text.splitlines()[0][:40] if text else "?")
        )
    return text


def tree(dist: str, depth: int = 0, seen: set[str] | None = None, rows=None):
    seen = set() if seen is None else seen
    rows = [] if rows is None else rows
    key = dist.lower().replace("_", "-")
    version = metadata.version(dist)
    rows.append((depth, dist, version, licence(dist), key in seen))
    if key not in seen:
        seen.add(key)
        for r in requirements(dist):
            try:
                tree(r, depth + 1, seen, rows)
            except metadata.PackageNotFoundError:
                rows.append((depth + 1, r, "not installed", "", False))
    return rows


if __name__ == "__main__":
    args = sys.argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    rows = tree(args[0] if args else "scikit-learn")
    if as_json:
        comps = {(n, v, lic) for _, n, v, lic, _ in rows}
        doc = {
            "bomFormat": "CycloneDX",
            "specVersion": "1.6",
            "version": 1,
            "components": [
                {
                    "type": "library",
                    "name": n,
                    "version": v,
                    "purl": f"pkg:pypi/{n.lower()}@{v}",
                    "licenses": [{"license": {"name": lic}}],
                }
                for n, v, lic in sorted(comps)
            ],
        }
        print(json.dumps(doc, indent=1))
    else:
        for depth, name, version, lic, again in rows:
            mark = " (see above)" if again else ""
            print(f"{'  ' * depth}{name} {version}  [{lic}]{mark}")

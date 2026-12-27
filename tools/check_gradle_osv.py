#!/usr/bin/env python3
# Copyright 2026 The tvBro authors
# SPDX-License-Identifier: Apache-2.0
"""Checks the resolved Gradle libraries against the OSV database (https://osv.dev). osv-scanner does not see them,
because the build has no Gradle lockfile.

usage: check_gradle_osv.py LIBS.txt     (output of tools/resolved-libs.init.gradle)
Exit code 1 when a library has a known advisory; 2 when the check itself could not be done (never a silent pass).
"""
import json, re, sys, time, urllib.request

API = "https://api.osv.dev/v1/querybatch"
LINE = re.compile(r"^LIB ([^:\s]+:[^:\s]+):([^:\s]+)$")
# Libraries that ship with the Android app and the desktop app: when one is missing, the list is not complete.
EXPECTED = ("androidx.media3:media3-exoplayer", "com.squareup.okhttp3:okhttp", "eu.agno3.jcifs:jcifs-ng",
            "org.bouncycastle:bcprov-jdk18on", "net.java.dev.jna:jna-platform")


def query(libs):
    body = json.dumps({"queries": [{"package": {"ecosystem": "Maven", "name": n}, "version": v} for n, v in libs]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(API, body, {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                results = json.load(r)["results"]
            if len(results) != len(libs):
                raise ValueError(f"{len(results)} answers for {len(libs)} libraries")
            return results
        except Exception as e:
            print(f"OSV query failed ({e})", file=sys.stderr)
            if attempt < 3:
                time.sleep(5 * 2 ** attempt)
    return None


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    with open(argv[0], encoding="utf-8-sig") as f:
        libs = sorted({m.groups() for m in (LINE.match(line.strip()) for line in f) if m})
    names = {n for n, _ in libs}
    missing = [e for e in EXPECTED if e not in names]
    if missing:
        print(f"check_gradle_osv: incomplete library list ({len(libs)} found), missing {', '.join(missing)}")
        return 2
    results = query(libs)
    if results is None:
        print("check_gradle_osv: OSV could not be reached; nothing was checked")
        return 2
    hits = 0
    for (name, version), res in zip(libs, results):
        ids = [v["id"] for v in res.get("vulns", [])]
        if ids:
            hits += 1
            print(f"{name}:{version}: " + ", ".join(f"https://osv.dev/{i}" for i in ids))
    if hits:
        print(f"check_gradle_osv: {hits} of {len(libs)} libraries have known advisories")
        return 1
    print(f"check_gradle_osv: {len(libs)} libraries, no known advisories")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

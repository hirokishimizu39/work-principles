#!/usr/bin/env python3
"""Prepare current raw main documents for Claude; pin by time and content hashes.

Uses the existing principles reader's snapshot format without changing Codex files.
The caller decides whether a failed preparation should fail the setup process.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import tempfile
import urllib.request
import uuid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cloud", required=True, action="store_true")
    parser.parse_args()
    package = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("principles", package / "principles.py")
    principles = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(principles)
    store = Path.home() / ".local/share/work-principles"
    store.mkdir(parents=True, exist_ok=True)
    state_path = store / "claude-preparation.json"
    state_path.unlink(missing_ok=True)
    entry = (package / "ENTRY-CLAUDE-CLOUD.md").read_text()
    memory = Path.home() / ".claude/CLAUDE.md"
    previous = memory.read_text() if memory.exists() else ""
    legacy_start = previous.find("## 開発時の原則：Claude Cloudの固定リリースをlocalで読む\n")
    if legacy_start >= 0:
        legacy = "".join(previous[legacy_start:].splitlines(keepends=True)[:14])
        # Only migrate the exact entry we previously published; retain user edits.
        if principles.digest(legacy.encode()) == "c60ca9cfd4d0cb373ab5be2f3653d201fda0b4d698570ca1e926001c679ee2a8":
            previous = previous.replace(legacy, entry, 1)
    if "<!-- constitution-local-sync" in previous and entry not in previous:
        raise RuntimeError("Existing principles entry differs; inspect before replacing")
    reader = store / "principles.py"
    if reader.exists() and reader.read_bytes() != (package / "principles.py").read_bytes():
        raise RuntimeError("Existing reader differs; inspect before replacing")
    memory.parent.mkdir(parents=True, exist_ok=True)
    if entry not in previous:
        # WHY NOT replace user memory: append only our entry and retain preferences.
        memory.write_text(previous.rstrip() + "\n\n" + entry)
    elif memory.read_text() != previous:
        memory.write_text(previous)
    reader.write_bytes((package / "principles.py").read_bytes())
    started_at = principles.now()
    preparation = str(uuid.uuid4())
    with tempfile.TemporaryDirectory(dir=store) as directory:
        stage = Path(directory)

        def download(name, pass_number):
            kind, relative = name.split("/", 1)
            url = ("https://raw.githubusercontent.com/" + principles.REPOS[kind]
                   + "/main/" + relative + "?principles_sync=" + preparation
                   + "&pass=" + str(pass_number))
            request = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})
            with urllib.request.urlopen(request, timeout=15) as response:
                data = response.read()
            # WHY NOT treat an empty/HTML success response as a principle document:
            # a proxy error page must fail preparation before a snapshot is published.
            if not data.strip() or data.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                raise RuntimeError("Invalid main document response: " + name)
            if pass_number == 1:
                target = stage / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            return name, principles.digest(data)

        # WHY NOT one pass: main can change between file requests. A second pass
        # detects differing responses without claiming a Git-commit-atomic snapshot.
        hashes = []
        for pass_number in (1, 2):
            with ThreadPoolExecutor(max_workers=4) as pool:
                hashes.append(dict(pool.map(lambda name: download(name, pass_number), principles.FILES)))
        if hashes[0] != hashes[1]:
            raise RuntimeError("Main documents changed during preparation; start a new preparation")
        checked_at = principles.now()
        files = hashes[0]
        content_hash = principles.digest(json.dumps(files, sort_keys=True).encode())
        versions = {kind: "content-sha256:" + principles.digest(json.dumps(
            {name: value for name, value in files.items() if name.startswith(kind + "/")},
            sort_keys=True).encode()) for kind in principles.REPOS}
        snapshot = store / "snapshots" / ("claude-main-" + content_hash)
        if not snapshot.exists():
            manifest = {"versions": versions, "sources": {"method": "raw-main-two-pass"},
                        "downloaded_at": checked_at, "files": files, "content_hash": content_hash}
            principles.write_json(stage / "manifest.json", manifest)
            snapshot.parent.mkdir(exist_ok=True)
            stage.rename(snapshot)
    local = principles.Store(store)
    local.verify(snapshot)
    state = {"task": "claude-prepare-" + preparation, "snapshot": str(snapshot),
             "versions": versions, "version_kind": "content-sha256", "content_hash": content_hash,
             "files": files, "retrieval_started_at": started_at, "checked_at": checked_at,
             "prepared_at": principles.now(), "note": "raw main retrieved twice; hashes are not Git commit SHAs"}
    principles.write_json(local.binding(state["task"]), state)
    principles.write_json(state_path, state)
    (store / "claude-preparation-error.txt").unlink(missing_ok=True)
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()

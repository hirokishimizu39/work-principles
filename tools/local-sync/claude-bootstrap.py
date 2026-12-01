#!/usr/bin/env python3
"""Install Claude-only Cloud memory and a published immutable raw-file release.

Uses the existing principles reader's snapshot format without changing Codex files.
The caller decides whether a failed preparation should fail the setup process.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import re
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
    if "<!-- constitution-local-sync" in previous and entry not in previous:
        raise RuntimeError("Existing principles entry differs; inspect before replacing")
    reader = store / "principles.py"
    if reader.exists() and reader.read_bytes() != (package / "principles.py").read_bytes():
        raise RuntimeError("Existing reader differs; inspect before replacing")
    memory.parent.mkdir(parents=True, exist_ok=True)
    if entry not in previous:
        # WHY NOT replace user memory: append only our entry and retain preferences.
        memory.write_text(previous.rstrip() + "\n\n" + entry)
    reader.write_bytes((package / "principles.py").read_bytes())
    release_bytes = (package / "claude-release.json").read_bytes()
    release = json.loads(release_bytes)
    if set(release["files"]) != set(principles.FILES):
        raise RuntimeError("Release file allowlist mismatch")
    for kind, sha in release["versions"].items():
        if kind not in principles.REPOS or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise RuntimeError("Invalid release revision")
    if set(release["versions"]) != set(principles.REPOS):
        raise RuntimeError("Incomplete release revisions")
    snapshot = store / "snapshots" / ("claude-release-" + principles.digest(release_bytes))
    if not snapshot.exists():
        with tempfile.TemporaryDirectory(dir=store) as directory:
            stage = Path(directory)

            def download(name):
                kind, relative = name.split("/", 1)
                url = ("https://raw.githubusercontent.com/" + principles.REPOS[kind]
                       + "/" + release["versions"][kind] + "/" + relative)
                with urllib.request.urlopen(url, timeout=15) as response:
                    data = response.read()
                if principles.digest(data) != release["files"][name]:
                    raise RuntimeError("Release document hash mismatch: " + name)
                target = stage / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)

            # WHY NOT API/archive discovery: Cloud scopes them to attached repos;
            # public committed raw files are the documented supported interface.
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(download, principles.FILES))
            manifest = {"versions": release["versions"], "sources": {"release": "public-raw"},
                        "downloaded_at": principles.now(), "files": release["files"]}
            principles.write_json(stage / "manifest.json", manifest)
            snapshot.parent.mkdir(exist_ok=True)
            stage.rename(snapshot)
    local = principles.Store(store)
    local.verify(snapshot)
    state = {"task": "claude-prepare-" + str(uuid.uuid4()), "snapshot": str(snapshot),
             "versions": release["versions"], "checked_at": release["checked_at"],
             "prepared_at": principles.now(), "note": "published fixed release; no main check during setup"}
    principles.write_json(local.binding(state["task"]), state)
    principles.write_json(state_path, state)
    (store / "claude-preparation-error.txt").unlink(missing_ok=True)
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()

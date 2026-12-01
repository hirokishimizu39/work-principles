#!/usr/bin/env python3
"""Pin canonical life/work documents per task; never mutate a source checkout.

Requires Python 3.9+ on macOS/Linux. Authenticated gh is preferred when present.
"""
import argparse
import datetime
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import urllib.error

REPOS = {"life": "hirokishimizu39/hirokishimizu39", "work": "hirokishimizu39/work-principles"}
WORK_FILES = ["AGENTS.md", "frontend/AGENTS.md", "backend/AGENTS.md", "lint.md"]
WORK_FILES += ["rules/" + name + ".md" for name in
               ("security", "coding", "commenting", "testing", "version-control")]
FILES = ["life/README.md"] + ["work/" + name for name in WORK_FILES]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(target, value):
    """Publish one complete file; a crash cannot leave a partial task binding."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        handle.write((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())
        temporary = Path(handle.name)
    temporary.replace(target)


def command(argv):
    result = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}): {argv[0]}: "
                           + result.stderr.decode(errors="replace")[:800])
    return result.stdout


class Store:
    """Serialize startup publication while allowing independent immutable task versions."""
    def __init__(self, root):
        self.root = root
        self.config = json.loads((root / "sources.json").read_text()) if (root / "sources.json").exists() else {}
        self.transports = {}

    def transport(self, kind):
        """Select once before retrieval; a failed fetch never switches transport."""
        if kind not in self.transports:
            public = self.source(kind).get("transport") == "public-https"
            if not public and shutil.which("gh"):
                status = subprocess.run(["gh", "auth", "status"], stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL, timeout=30)
                public = status.returncode != 0
            else:
                public = True
            self.transports[kind] = "public-https" if public else "gh"
        return self.transports[kind]

    def public_get(self, url):
        """Fetch public GitHub data without reading or copying any credentials."""
        request = urllib.request.Request(url, headers={"User-Agent": "work-principles-sync"})
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except urllib.error.URLError as error:
            raise RuntimeError("public HTTPS fetch failed: " + url + ": " + str(error)) from error

    def event(self, **data):
        with (self.root / "events.jsonl").open("a") as handle:
            handle.write(json.dumps({"time": now(), **data}, ensure_ascii=False) + "\n")

    def source(self, kind):
        return self.config.get(kind, {"provider": "github", "repo": REPOS[kind]})

    def guard(self):
        # WHY NOT pull/reset the existing clone: it may be in use by another session.
        for directory in self.config.get("guard_clones", []):
            clone = Path(directory).expanduser()
            if not clone.exists():
                raise RuntimeError(f"guard clone missing: {clone}")
            if command(["git", "-C", str(clone), "status", "--porcelain"]):
                raise RuntimeError(f"dirty clone: {clone}; preserve changes and resolve explicitly")
            if (clone / ".git/index.lock").exists():
                raise RuntimeError(f"clone busy: {clone}")

    def revision(self, kind):
        source = self.source(kind)
        if source["provider"] == "github":
            self.event(action="external", kind=kind, operation="commit-main")
            if self.transport(kind) == "gh":
                sha = command(["gh", "api", "repos/" + source["repo"] + "/commits/main", "--jq", ".sha"]).decode().strip()
            else:
                sha = json.loads(self.public_get("https://api.github.com/repos/" + source["repo"] + "/commits/main"))["sha"]
        elif source["provider"] == "git":
            repo = str(Path(source["path"]).resolve())
            if command(["git", "-C", repo, "status", "--porcelain"]):
                raise RuntimeError("dirty fixture/source: " + repo)
            self.event(action="source-check", kind=kind, operation="local-main")
            sha = command(["git", "-C", repo, "rev-parse", "refs/heads/main"]).decode().strip()
        else:
            raise RuntimeError("unknown source provider")
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise RuntimeError("invalid source revision")
        return sha

    def archive(self, kind, sha):
        source = self.source(kind)
        if source["provider"] == "git":
            return command(["git", "-C", source["path"], "archive", "--prefix=source/", sha])
        self.event(action="external", kind=kind, operation="archive", revision=sha)
        if self.transport(kind) == "public-https":
            return self.public_get("https://codeload.github.com/" + source["repo"] + "/tar.gz/" + sha)
        return command(["gh", "api", "repos/" + source["repo"] + "/tarball/" + sha])

    def verify(self, snapshot):
        manifest = json.loads((snapshot / "manifest.json").read_text())
        if sorted(manifest["files"]) != sorted(FILES):
            raise RuntimeError("incomplete snapshot manifest")
        for name, expected in manifest["files"].items():
            if digest((snapshot / name).read_bytes()) != expected:
                raise RuntimeError("snapshot modified: " + name)
        return manifest

    def binding(self, task):
        return self.root / "tasks" / (digest(task.encode()) + ".json")

    def begin(self, task, from_task=None):
        binding = self.binding(task)
        if binding.exists():
            result = json.loads(binding.read_text())
            self.verify(Path(result["snapshot"]))
            self.event(action="reuse", task=task, snapshot=result["snapshot"])
            return {**result, "reused": True, "note": "pinned version; no remote check in this task"}
        if from_task:
            # WHY NOT implicit offline fallback: inheritance must be explicit and
            # retain the preparation timestamp instead of claiming a fresh check.
            source_binding = self.binding(from_task)
            if not source_binding.exists():
                raise RuntimeError("preparation task not synchronized: " + from_task)
            result = json.loads(source_binding.read_text())
            self.verify(Path(result["snapshot"]))
            result = {**result, "task": task, "prepared_task": from_task,
                      "note": "explicit preparation snapshot; no remote check at task start"}
            write_json(binding, result)
            self.event(action="inherit", **result)
            return {**result, "reused": False}
        self.guard()
        versions = {kind: self.revision(kind) for kind in REPOS}
        identity = digest(json.dumps({"versions": versions, "sources": {k: self.source(k) for k in REPOS}}, sort_keys=True).encode())
        snapshot = self.root / "snapshots" / identity
        if not snapshot.exists():
            with tempfile.TemporaryDirectory(dir=self.root) as temporary:
                stage = Path(temporary)
                for kind in REPOS:
                    wanted = ["README.md"] if kind == "life" else WORK_FILES
                    # Read regular allowlisted members only; never extract symlinks or paths.
                    with tarfile.open(fileobj=io.BytesIO(self.archive(kind, versions[kind])), mode="r:*") as archive:
                        found = {}
                        for member in archive.getmembers():
                            relative = member.name.partition("/")[2]
                            if relative in wanted and member.isfile():
                                if relative in found:
                                    raise RuntimeError("duplicate archive member")
                                found[relative] = archive.extractfile(member).read()
                        if set(found) != set(wanted):
                            raise RuntimeError("canonical archive missing required documents: " + kind)
                        for name, data in found.items():
                            target = stage / kind / name
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_bytes(data)
                manifest = {"versions": versions, "sources": {k: self.source(k) for k in REPOS}, "downloaded_at": now(),
                            "files": {name: digest((stage / name).read_bytes()) for name in FILES}}
                write_json(stage / "manifest.json", manifest)
                snapshot.parent.mkdir(exist_ok=True)
                stage.rename(snapshot)
        self.verify(snapshot)
        # Check again before publication: a dirty clone that appeared during download blocks it.
        self.guard()
        result = {"task": task, "checked_at": now(), "versions": versions, "snapshot": str(snapshot)}
        write_json(binding, result)
        self.event(action="begin", **result)
        return {**result, "reused": False}

    def read(self, task, name):
        """Verify the entire pinned snapshot before returning one complete document."""
        binding = self.binding(task)
        if not binding.exists():
            raise RuntimeError("task not synchronized; run begin first")
        state = json.loads(binding.read_text())
        snapshot = Path(state["snapshot"])
        self.verify(snapshot)
        data = (snapshot / name).read_text()
        self.event(action="read", task=task, document=name, snapshot=str(snapshot))
        print(data, end="" if data.endswith("\n") else "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=os.environ.get("PRINCIPLES_HOME", str(Path.home() / ".local/share/work-principles")))
    sub = parser.add_subparsers(dest="action", required=True)
    begin = sub.add_parser("begin", help="Check both main revisions once and pin for a new task ID")
    begin.add_argument("--task", required=True, help="unique session/task ID; reuse only within the same work")
    begin.add_argument("--from-task", help="Explicitly inherit a verified preparation snapshot without network")
    read = sub.add_parser("read", help="Print one verified local document; performs no network access")
    read.add_argument("--task", required=True)
    read.add_argument("document", choices=FILES)
    sub.add_parser("status", help="Show local task bindings, without remote access")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    try:
        store = Store(root)
        # WHY NOT lock reads: published snapshots never change, so a different
        # task's synchronization must not interrupt an active task's reads.
        if args.action == "read":
            store.read(args.task, args.document)
        elif args.action == "status":
            print(json.dumps([json.loads(p.read_text()) for p in sorted((root / "tasks").glob("*.json"))], indent=2))
        else:
            with (root / ".sync.lock").open("a") as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise RuntimeError("synchronization busy; retry after the active command finishes")
                print(json.dumps(store.begin(args.task, args.from_task), ensure_ascii=False, indent=2))
    except (RuntimeError, OSError, ValueError, KeyError, subprocess.TimeoutExpired, tarfile.TarError) as error:
        print("NOT SYNCHRONIZED / DO NOT CLAIM LATEST: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

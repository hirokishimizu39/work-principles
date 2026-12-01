#!/usr/bin/env python3
"""Install only the Codex Cloud entry, then publish a fresh preparation binding.

Setup/maintenance runs this while network is available. Agent tasks inherit locally.
"""
import json
from pathlib import Path
import subprocess
import sys
import uuid


def main():
    package = Path(__file__).resolve().parent
    store = Path.home() / ".local/share/work-principles"
    task = "cloud-prepare-" + str(uuid.uuid4())
    codex = Path.home() / ".codex/AGENTS.md"
    if codex.exists() and "<!-- constitution-local-sync" in codex.read_text():
        # WHY NOT overwrite an existing entry: it may contain later user edits.
        for name in ("ENTRY.md", "principles.py"):
            source = "ENTRY-CLOUD.md" if name == "ENTRY.md" else name
            if not (store / name).exists() or (store / name).read_bytes() != (package / source).read_bytes():
                raise SystemExit("Installed package differs; inspect settings before replacing")
        if (package / "ENTRY-CLOUD.md").read_text() not in codex.read_text():
            raise SystemExit("Cloud entry changed; inspect before replacing")
    else:
        subprocess.run([sys.executable, str(package / "install.py"), "--cloud", "--apply",
                        "--backup", str(Path.home() / ("principles-backup-" + task))], check=True)
    state_path = store / "cloud-preparation.json"
    # A failed new preparation must not leave a usable previous preparation pointer.
    state_path.unlink(missing_ok=True)
    sources = {kind: {"provider": "github", "repo": repo, "transport": "public-https"}
               for kind, repo in {"life": "hirokishimizu39/hirokishimizu39",
                                  "work": "hirokishimizu39/work-principles"}.items()}
    (store / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
    result = subprocess.run([sys.executable, str(store / "principles.py"), "begin", "--task", task],
                            check=True, stdout=subprocess.PIPE, text=True)
    state = json.loads(result.stdout)
    state_path.write_text(json.dumps(state, indent=2) + "\n")
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()

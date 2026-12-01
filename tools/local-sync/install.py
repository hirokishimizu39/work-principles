#!/usr/bin/env python3
"""Install portable local-sync entrypoints; preserve unrelated user/project settings.

Run without --apply first. Backups retain content and original symlink targets.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil


def fingerprint(path):
    if path.is_symlink():
        return "link:" + str(path.readlink())
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--backup", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--cloud", action="store_true", help="Codex only; explicit preparation snapshot entry")
    args = parser.parse_args()
    home = args.home.resolve()
    package = Path(__file__).resolve().parent
    store = home / ".local/share/work-principles"
    entry = (package / ("ENTRY-CLOUD.md" if args.cloud else "ENTRY.md")).read_text()
    codex = home / ".codex/AGENTS.md"
    claude = home / ".claude/CLAUDE.md"
    old_codex = codex.read_text() if codex.exists() else ""
    old_claude = claude.read_text() if claude.exists() and not args.cloud else ""
    marker = "## 開発時の原則の読み込み"
    if "<!-- constitution-local-sync" in old_codex or "<!-- constitution-local-sync" in old_claude:
        raise SystemExit("Already installed; inspect current state rather than blindly reinstalling")
    guideline, separator, remainder = old_codex.partition("## Addnessと働く")
    moved = guideline.strip() if guideline.startswith("# Repository Guidelines") and separator else ""
    base = (separator + remainder) if moved else old_codex
    base = base.split(marker)[0].rstrip()
    changes = {codex: base + "\n\n" + entry}
    if moved:
        target = home / ".codex/skills/AGENTS.md"
        existing = target.read_text() if target.exists() else ""
        changes[target] = existing.rstrip() + ("\n\n" if existing else "") + moved + "\n"
    old_claude = old_claude.split(marker)[0].rstrip()
    start = old_claude.find("## 仕事の憲法")
    end = old_claude.find("## Addnessと働く", start)
    claude_entry = ("## 仕事の憲法\n\n"
                    "@~/.local/share/work-principles/ENTRY.md\n\n"
                    "上のimportは同期・local本文を選ぶ入口だけ。本文は作業IDで固定して実toolで読む。\n"
                    "既存のpaths条件は補助入口として保持する。branch-workflow/goal-decomposition等の手元ルールは保持。\n\n")
    if start >= 0 and end > start:
        old_claude = old_claude[:start] + claude_entry + old_claude[end:]
    else:
        old_claude += "\n\n" + claude_entry
    if not args.cloud:
        changes[claude] = old_claude.rstrip() + "\n\n<!-- constitution-local-sync installed 2026-12-01 -->\n"
    changes[store / "ENTRY.md"] = entry
    changes[store / "principles.py"] = (package / "principles.py").read_text()
    for name in ("frontend", "backend", "coding", "commenting", "testing", "version-control", "security"):
        if args.cloud:
            break
        rule = home / ".claude/rules" / (name + ".md")
        old = rule.read_text() if rule.exists() else ""
        # Preserve paths matching, but do not import a mutable checkout's stale body.
        match = re.match(r"\A---\n.*?\n---\n", old, flags=re.S)
        header = match.group() + "\n" if match else ""
        document = name + "/AGENTS.md" if name in ("frontend", "backend") else "rules/" + name + ".md"
        changes[rule] = header + f"# {name} の参照入口\n\n開発時に必要なら、globalの同期手順で固定した作業IDの `work/{document}` をlocalから全文読む。\npathsだけで必要性を決めず、一般質問では同期・本文取得をしない。本文の正本はGitHubで、ここには複製しない。\n"
    clone = home / "Desktop/dev/work-principles"
    if not args.cloud and clone.exists() and not (store / "sources.json").exists():
        changes[store / "sources.json"] = json.dumps({"guard_clones": [str(clone)]}, indent=2) + "\n"
    print(json.dumps({"changed_paths": [str(p) for p in changes], "apply": args.apply}, indent=2))
    if not args.apply:
        return
    args.backup.mkdir(parents=True, exist_ok=False)
    manifest = []
    for index, (target, content) in enumerate(changes.items()):
        backup = args.backup / str(index)
        before = fingerprint(target)
        link = str(target.readlink()) if target.is_symlink() else None
        if target.exists():
            shutil.copyfile(target, backup)
        manifest.append({"path": str(target), "before": before, "link": link, "backup": str(backup)})
    (args.backup / "manifest.json").write_text(json.dumps(manifest, indent=2))
    for row, (target, content) in zip(manifest, changes.items()):
        if fingerprint(target) != row["before"]:
            raise SystemExit("Concurrent setting edit; stop: " + str(target))
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".constitution-new")
        with temporary.open("x") as handle:
            handle.write(content)
        temporary.replace(target)
        row["after"] = fingerprint(target)
        (args.backup / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print("Installed; no source checkout, project file, authentication or hook changed")


if __name__ == "__main__":
    main()

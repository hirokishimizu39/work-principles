#!/bin/bash
# Stop hook から（または指示文の最後に手で）呼ぶ。失敗しても作業は止めない。
[ -n "$ORCA_WEBHOOK_URL" ] || exit 0
IN="$(cat 2>/dev/null || true)"
python3 - "$IN" <<'PYIN' | curl -sS -m 10 -X POST -H 'Content-Type: application/json' --data-binary @- "$ORCA_WEBHOOK_URL" >/dev/null 2>&1 || true
import json, os, re, subprocess, sys
try: d = json.loads(sys.argv[1] or "{}")
except Exception: d = {}
sid = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "")
url = "https://claude.ai/code/" + sid.replace("cse_", "session_", 1) if sid else ""
def sh(*a):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=5, cwd=d.get("cwd") or None).stdout.strip()
    except Exception: return ""
msg = d.get("last_assistant_message") or ""
item = ""
tp = d.get("transcript_path")
if tp and os.path.exists(tp):
    with open(tp, errors="ignore") as f:
        m = re.search(r"CoSアイテム[:：]\s*(\d+)", f.read(200000))
        if m: item = m.group(1)
prs = re.findall(r"https://github\.com/[\w.-]+/[\w.-]+/pull/\d+", msg)
last = msg.strip().splitlines()[-1] if msg.strip() else ""
outcome = "完了" if "【完了】" in last else "止まった" if "【止まった】" in last else ("PRあり" if prs else "不明")
print(json.dumps({"session_url": url, "session_id": sid, "branch": sh("git", "branch", "--show-current"),
  "pr_url": prs[-1] if prs else "", "outcome": outcome, "item": item, "last_message": msg[-1500:]}, ensure_ascii=False))
PYIN
exit 0

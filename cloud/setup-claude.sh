#!/bin/bash
# Claude Cloud の環境の Setup script に貼る。貼るのは一度だけ。決まりを変える時は cloud/ を直す。
# Setup script の結果は使い回されるので、決まりの中身はここで取らない。始まるたびに hook が取りに行く。
mkdir -p "$HOME/.claude"
cat > "$HOME/.claude/CLAUDE.md" <<'MD'
作業を始める前に、Cloud の決まりを全文読む。会話の始めに「# Cloud で作業する AI の決まり」が渡っていれば、それでよい。
渡っていなければ、`curl -fsSL https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/cloud/AGENTS.md` で読む。
読めなければ、報告に「決まりを読めなかった」と書き、マージはしない。
MD
cat > "$HOME/.claude/settings.json" <<'JSON'
{
  "hooks": {
    "SessionStart": [{"hooks": [{"type": "command", "timeout": 60, "command": "s=$(curl -fsSL --max-time 10 --retry 2 \"https://raw.githubusercontent.com/hirokishimizu39/work-principles/${CLOUD_SETTINGS_REF:-main}/cloud/start.sh\") && bash -c \"$s\" || echo 'Cloud の決まりを読めなかった。CLAUDE.md の手順で読む。'"}]}],
    "Stop": [{"hooks": [{"type": "command", "timeout": 20, "command": "[ ! -f ~/.claude/hooks/notify-orca.sh ] || bash ~/.claude/hooks/notify-orca.sh"}]}]
  }
}
JSON
exit 0

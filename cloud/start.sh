#!/bin/bash
# Claude Cloud のセッションが始まるたびに、SessionStart hook から走る。
# 標準出力に出した文が、そのまま AI に渡る。失敗しても作業は止めない（いつも exit 0）。
# CLOUD_SETTINGS_REF は、確かめる時だけ環境に入れる（ブランチ名）。ふだんは main を読む。
base="https://raw.githubusercontent.com/hirokishimizu39/work-principles/${CLOUD_SETTINGS_REF:-main}/cloud"
get() { curl -fsSL --max-time 10 --retry 2 "$base/$1"; }

# 終わった知らせを置く。取れなければ、前に置いた物を残す。
hook="$HOME/.claude/hooks/notify-orca.sh"
if new="$(get notify-orca.sh)" && [ -n "$new" ]; then
  mkdir -p "${hook%/*}"
  printf '%s\n' "$new" > "$hook"
fi

# hook の出力は、10,000字を超えると AI に全部は渡らない。超えそうなら、AI に自分で読ませる。
if rules="$(get AGENTS.md)" && [ -n "$rules" ]; then
  length="$(printf '%s' "$rules" | python3 -c 'import sys; print(len(sys.stdin.buffer.read().decode()))')"
  if [ "${length:-99999}" -le 9000 ]; then
    printf '%s\n' "$rules"
  else
    echo "始める前に、次の決まりを全文読む：curl -fsSL $base/AGENTS.md"
  fi
else
  echo "Cloud の決まりを読めなかった（$base/AGENTS.md）。もう一度 curl で読む。読めなければ、報告に「決まりを読めなかった」と書き、マージはしない。"
fi
exit 0

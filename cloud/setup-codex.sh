#!/bin/bash
# Codex Cloud の環境の Install script に足す。足して Publish するのは一度だけ。決まりを変える時は cloud/ を直す。
# Publish した時のファイルが次のタスクに使われるので、決まりの中身ではなく「読みに行く」という文だけを置く。
mkdir -p "$HOME/.codex"
cat > "$HOME/.codex/AGENTS.md" <<'MD'
作業を始める前に、`curl -fsSL https://raw.githubusercontent.com/hirokishimizu39/work-principles/main/cloud/AGENTS.md` で Cloud の決まりを全文読み、それに従う。
読めなければ、報告に「決まりを読めなかった」と書き、マージはしない。
MD

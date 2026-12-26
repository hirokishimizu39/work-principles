# 本人に見せる HTML

最終更新：2026-12-26

依頼文に「本人に見せる HTML」とある時だけ読む。

- リポジトリの外（例：`~/reports/<名前>.html`）に作る。コミットしない。PR に混ぜない。外に公開しない（gist や共有のページも使わない）。
- 画像も中に埋め込み、外の読み込み（CDN など）を使わず、1ファイルで開ける形にする。
- できたら、次の1行で送る。`ORCA_WEBHOOK_URL` は環境に入っている。値は書き出さない。

  ```
  python3 -c 'import base64,json,os,sys,urllib.request as u;f,t=sys.argv[1],sys.argv[2];d={"kind":"html_report","title":t,"filename":os.path.basename(f),"session_id":os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID",""),"item":sys.argv[3] if len(sys.argv)>3 else "","html_b64":base64.b64encode(open(f,"rb").read()).decode()};u.urlopen(u.Request(os.environ["ORCA_WEBHOOK_URL"],json.dumps(d).encode(),{"Content-Type":"application/json"}),timeout=20);print("sent")' <HTML のパス> '<題>' '<依頼文にある項目番号>'
  ```

- 「sent」と出たら、報告に「本人に見せる HTML を送った：<題>」と書く。送れなかったら、出た文を報告に書く（URL は消す）。

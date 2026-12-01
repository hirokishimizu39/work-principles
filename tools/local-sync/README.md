# 開始時同期・local本文参照の配置物

## Cloud専用（このpackageの追加機能）

`bootstrap.py` はCodexだけを配置し、公開HTTPSで準備用のUUIDに両mainを固定する。
`cloud-preparation.json` は準備のtask・SHA・checked_at・snapshot。作業中の新IDは
`begin --task <新ID> --from-task <準備task>` で明示的に同じ版を引き継ぐ。
これは準備時の版であり、作業開始時のmain再確認ではない。Macの通常beginは従来どおり。
`install.py --cloud` はClaudeの有無にかかわらずClaudeファイルを読み書きしない。
同一packageのbootstrap再実行は新しい準備UUIDで更新確認する。既設packageが異なる時は
勝手に上書きせず停止する。準備失敗時は古い準備pointerを残さない。
setup-A.shは未公開のtools/local-syncを取得する公開後用、setup-B.shは同じpackage内蔵。
このフォルダの外側に両スニペットとreport-cloud.mdがある。公開pushは行っていない。

Python 3.9以上と通常のCA証明書storeが必要。公開HTTPSでは認証・git・ghは不要。
通常モードでは認証済みghがあればghを使い、ghが無い/未認証なら公開HTTPSを選ぶ。
一度取得を開始してからの権限・通信・rate limitエラーでは別方式へ切り替えず停止する。
Cloudのsources.jsonだけ明示的にpublic-httpsを指定し、認証情報へ依存しない。
通信先はapi.github.com（main SHA）、codeload.github.com（固定SHA archive）、
Aの場合のみraw.githubusercontent.com（hash検証付きpackage）。TLS検証を無効にしない。

## Mac/Linux通常モード

Cloud以外は `install.py --backup <新規backupディレクトリ>` で対象を確認し、
承認済みなら同じ引数に `--apply` を付ける。通常installはCodex/Claudeを配置する。
`begin --task <一意ID>` は両mainを確認し版固定、同IDのbegin/readは外部取得しない。
`--root` または `PRINCIPLES_HOME` でstoreを隔離できる。
Git fixtureと既存clone guardはgitが必要。公開GitHubの同期だけならgitは不要。
既設置時は停止するので、後続の本人の編集を確認してから更新する。

## 配置物と復旧

ENTRY.mdはMac/Linux通常入口、ENTRY-CLOUD.mdはCloud専用入口。
install.pyはバックアップmanifestを作り、他の節を保持して入口を配置する。
principles.pyはmain確認・固定archive取得・本文hash検証・作業ごとの版固定を担う。
bootstrap.pyはCloud専用配置と新しい準備UUIDへの同期を行う。

snapshotsを手編集しない。失敗時は未同期と表示して停止し、古い版へ自動fallbackしない。
復旧時はinstallのbackup manifestにある変更後hashを現物と比較し、一致を確認してから
元ファイル/元symlinkを復元する。後続の編集があれば上書きしない。
公開repo、製品コード、認証情報、hooksや定期監視は変更しない。

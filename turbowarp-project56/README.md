# プロジェクト56 — TurboWarp 更新配布

## ダウンロード

- [最新版のバージョンとダウンロードURL](latest.json)
- [更新データ（version.txt）](version.txt)
- [最新版 v4（コスチューム選択・更新修正版）](releases/project-4.sb3?raw=true)
- [SB3の配布フォルダ](releases/)

緑の旗では更新情報だけを確認します。新版がある場合、UPDATEボタンまたはUキーを押したときだけダウンロードします。保存されたファイルはTurboWarpで開き直してください。誤った自動ダウンロードを避けるため、v4を開いてください。

## 管理者：GitHubの画面からアップデート

[新しいリリースを作成](https://github.com/chinoyuuki3-del/yuuki/releases/new)

1. Tag（タグ）に `project56-v5` のように、現在の版より大きい番号を設定し、mainを選びます。
2. Release title（タイトル）は自由に入力します。
3. 編集した `.sb3` を下の添付欄にドラッグ＆ドロップします。添付は1個、25MBまでです。
4. Publish releaseを押します。自動処理の状況は[Actions](https://github.com/chinoyuuki3-del/yuuki/actions)から確認できます。

既に専用incomingフォルダにSB3をアップロードしている場合は、添付の代わりに説明欄へ `URL: https://raw.githubusercontent.com/chinoyuuki3-del/yuuki/main/turbowarp-project56/incoming/ファイル名.sb3` の形式（ファイル名は半角英数字）で指定できます。外部サイトのURLは受け付けません。

自動処理はファイル構造とバージョンを検査し、新版SB3と `version.txt`、`latest.json` を同じコミットで公開します。旧版は配布フォルダから削除されます。過去のGit履歴や元のリリース添付はバックアップとして残ります。公開済みのファイル以外は変更しません。

元のゲームは維持され、更新確認にはTurboWarpのFetchとFiles拡張機能を利用しています。

# BURGER WORKS v2

TurboWarp専用のオリジナルハンバーガー工場ゲームです。

## プレイ
- [最新版SB3](releases/BURGER_WORKS_v2.sb3?raw=true)
- [配信バージョン](version.txt)
- [配信情報](latest.json)

TurboWarp DesktopまたはWebエディターでSB3を開き、緑の旗を押します。工場と設備のタブで画面を切り替えます。起動時はFetchでバージョンを確認するだけです。UPDATEボタンまたはUキーで新版があるときのみFiles拡張でダウンロードを要求します。ファイルを開き直すと新しい版で遊べます。

## 次のバージョンの公開
1. ゲームの内部変数「現在の版」を次の整数（例: 3）にして、緑の旗で設定する値も変更してください。
2. 新しいSB3を `burger-works/releases/BURGER_WORKS_v3.sb3` にアップロードします。
3. `latest.json` の版番号・URL・ハッシュ・サイズを実ファイルに合わせて更新します。
4. 最後に `version.txt` の中身を半角整数 `3` に更新します。旧版やProject56のファイルは変更しません。

ゲーム内更新はGitHubのこのフォルダーのversion.txtのみを信頼し、正の整数かつ内部版より大きい場合にだけ固定フォルダーからSB3を取得する構成です。自動上書きはしません。

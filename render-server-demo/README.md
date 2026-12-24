# Render 操作ブラウザ

PC のブラウザで URL 入力やクリック位置の計算を行い、操作データを Render に送ります。Render 上の Chromium が対応する公開サイトを読み込んで描画し、画面画像を PC に返します。クリック、スクロール、文字入力、URL 移動、戻る、進むに対応します。JavaScript を有効にしています。読み込み中は時間の目安を表示します。通信は許可されたホストの GET に限定します。ChatGPT のチャットや外部ログインは、元サイトを直接開いて使います。Render にログイン状態はありません。

対応ページは Wikipedia、NASA、IANA、Example.com の HTTPS URL です。ChatGPT は「ChatGPTを開く」から普段のブラウザで開いてください。外部サイトや一部の動的機能は利用できません。

Node.js 22.17 以上の Linux で `npm ci`、`npm start` を実行し http://localhost:3000 を開きます。テストは `npm test` です。

同時ブラウザは一つです。終了ボタンで閉じます。90 秒の無操作または 5 分経過で自動終了します。

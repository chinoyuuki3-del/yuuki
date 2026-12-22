# Render 操作ブラウザ

Render 上の Chromium で対応する公開サイトを開き、クリック、スクロール、文字入力、URL 移動、戻る、進むを操作します。JavaScript を有効にしています。通信は許可されたホストの GET に限定します。ログインは認証情報を Render に送らないよう、元サイトを直接開いて行います。

対応ページは Wikipedia、NASA、IANA、Example.com の HTTPS URL です。外部サイトや一部の動的機能は利用できません。

Node.js 22.17 以上の Linux で `npm ci`、`npm start` を実行し http://localhost:3000 を開きます。テストは `npm test` です。

同時ブラウザは一つです。終了ボタンで閉じます。90 秒の無操作または 5 分経過で自動終了します。

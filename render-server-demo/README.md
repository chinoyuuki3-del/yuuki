# Render サイト画面プレビュー

Render の Chromium で許可済み公開サイトを描画して PNG を返します。JavaScript は無効です。ログインやサイト操作には対応しません。

Node.js 22 以上の Linux で `npm ci`、`npm start` を実行し http://localhost:3000 を開きます。テストは `npm test` です。

Render Web Service の Build Command は `npm ci`、Start Command は `npm start` です。サイトは server.js の sites と allowedHosts で管理します。外部サイトの応答や Chromium の起動状況によって描画が失敗する場合があります。

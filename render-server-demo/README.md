# Render 通信デモ

ブラウザからサーバーにリクエストし、サーバーが Example.com の公開ページ に通信します。通信先は固定です。

## PC で試す

Node.js 18 以上でこのフォルダを開き、`npm start` を実行します。ブラウザで http://localhost:3000 を開きます。テストは `npm test` です。

## Render に配置する

1. このフォルダの中身を GitHub リポジトリに置きます。
2. Render で Web Service を作り、そのリポジトリを選びます。
3. Runtime は Node、Build Command は `npm install`、Start Command は `npm start` にします。サブフォルダに置いた場合は Root Directory も設定します。
4. 利用可能なプランと料金を確認して作成します。公開 URL を開いてボタンを押します。

公開ページ の制限やネットワーク障害で失敗することがあります。学校や家庭のアクセス制限を解除する機能はありません。

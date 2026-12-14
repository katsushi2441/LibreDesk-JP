# LibreDesk-JP

LibreDesk-JPは、オープンソースのカスタマーサポート基盤
[LibreDesk](https://github.com/abhinavxd/libredesk)を日本企業で導入しやすくした、
非公式の完全日本語対応版です。

## 日本語版の特徴

- 英語版に存在するUI文言1,531項目をすべて日本語化
- 新規インストール時の管理画面・システムメッセージを日本語に設定
- 新規ヘルプセンターの既定言語を日本語に設定
- AIアシスタント、コパイロット、ナレッジベース、監査ログの新機能も日本語化
- 英語版に文言が追加された際、日本語の不足を検出するCIを搭載
- 上流LibreDeskを`upstream`として継続的に取り込める構成

LibreDesk本体の機能、API、データ構造は変更していません。

## 主な機能

- メールとWebチャットを統合した受信箱
- Webサイトへ埋め込めるライブチャット
- 公開ヘルプセンターとナレッジベース
- AIアシスタントと担当者向けコパイロット
- 自動割り当て、自動化ルール、SLA管理
- ロール・権限、CSAT、分析、監査ログ
- HTTP/JSON API、Webhook、OIDC SSO

## 必要環境

- Docker Engine
- Docker Compose v2
- PostgreSQL 17とRedis 7を実行できるVPS
- リバースプロキシとHTTPSを利用できる独自ドメイン（本番運用時）

共用レンタルサーバーではなく、VPSまたはクラウド環境を推奨します。

## Dockerでの導入

```bash
git clone https://github.com/katsushi2441/LibreDesk-JP.git
cd LibreDesk-JP

cp config.sample.toml config.toml
```

`config.toml`の`[app] encryption_key`を設定します。

```bash
openssl rand -hex 16
```

表示された32文字を`encryption_key`へ設定してから、日本語版をビルドして起動します。

```bash
docker compose -f docker-compose.jp.yml up -d --build
docker exec -it libredesk_jp_app ./libredesk --set-system-user-password
```

構成ファイルは`docker-compose.jp.yml`だけを指定します。本家の`docker-compose.yml`と
重ねると、本家側のポート指定が残り、PostgreSQL（5432）とRedis（6379）がホストに出るため、
同じ番号を使うサービスがあると衝突します。画面も9000と18355の両方に出ます。

ログインはHTTPSで開いた画面から行います。見本設定（`disable_secure_cookies = false`）
では、ログインのクッキーにSecure属性が付き、`http://サーバーのIP:18355/`で開くと
ブラウザーがクッキーを保存しないためログインできません。リバースプロキシとHTTPSの
設定、および試すだけの場合の開き方は`docs/導入手順書.md`の手順6・7を参照してください。
ログインのユーザー名は`System`、パスワードは上のコマンドで設定したものです。

## 既存LibreDeskからの切り替え

既存データベースの言語設定は上書きしません。管理画面の一般設定で言語を
`日本語`へ変更してください。日本語版コンテナへ切り替える前に、PostgreSQLと
アップロードファイルをバックアップしてください。

## 翻訳の完全性確認

```bash
python3 scripts/check-ja-i18n.py
```

英語版の全キー、日本語版の対応キー、変数プレースホルダー（英語版と日本語版で同じ集合か。
日本語にだけある`{name}`なども検出）、複数形の区切りを検証します。

## 上流の更新を取り込む

```bash
git remote add upstream https://github.com/abhinavxd/libredesk.git
git fetch upstream
git rebase upstream/main
python3 scripts/check-ja-i18n.py
```

上流で英語文言が追加された場合、検証スクリプトが不足する日本語キーを報告します。

## ライセンス

LibreDeskおよびLibreDesk-JPは
[GNU Affero General Public License v3.0](LICENSE)で提供されます。
ネットワーク経由で改変版を提供する場合を含め、AGPL-3.0の条件に従ってください。

LibreDeskは上流開発者の商標・プロジェクトです。LibreDesk-JPは株式会社エクスブリッジが
管理する非公式の日本語対応プロジェクトであり、上流公式版ではありません。

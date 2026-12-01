# ヒロキのシネマ手帳

見た映画に点数とコメントを残し、その記録から AI（Claude）が次の1本を選ぶ、自分専用の iPhone アプリです。
ホーム画面に追加すると、普通のアプリと同じように全画面で動きます。

- 記録の保存：Supabase（無料のクラウドデータベース）。機種変更しても消えません
- AI：Claude API（Claude Opus 5.5）。API キーは iPhone の中だけに保存します
- 置き場所：GitHub Pages

## できること

- 見た映画の記録（10点満点・0.5点刻み、コメント、見た日、通し番号）
- 見たい映画のリスト（Netflix・Prime Video・U-NEXT を開くボタン付き）
- AI で作品情報を探す、配信状況をウェブ検索で調べる
- AI コマンド：今夜の1本／おすすめ6本／見落とし名作／似ている映画／もう一度見る／見たいガチャ／好み診断／今年の振り返り／AIに聞く
- 1年前の今日に見た映画の表示
- Netflix の視聴履歴（CSV）の取り込み、記録の書き出し（JSON）

## セットアップ（最初に1回だけ）

### 1. Supabase（記録の保存先）を作る

1. https://supabase.com で無料アカウントを作り、「New project」でプロジェクトを作る（地域は Tokyo がおすすめ）
2. 左の「SQL Editor」を開き、このリポジトリの `supabase/schema.sql` の中身を全部貼り付けて「Run」
3. 左の「Authentication」→「Users」→「Add user」→「Create new user」
   - 自分のメールアドレスとパスワードを入れ、「Auto Confirm User」にチェックを入れて作成
4. 「Authentication」→「Sign In / Providers」で「Allow new users to sign up」をオフにする（自分以外がアカウントを作れないようにする）
5. 「Project Settings」→「API」（または「Data API」と「API Keys」）で、次の2つをコピーする
   - Project URL（`https://xxxx.supabase.co`）
   - anon public キー（`eyJ...` で始まる長い文字列）

### 2. config.js に値を入れる

`config.js` の `SUPABASE_URL` と `SUPABASE_ANON_KEY` に、上の2つを入れます。
anon キーは公開してよい鍵です。記録は Supabase の行レベルセキュリティで、ログインした本人しか読み書きできません。

### 3. Claude の API キーを作る

1. https://platform.claude.com （Claude Console）にログインし、「API Keys」でキーを作る
2. 「Billing」でクレジットを入れる。「Limits」で月の上限額を決めておくと安心です
3. 「AI でウェブ検索」を使うため、組織の設定でウェブ検索がオンになっているか確かめる

AI の料金の目安：おすすめ1回で数円〜10円ほど、配信のウェブ検索1回で数円〜十数円ほど。
アプリのメニューに、今月この端末で使った額の目安が出ます。

### 4. iPhone のホーム画面に追加する

1. iPhone の Safari でアプリの URL を開く
2. 画面下の「…」→「共有」→ 一覧を下にスクロールして「ホーム画面に追加」→「追加」
3. ホーム画面のアイコンから開き、Supabase で作ったメールアドレスとパスワードでログイン
4. 右上のメニュー（≡）で Claude の API キーを貼り付けて「確かめて保存」

## お試しモード

URL の最後に `?demo` を付けると、Supabase なしで動きます（記録はその端末の中だけに保存）。

## ファイル

| ファイル | 中身 |
|---|---|
| `index.html` | 画面の骨組み |
| `css/app.css` | 見た目 |
| `js/app.js` | 画面の動き・AI コマンド |
| `js/ai.js` | Claude API の呼び出し |
| `js/db.js` | Supabase とお試しモードの保存 |
| `js/util.js` | 共通の道具 |
| `config.js` | Supabase の接続先 |
| `supabase/schema.sql` | Supabase のテーブルと権限 |
| `sw.js` | オフラインでも画面を開けるようにする仕組み |
| `vendor/` | Anthropic SDK 1.8.0・supabase-js 2.119.0 をブラウザ用にまとめたもの |

# Resolve自動配置ツール 仕様書

## 目的
動画フォルダ内の「台本・ナレーション音声・素材」から、台本のシーン順に素材を配置したタイムラインを
DaVinci Resolve Studio上に自動生成する。人間は最終確認だけを行う。テロップは本ツールの対象外。

## 環境
- Windows / NVIDIA GPU あり
- DaVinci Resolve Studio 21.0.3（Resolveの自動アップデートはしない）
- Python 3.13 64bit（python.org版）。当初は3.11の予定だったが、Resolve 21.0.3 の fusionscript.dll は 3.13 向けで、3.11 では読み込めない（アクセス違反／初期化失敗）ことを実機で確認したため変更
- ffmpeg
- 文字起こし・アライメント：stable-ts（Whisper large-v3、CUDA）

## 使い方（完成形）
```
python autoedit.py "D:\動画\動画_AI副業の始め方"
```
Resolveを起動し、プロジェクトを開いた状態で実行する。

## 入力フォルダ構成
```
動画_xxx/
  script.md
  audio/narration.wav   （mp3/m4aも可。audio内の音声ファイルは1本のみ）
  media/
    S01_opening.mp4
    S02_graph.png
    S03a_screen.mp4
    S03b_result.png
  output/               （ツールが生成）
```

## 素材ファイル命名ルール
- `S{2桁番号}_{自由記述}.{拡張子}` … そのシーンの素材が1つ
- `S{2桁番号}{a,b,c...}_{自由記述}.{拡張子}` … 1シーンに複数素材
- 動画：mp4, mov / 静止画：png, jpg, jpeg
- 同じシーン番号で「サフィックスなし」と「a,b…付き」が混在したらエラー

## 台本書式（script.md）
```
## S01
こんにちは、ヒロキです。今日はAI副業の始め方を話します。

## S02
まず結論から言うと、最初の3ヶ月は収益ゼロを覚悟してください。

## S03
[a] 実際の画面を見てください。ここで設定を開きます。
[b] すると、このように結果が表示されます。
```
- `## Sxx` がシーン見出し。見出し以下の本文がナレーション原稿
- 素材が複数あるシーンでは、行頭の `[a]` `[b]` … が素材の切り替え位置（その文から次のマーカーまでが対象）
- `#` で始まる見出し以外の行、空行以外はすべて読み上げ原稿として扱う
- `//` で始まる行はコメント（アライメントに使わない）

## 処理の流れ
1. **台本解析**：シーン・サブセクション（a,b…）ごとに原稿テキストを分割
2. **素材照合**：各セクションに対応する素材ファイルを特定
3. **強制アライメント**：stable-ts の `model.align(音声, 台本全文, language="ja")` で単語単位の時刻を取得し、各セクションの開始・終了時刻を算出
   - セクション開始＝そのセクション最初の単語の開始時刻（最初のセクションは0秒）
   - セクション終了＝次のセクションの開始時刻（最後のセクションは音声の終端）
   - 無音部分は直前のセクションに含める（映像に隙間を作らない）
   - 30fpsのフレーム数に丸める。丸め誤差で隙間・重なりが出ないよう、終了フレーム＝次の開始フレームとする
4. **配置表生成**：`output/plan.json`
5. **尺調整**
   - 動画がセクションより長い：素材の先頭から使い、セクション尺で切る
   - 動画がセクションより短い：動画の直後に「最終フレームの静止画」を置いて埋める。静止画は ffmpeg で最終フレームを `media/_freeze/` にPNG出力して使う
   - 静止画：セクション尺そのまま
6. **Resolveへ配置**（Python Scripting API）
   - 現在開いているプロジェクトに新規タイムラインを作成。名前は `{フォルダ名}_{YYYYMMDD_HHMM}`。既存タイムラインは変更しない
   - タイムライン設定：1080×1920、30fps
   - 解像度が違う素材は「縦を基準に収める（fit）」をデフォルトとし、設定で fill（切り抜き）に切替可能にする
   - メディアプールにフォルダ名のビンを作り、素材とナレーションをインポート
   - V1：映像素材（静止画含む）を plan.json どおりに `AppendToTimeline`（recordFrame・trackIndex指定）で配置
   - A1：ナレーションを0フレームから全長で配置
   - 動画素材に付随する音声は配置しない（映像のみ）
   - 各シーン先頭にマーカーを付ける（名前＝シーン番号、メモ＝原稿の冒頭20文字）
7. **レポート出力**：`output/report.md`

## チェック（report.md に出力。エラーがあれば配置前に停止）
エラー（停止）：
- 台本にあるのに素材がないシーン／マーカー
- 素材はあるのに台本にないシーン／マーカー
- 命名ルール違反、音声ファイルが0本または2本以上

警告（配置は実行）：
- アライメント信頼度の低い区間（台本と実際の読み上げが違う可能性）
- 尺が1秒未満のセクション
- 静止フレームで埋めた尺が2秒以上のセクション（素材不足の可能性）

レポートにはシーンごとの表（シーン番号／開始時刻／尺／素材名／警告）を載せる。

## 設定（config.json）
- `fps`: 30 / `width`: 1080 / `height`: 1920
- `sizing`: "fit" または "fill"
- `whisper_model`: "large-v3"

## 実装の進め方（Claude Codeへ）
各フェーズを完了・動作確認してから次へ進むこと。
- フェーズ0：環境構築（Python 3.13、ffmpeg、CUDA版PyTorch、stable-ts）と、Resolve APIへの接続テスト（プロジェクト名を取得して表示）
  - Resolve側：環境設定 → システム → 一般 → 「外部スクリプトに使用」を「ローカル」
  - 環境変数：`RESOLVE_SCRIPT_API`、`RESOLVE_SCRIPT_LIB`、`PYTHONPATH` を Resolve の Developer\Scripting の README に従って設定
- フェーズ1：台本解析・素材照合・エラーチェック（Resolve・音声処理なしで単体テスト可能にする）
- フェーズ2：強制アライメントと plan.json 生成
- フェーズ3：尺調整（静止フレーム生成）
- フェーズ4：Resolveへの配置
- フェーズ5：テスト素材（1分・3〜4シーン、複数素材シーン1つを含む）で通し実行

## 対象外（将来拡張）
- テロップ、BGM、効果音、トランジション、エフェクト

## 進捗
- フェーズ0：**完了**（`setup.ps1`、`tools/check_env.py`、`tools/resolve_test.py`、`resolve_connect.py`）。実機で確認済み：Python 3.13.5 / ffmpeg 9.0.2 / torch 2.14.0+cu126 で GPU 計算OK / stable-ts 2.19.1 / Whisper large-v3 を GPU に読み込みOK / Resolve Studio 21.0.3.7 に接続しプロジェクト名取得OK
  - 仮想環境は C:\AutoDavinch\venv（G: が NTFS でなく PyTorch を入れられないため）。実行は `.\run.bat <スクリプト>`
  - PC には Python 3.13 と 3.11 が入っている。`py` の既定は 3.13
  - テスト用プロジェクト「Short-Auto0923」のフレームレートは 24。フェーズ4では 30fps のタイムラインを確実に作れるか（プロジェクト設定の timelineFrameRate を含めて）確認すること
- ユーザーのGPUは GeForce GTX 1070（8GB、sm_61）。PyTorch は cu126 版が必要（cu128 版は sm_61 非対応）。fp16 が遅い世代なので、フェーズ2で Whisper の fp16/fp32 と速度・VRAM を確認すること
- フェーズ1：実装済み（`autoedit.py`、`core/script.py` 台本解析、`core/media.py` 素材・音声の読み取り、`core/checks.py` 照合とチェック、`core/report.py` report.md 出力、`tests/` 単体テスト41件、`samples/動画_サンプル`）。**完了**：Windows 実機で単体テスト41件OK、サンプルフォルダでチェックOK（3シーン/4セクション）、存在しないフォルダ指定でエラー表示を確認
  - 仕様に明記がなく決めたこと：最初のシーン見出しより前の原稿・シーン番号の重複・原稿が空のシーン/マーカー・マーカーが [a] から連番でない・マーカー付きシーンで最初のマーカーより前に原稿がある → エラー。シーン番号が昇順でない → 警告（台本の順に並べる）。`# タイトル` など `## Sxx` 以外の `#` 行は無視。`## S1` `# S01` など見出しのつもりで書式が違うものはエラー
  - 素材：拡張子の大文字小文字は区別しない。media/ のサブフォルダ（_freeze など）と Thumbs.db・desktop.ini・ドットファイルは無視。同じシーン/マーカーに素材が2つ以上 → エラー
  - script.md は UTF-8（BOMあり/なし）。Shift_JIS なら読んだうえで警告
  - 台本か素材の読み取りでエラーがあれば、照合（素材の過不足チェック）は行わない
- フェーズ2：**実音声で動作確認済み**（`core/align.py` アライメントとセクション時刻、`core/plan.py` フレーム化と plan.json、`core/ffmpeg.py` ffprobe、`core/config.py`、単体テスト追加で計66件）。ユーザーの希望で音声なしで先に作成。開発環境からは Whisper モデルも音声合成も取得できず、stable-ts の実行は未確認。Windows 実機で単体テスト66件OK
  - 単語→セクションの対応付け：台本（空白除去・小文字化）と単語列の文字を difflib で対応付け、セクション先頭文字を含む単語の start を開始時刻にする。多少文字が違っても追える。一致度90%未満は警告
  - 信頼度：セクション内の単語の probability の平均。config.json の `low_confidence`（既定0.5）未満で警告。閾値は実音声で要調整
  - stable-ts 2.19.1 の align は fp16 オプションを持たず、モデルの精度（fp32）で計算する。GTX 1070 でも fp16 の遅さは問題にならない
  - 最後のセクションの終了フレーム＝音声長×fps の切り上げ。1本目の開始は常に0フレーム
- フェーズ3：実装済み（`core/fit.py`、`core/ffmpeg.py` に probe_video・extract_last_frame を追加、単体テスト計78件）。開発環境で ffmpeg を使い、テスト動画での最終フレーム書き出し・尺調整・autoedit の通し（Whisper だけ偽物に差し替え）まで確認済み。**完了**：Windows 実機で単体テスト78件OK
  - plan.json の各セクションに `clips`（type: video/freeze/image、record_frame、frames。video は source_in_sec / source_out_sec）と `freeze_frames` を追加。video のセクションは media に duration_sec・fps・width・height も入る
  - 動画の使えるフレーム数＝動画の長さ×タイムラインfps の切り捨て
  - 最終フレームの PNG は毎回書き出す（コピーで差し替えた動画は更新日時が古いままのことがあるため、日時での判定はしない）。ファイル名は `<動画名>_last_<内容のSHA1先頭8桁>.png`。内容が変われば別名にする（Resolve は同じパスの取り込み済み画像を使い続けるうえ、メディアプールから消すと既存タイムラインからも消えるため）。足りている動画の分は作らない
  - アライメント（フェーズ2）でエラーがあれば尺調整は行わない
- フェーズ4：**実機で配置成功**（`core/resolve_place.py`、`autoedit.py` に `--no-resolve` `--from-plan` `--fake-align`、`tools/make_sample.py` テスト素材の生成、単体テスト計92件。Resolve の API をまねた偽物でのテストのみ）
  - 実機で確かめること：タイムライン単位の SetSetting で30fps・1080×1920・timelineInputResMismatchBehavior が効くか／AppendToTimeline の endFrame が含む・含まないどちらか（最初のクリップの長さで自動判定する作り）／AddMarker の frameId がタイムライン先頭からの相対か（読み戻して違えば警告）／モノラルのナレーションを A1 に置けるか（置けなければモノラルトラックを足して警告）
  - タイムライン単位で30fpsにできないとき：プロジェクトにほかのタイムラインがなければプロジェクトのフレームレートを変えて作り直す。あればエラー（既存タイムラインは変えない）
  - 素材は1ファイルずつ ImportMedia（まとめると連番画像がシーケンスにされるため）。ビン内に同じファイルパスのクリップがあれば使い回す
  - 置いたクリップの GetStart・GetDuration を plan と照合し、1フレームを超えてずれたらエラーで止める
  - `--fake-align`：Whisper を使わず原稿の文字数比で時間を割り振る。plan.json に `fake_align: true`。録音なしで配置を試すため
  - 実機1回目（Short-Auto0923、プロジェクト24fps、--fake-align のテスト素材）：ビン作成・取り込み・30fps のタイムライン作成・S01（動画）の配置はOK。S02（静止画）が予定135フレームに対し150フレームで置かれて停止。静止画は取り込み時のプロジェクトfps（24）と既定の長さ（5秒）を持ち、30fps 換算の endFrame を24fps として読まれ、5秒に切られたと判断
  - 実機2回目：静止画の MediaPoolItem は FPS 24・Frames 1。endFrame を24fps換算（108）で渡しても150フレーム（既定の5秒）で置かれた → **Resolve 21 は静止画の AppendToTimeline で endFrame を無視し、既定の静止画の長さで置く**と判断
  - 対策：フェーズ3で静止画（素材の画像・最終フレームの PNG）を、必要な尺だけ続く動画（H.264 CRF12・30fps・BT.709・4:2:0、偶数サイズ、長辺3840以内）に ffmpeg で変換し、動画として置く（動画は endFrame どおりに置けることを実機で確認済み）。素材の画像は media/_stills/<名前>_<内容ハッシュ>_<N>f.mp4、最終フレームは media/_freeze/<PNG名>_<N>f.mp4。同じ画像・同じ長さなら使い回す。clip の `image` に元の画像、`path` に置く動画
  - 読めない画像に ffmpeg の -loop 1 を使うと終わらないため、先に ffprobe で画像を確かめる。ffmpeg/ffprobe の呼び出しには10分のタイムアウト
  - 実機3回目：**成功**。タイムライン「動画_生成テスト_20260923_2357」を作成し、V1 に5クリップ（動画・静止画の動画・最終フレームの動画）が隙間なく並び、A1 にナレーション（0〜15秒）、マーカー3か所。警告なし＝30fps・1080×1920・fit の設定とマーカー位置（先頭からの相対フレーム）を読み戻して一致。endFrame は「含まない」側で判定された
  - 残り：本物の読み上げ音声でのフェーズ2（Whisper）の確認と、フェーズ5の通し実行
- フェーズ5：**通し実行に成功**（再生しての切り替わり位置の目視確認はユーザー待ち）
  - フォルダ `G:\@ゼロからAI副業チャンネル\Auto-project`。台本は `samples/phase5_script.md`（4シーン・5セクション、S03 は [a][b]）、素材は `tools/make_sample.py --script ... --no-audio` の仮素材、ナレーションは ElevenLabs で作った mp3（50.6秒）
  - Whisper large-v3 の読み込み＋アライメントで101秒（Align 部分は70秒、1.39秒/音声1秒、GTX 1070）。信頼度・一致度の警告なし
  - 結果：S01 0.00〜10.73秒 / S02 10.73〜23.10 / S03[a] 23.10〜33.37（2秒の動画＋静止8.27秒で警告）/ S03[b] 33.37〜40.97 / S04 40.97〜50.67。各セクションの文字数（59/58/50/39/59字）とおおむね比例しており妥当
  - Resolve にタイムライン「Auto-project_20260924_0030」を作成、V1 に6クリップ、A1 にナレーション、マーカー4か所。警告なし
  - 補足：ElevenLabs のファイル名には空白・カンマ・ハイフンが入るが問題なく処理できた。audio を差し替える前に作った plan.json を使うと「ナレーションがありません」で止まる（正しい動作）
- 利用者向け：`取扱説明書.md`（素材の置き場所・台本の書き方・実行方法・エラー対処）と、動画フォルダをドラッグ＆ドロップして実行する `自動編集.bat`（UTF-8・chcp 65001、run.bat 経由で autoedit.py を呼ぶ。実機未確認）
- アプリ（ユーザーの要望で追加）：`app.py`（tkinter の画面）と `アプリ起動.bat`。台本の入力・ナレーション・BGM・シーンごとの素材を選び「スタート」で、`core/assemble.py` が動画フォルダを作って素材を `S01_元の名前` でコピー → `autoedit.py --launch-resolve --project <名前>` を別プロセスで実行し、出力を画面に流す。入力内容は `app_settings.json`（git 管理外）に保存。開発環境では xvfb で画面表示と、--fake-align --no-resolve での通し（環境変数 AUTOEDIT_APP_ARGS）を確認済み。Windows・Resolve 実機は未確認
  - `resolve_connect.ensure_resolve`：接続できなければ Resolve.exe を起動し、最大240秒つながるまで待つ。`open_project`：指定名のプロジェクトを開く（なければ作る）。今開いているのが別の名前付きプロジェクトなら SaveProject してから切り替える。空欄なら今のプロジェクト
  - **BGM（仕様の「対象外」から一部追加）**：`bgm/` フォルダに0〜1本（2本以上はエラー）。ナレーションの次のオーディオトラック（通常 A2）に0フレームから、ナレーションの終わりまで（BGM が短ければその長さ、繰り返しなし、警告）。音量調整はしない。置けなくても警告にとどめる。実機未確認
- 起動とアイコン：`assets/app.ico`（256〜16px）・`app.png`。app.py はウィンドウに iconbitmap、AppUserModelID を設定してタスクバーにも出す。`ショートカット作成.bat`（`tools/make_shortcut.ps1`）が run.bat から python.exe の場所を読み、pythonw.exe で app.py を開く「Resolve自動配置.lnk」をデスクトップとリポジトリに作る（.bat にはアイコンを付けられないため）。`アプリ起動.bat` も pythonw.exe で起動（なければ従来どおり）。pythonw 起動時も autoedit.py は python.exe で動かす。実機未確認
- **絵コンテ形式・テロップ・効果音（ユーザーの要望で追加。仕様の「対象外」から一部実装）**。開発環境では単体テスト（計133件）と --fake-align --no-resolve の通しで確認。Resolve 実機は未確認
  - 絵コンテの命名：動画 M01・M03_1（＝[a]）、テロップ S01、BGM1、効果音 K01。`samples/絵コンテ_iPhone/`（絵コンテ_修正版.png、台本.txt）
  - 素材名：`S01_〜` に加えて `M01.mp4` `M01_説明.mp4` `M03_1.mp4` `M03_1_説明.png` も可（`core/media.parse_media_name`）。台本のマーカーは `[1]` `[2]` も可（[a] [b] と同じ）
  - 台本の指示行（読み上げない）：`テロップ：文字`（1行＝画面の1行、はみ出せば折り返し）、`効果音：K01` / `効果音：K01 +1.5`（頭から秒ずらす）。シーン見出しの直後（最初のマーカーより前）ならシーン全体、マーカーの後ならそのセクションが対象
  - 効果音ファイルは `se/K01_〜.wav|mp3|m4a`。台本にあってファイルがない → エラー、ファイルがあって台本で使わない → 警告
  - テロップ（`core/telop.py`）：Pillow でタイムラインと同じ大きさの透明 PNG（白文字・黒縁、既定は上から25%の位置）を作り、ProRes 4444（alpha 8bit、qscale 9、約3MB/秒）の mov にして V2 に置く（静止画は endFrame を無視されるため）。重なるテロップは V3 以降。`media/_telop/<場所>_<内容ハッシュ>.png` と `_<N>f.mov`、同じなら使い回す。取り込んだクリップに SetClipProperty("Alpha mode", "Straight") を試し、だめなら警告。見た目は config.json の telop_*。Pillow は requirements.txt に追加（既存環境は `run.bat -m pip install pillow`）
  - 効果音：BGM の次のオーディオトラック（BGM なしなら A2）に、ファイルの長さのまま置く。重なるものは次のトラック。ナレーションの終わりより後に始まるものは置かずに警告
  - テロップ・効果音の配置の失敗は警告にとどめる。report.md にテロップ・効果音の表
  - アプリ：④ の表に台本の効果音（K01 …）の行が出る。「まとめて追加」は M01・M03_1・K01・S01_ の名前で振り分け、残りは音声→効果音、動画・画像→シーンの順。コピー時、元の名前がすでに「S01_」「K01_」で始まっていれば頭に付け足さない
  - 実機で確かめること：ProRes 4444 の透明が効くか（アルファモード）、テロップが V2 に endFrame どおりの長さで置けるか、効果音を A3 以降に置けるか、Meiryo Bold での見た目
- **絵コンテ画像 → 台本（ユーザーの要望で追加）**：`core/storyboard.py`。アプリ ② の「絵コンテ画像から作る…」で PNG/JPG/WEBP（複数可、名前順）を選ぶと、Claude API（claude-opus-5、adaptive thinking、構造化出力で {script, corrections}、server-side fallbacks "default"）で台本テキストに変換し、② に入れて「直した・推測した箇所」を表示。画像は長辺2400px・4.5MB以内に縮小して送る。API キーは環境変数 ANTHROPIC_API_KEY かアプリで入力（app_settings.json に保存、git 管理外）。requirements.txt に anthropic を追加。単体テストは偽のクライアントのみ（実 API は未確認）
- **図入りの取扱説明書**：`取扱説明書.pptx`（16枚）。`tools/manual/make_manual.js`（pptxgenjs）と `tools/manual/shots/`（xvfb で撮ったアプリ画面など）から作る
- **消さない・上書きしない（ユーザーの要望）**：以前は同じ動画名で再実行すると media/ などの中身を入れ替えていたため、前に作ったタイムラインの素材が消えていた。`core/assemble.py` は実行ごとに `保存先/動画名/YYYYMMDD_HHMMSS/`（同時刻なら _2 …）を新しく作ってコピーし、前のフォルダには触らない。アプリは `autoedit.py --title 動画名` で実行し、plan の name＝動画名（ビン・タイムライン名）、run＝フォルダ名。メディアプールは「動画名」ビンの中に run ごとのビン。autoedit をフォルダに直接使う場合も、前回の output/ の plan.json・report.md・alignment.json は `output/過去/<日付_時刻>/` へ移してから作る
- **テロップを Resolve の Text+ に（ユーザーの要望）**：config.json の `telop_mode`（既定 "text"）。メディアプールのひな形（`telop_template`、既定「テロップ」。ユーザーが Text+ を整えてメディアプールへドラッグして作る。全ビンから名前で探す）を AppendToTimeline で V2 以降に置き（startFrame/endFrame、mediaType 1 → だめなら mediaType なし）、`GetFusionCompByIndex(1).GetToolList(False, "TextPlus")` の StyledText に文字（行は \n）を入れる。ひな形より長く置けない場合は続けて置き足し警告。ひな形がなければテロップを置かず警告のみ。"video" は以前の透明動画方式。単体テストは偽物のみで、**実機未確認**（Text+ のひな形が endFrame どおりの長さで置けるか、StyledText を書き換えられるか）
  - 実機（2026-09-27）：実行ごとのフォルダ・ビン（test/20260927_122625）は期待どおり。ユーザーはひな形を「telop」という名前で作っていたため見つからずテロップなし → ひな形は config の名前・「テロップ」・「telop」のどれでも（大文字小文字・前後空白を無視）探すよう変更。普通の「テキスト」タイトルは API で文字を入れる手段がないため Text+ を使う（ユーザーに説明済み）
  - 実機（2026-09-27 2回目）：「telop」のひな形で V2 に Text+ が8つ、文字入りで並んだ（Text+ 方式は動作）。ただし長い文字が1行のまま画面からはみ出した → Text+ は折り返さないため、`core/telop.wrap_units` で改行を入れる（全角1・半角0.55で幅を見積もり、句読点・空白の後を優先、行頭禁則）。1行の文字数＝floor(0.9 / ひな形の Text+ の Size)（Size は画面幅に対する割合、既定0.08 → 11文字）。config の `telop_line_chars`（0＝自動）で指定も可
- **ナレーションなしでも動く（ユーザーの要望：動画にナレーションが入っている場合）**：audio/ が空・なしはエラーでなく警告（2本以上はエラーのまま）。アライメントはせず、`autoedit.media_timings` で動画はその長さ（floor(秒×fps)）、画像は config の `still_seconds`（既定3秒）でシーンを順に並べる。plan の audio は null、`no_narration: true`。配置では A1 のナレーションを置かず、動画クリップ（type video）の音声を同じ範囲で A1 に置く（mediaType 2。置けなければ1回だけ警告）。BGM は A2、効果音はその次。アプリはナレーション欄を「なくてもよい」にし、「外す」ボタンを付けた
  - 実機（2026-09-27 3回目、ナレーションあり）：タイムライン「test_20260927_1434」。V1 に8シーン、V2 に Text+ のテロップ8つ（自動改行で複数行になり、画面内に収まる）、A1 ナレーション、A2 BGM、実行ごとのビンも正常。ユーザー評価「あとは自分で調整して仕上げるレベル」。ナレーションなしの実機確認はまだ
- **テロップの黒い下地（ユーザーの要望。付ける／付けないを選べる）**：アプリ ⑤ のチェック「テロップに黒い下地を付ける」（app_settings に保存）→ `autoedit.py --telop-bg on|off`（省略時は config の `telop_background`、既定 false）。メディアプールに下地付きのひな形（「テロップ下地」「telop_bg」など）があればそれを使い、なければ普通のひな形を置いたあと Text+ のシェーディング要素8を SetInput で Enabled8=1・ElementShape8=2（Border Fill）・Level8=1（行ごと）・黒・Opacity8=`telop_bg_opacity`・Extend・Priority8=-1 にする。読み戻して効かなければ警告1回。**実機未確認**（入力名・値の意味、下地が文字の後ろに描かれるか）
- **画像のゆっくりズーム（ユーザーの要望。新チャンネル「人生の断面図」の長尺向け）**：config.json の `still_motion`（"none" 既定／"zoom_in"／"zoom_out"／"alternate"＝寄る・引くを交互）と `still_zoom`（既定1.08）、`autoedit.py --motion`、アプリ ⑤ のチェック「画像をゆっくりズームさせる」（app_settings の zoom、オンで alternate）。フェーズ3で素材の画像を動画にするとき、ffmpeg の zoompan で中心へ寄る／引く（画像を2倍に拡大してから計算してガタつきを抑える。長辺2160以内・偶数）。最終フレームの静止画には付けない。ファイル名に `_zin108` などを付けて使い回す。開発環境で単体テスト（計162件）と --fake-align --no-resolve の通しを確認（1枚あたり約4.5秒）。Resolve 実機は未確認
- **新チャンネルのプロデュース資料**：`channel_produce/`（夜ふかし解剖室の TTP 分析と法則1〜21、チャンネル設計「人生の断面図」、再生数データ、ショート台本、長尺台本第1弾、アイコン・バナーと make_brand.py）
- **ショート最初の5本（`channel_produce/shorts/`）**：年収・世代・IQ・AIの使い方・会社の大きさ。各フォルダに script.md（テロップ・効果音の指示入り）、media/（S01・S02 は Pillow で描いた動く mp4、ほかは設計図風の画像）、se/（ffmpeg で合成した効果音 K01・K02）、audio/（ナレーションはユーザーが入れる）、確認用のプレビュー mp4。素材は `make_short01.py`・`make_shorts_2to5.py`（部品は `blueprint.py`、音は `sfx.py`）で作り直せる。開発環境で autoedit の --fake-align --no-resolve --motion alternate に通し、5本とも11セクション・テロップ9・効果音5を確認。実機・本物のナレーションは未確認
- **長尺第8弾「同じ転職の誘い」（`channel_produce/long/08_同じ転職の誘い/`、2026-12-22）**：全場面を模型の写真（TapNow nano-banana-2.1）＋Seedance 10本で作る形。部品 `long/photo_render.py`、場面の定義 `long/make_long08.py`（`--sheet` で確認一覧、場面名を渡すと一部だけ書き出し）、サムネ `make_long08_thumb.py`。pykakasi が必要。Fable 81→86点、Astra 86→90点（指摘を直して v3）。作り方と教訓はスキルの references/Seedance制作と確認の型.md 6章。動画と動く素材（mp4）は git に入れず共有フォルダ `1224_同じ転職の誘い/`
- **長尺第10〜14弾（`channel_produce/long/10_同じ家賃と家`〜`14_同じ毎日30分`、2026-12-27）**：12/28〜1/1 の 19:15 に1日1本（公開順は 12→11→10→13→14）。共通の部品 `long/long_parts.py`、場面の定義 `make_long10.py`〜`make_long14.py`（`--sheet` で確認一覧、場面名で部分書き出し）、サムネ `make_long10_14_thumb.py`、説明欄 `make_long10_14_posts.py`、録り直しの切り分け `shorts/split_keys.py`。作り方と点数はスキルの references/Seedance制作と確認の型.md 7章。動画と動く素材（mp4）は git に入れず共有フォルダ `1228-0101_長尺5本/`
- **長尺第15弾「元の会社に戻った男」（`channel_produce/long/15_元の会社に戻った男/`、2026-12-30）**：2027/1/10 19:15 公開分。`make_long15.py`（`--props`・`--sheet`）。冒頭30秒を1つの場面・1人・1つの選択にするのが今回だけの試し。声は George（ElevenLabs のコネクタ、eleven_v3）で、動画（9分24秒）・説明欄まで完成。Fable 84点→Astra 82→91点。予約済み（oCYNkhRVMJM）。動く素材は共有フォルダ `0110_元の会社に戻った男/`
- **長尺第16〜18弾（`channel_produce/long/16_年下の上司`・`17_転勤を受けた男`・`18_役職を外れた55歳`、2026-12-30）**：2027/1/17・1/24・1/31 19:15 公開分。`make_long16.py`〜`make_long18.py`（`--sheet`、場面名で部分書き出し）、サムネ `make_long16_thumb.py`、読み `tts_long16to18.py`。声は George。作り方はスキルの references/Seedance制作と確認の型.md 11章。動画と動く素材（mp4）は git に入れず共有フォルダ `0117-0131_長尺3本/`
- **2027年2月分の台本と声（長尺第19〜22弾 `channel_produce/long/19_課長を降りた男`〜`22_給料が上がらない会社`、ショート No.62〜89 `channel_produce/shorts/62_`〜`89_`、2026-12-31）**：台本と George の声（narr/）だけ。絵・動画・予約はまだ。読みは `long/tts_long19to22.py`・`shorts/tts_kana_feb.py`、切り分けは `shorts/split_feb.py`。共有フォルダ `0201-0228_2月分/`。作り方はスキルの references/Seedance制作と確認の型.md 12章
- **スキル「人生の断面図」（`.claude/skills/jinsei-danmen/`）を常に最新にする（ユーザーの指示）**：新チャンネルについて分析した結果やユーザーのフィードバックで、次からも使うべきこと（法則・当たる／外れるテーマ・投稿後の実測・ユーザーの好みや決定・使った研究・道具の変更）が分かったら、聞かれるのを待たずにその会話のうちにスキルを更新する。決まりごとは SKILL.md、データや詳しい根拠は references/。更新後は `python tools/make_skill_zip.py` で `channel_produce/jinsei-danmen_skill.zip` を作り直してコミット・push し、返事の最後に「スキルを更新しました：〇〇」と伝える（claude.ai 側は zip の再アップロードが必要）

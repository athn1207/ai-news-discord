# AIニュースをDiscordに自動投稿する

毎日、AI関連のニュースを3件（GitHub / Reddit / RSS）取得し、Discordに自動投稿するPythonスクリプトです。

---

## 1. 実行手順

### 1-1. Pythonの準備

- **Python 3.8 以上**がインストールされていることを確認してください（**3.13.9 など、3.13系でも問題なく動作します**）。
- コマンドプロンプトまたはPowerShellで次を実行：

  ```bash
  python --version
  ```

  `Python 3.13.9` のように表示されていればOKです。そのまま次の手順に進んでください。

### 1-2. フォルダに移動

  ```bash
  cd "c:\Users\akiko\OneDrive\ドキュメント\AIエンジニア\第５章\5-2オリジナルツール②"
  ```

### 1-3. 仮想環境の作成（推奨）

  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```

  **PowerShell で「スクリプトの実行が無効」と出る場合**（よくある場合）は、次のどちらかで対処できます。

  - **方法A（おすすめ）**：いったん **コマンドプロンプト（cmd）** を開き、同じフォルダに移動してから次を実行する。
    ```bash
    venv\Scripts\activate.bat
    ```
  - **方法B**：PowerShell の実行ポリシーを変更する（1回だけ）。PowerShell を**管理者でなく**開いた状態で次を実行。
    ```powershell
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
    ```
    その後、もう一度 `venv\Scripts\activate` を実行する。

### 1-4. パッケージのインストール

  ```bash
  pip install -r requirements.txt
  ```

### 1-5. 環境変数の設定

同じフォルダに **`.env`** という名前のファイルを作成し、次のように書きます。

- **Discord Webhook URL（必須）**

  ```
  DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxxxx/yyyyy
  ```

- **Reddit を使う場合（任意）**  
  Redditの1件を取得したいときだけ設定します。未設定の場合はRedditはスキップされます。

  ```
  REDDIT_CLIENT_ID=あなたのclient_id
  REDDIT_CLIENT_SECRET=あなたのclient_secret
  REDDIT_USER_AGENT=AI News Bot by u/your_username
  ```

※Webhookの取得方法は「2. Discord Webhook作成手順」、Redditの取得方法は「3. Reddit API（任意）の準備」を参照してください。

### 1-6. スクリプトの実行

  ```bash
  python ai_news_to_discord.py
  ```

- 成功すると、Discordのチャンネルに3件（GitHub 1件・Reddit 1件・RSS 1件）が投稿されます。
- Redditの設定をしていない場合は、GitHub 1件 + RSS 1件の計2件が投稿されます。

---

## 2. Discord Webhook作成手順

1. **Discordでチャンネルを用意する**  
   投稿先にしたい「サーバー」と、その中の「テキストチャンネル」を決めます。まだない場合は次のように作成します。

   - **サーバーがまだない場合**
     - Discord を開き、左端のサーバー一覧の下にある **「＋」** をクリックします。
     - 「**自分で作成**」を選び、「**勉強用**」や「**コミュニティ**」などから用途を選びます（どれでもOKです）。
     - サーバー名（例：マイサーバー）を入力して「**作成**」を押すと、サーバーが1つできます。
   - **チャンネルを新しく作る場合**
     - 左側のサーバー一覧で、投稿先にしたいサーバーをクリックして選びます。
     - サーバー名の下にある「**テキストチャンネル**」の右側の **「＋」** をクリックします。
     - チャンネル名を入力します（例：`ai-news` や `aiニュース`）。英数字だけの名前が分かりやすいです。
     - 「**チャンネルを作成**」をクリックすると、新しいチャンネルが一覧に表示されます。
   - **すでにあるチャンネルを使う場合**
     - 左側のチャンネル一覧から、投稿先にしたいテキストチャンネルをクリックして開いておきます。

2. **チャンネル設定を開く**  
   そのチャンネル名の横の歯車アイコン（チャンネル設定）をクリックします。

3. **連携サービス → Webhook**  
   左メニューで「**連携サービス**」を選び、「**Webhook**」をクリックします。

4. **Webhookを作成**  
   「**新しいWebhook**」または「**Webhookの作成**」をクリックします。

5. **Webhook URLをコピー**  
   - 表示された「**Webhook URL**」をコピーします。  
   - 形式は `https://discord.com/api/webhooks/数字/英数字` のようになっています。  
   - このURLを `.env` の `DISCORD_WEBHOOK_URL=` の右にそのまま貼り付けます。

6. **保存**  
   Webhookの名前（例：AI News Bot）を付けて「変更を保存」します。

**注意**

- Webhook URLは**他人に知られないように**してください。知られると誰でもそのチャンネルに投稿できてしまいます。
- `.env` はGitにコミットしないようにしてください（`.gitignore` に `.env` を追加することを推奨）。

---

## 3. Reddit API（任意）の準備

Redditの1件を取得する場合だけ、以下を行います。**無料**で利用できます。

1. **Redditにログイン**した状態で、次のページを開きます。  
   https://www.reddit.com/prefs/apps

2. **「create another app...」または「create application」** をクリックします。

3. **次のように入力します。**
   - **name**: 任意（例：`ai-news-bot`）
   - **App type**: 「**script**」を選択
   - **description**: 空でOK
   - **about url**: 空でOK
   - **redirect uri**: `http://localhost:8080` と入力（読み取り専用なので実際には使いません）

4. **「create app」** をクリックして作成します。  
   ※ この画面には client_id はまだ表示されていません。表示されるのは作成後の画面です。

5. **作成後、アプリ一覧の画面に戻ります。** 作成したアプリ（例：ai-news-bot）のブロックが表示されます。
   - アプリ名（または「personal use script」）の**下**にある短い英数字の文字列 → これが **client_id**（例：`abc123XYZ`）
   - 同じブロック内の **「secret」** と書いてあるところ → これが **client_secret**

6. **`.env` に追記します。**

   ```
   REDDIT_CLIENT_ID=ここにclient_id
   REDDIT_CLIENT_SECRET=ここにclient_secret
   REDDIT_USER_AGENT=AI News Bot by u/あなたのRedditユーザー名
   ```

   `REDDIT_USER_AGENT` の「あなたのRedditユーザー名」は、Redditのユーザー名に置き換えてください。Redditの推奨では「アプリ名/バージョン by u/ユーザー名」の形式にします。

---

## 4. Windowsタスクスケジューラで毎日自動実行する方法

「毎日1回、決まった時刻にスクリプトを実行したい」場合の手順です。

### 4-1. タスクスケジューラを開く

1. **Windowsキー**を押して「タスク スケジューラ」と入力し、「**タスク スケジューラ**」を開きます。
2. 右側の「**タスクの作成**」をクリックします（「基本的なタスク」ではなく、こちらを使います）。

### 4-2. 全般タブ

1. **名前**: 例）`AIニュースをDiscordに投稿`
2. **説明**: 任意（例：毎日AIニュース3件をDiscordに投稿）
3. 「**最上位の特権で実行する**」は**オフ**のままでOKです。

### 4-3. トリガータブ

1. 「**新規**」をクリック。
2. **タスクの開始**: 「**毎日**」を選びます。
3. **開始**: 実行したい日付と時刻（例：毎日 午前8時）を設定します。
4. **間隔**: 1日。
5. 「**OK**」をクリック。

### 4-4. 操作タブ

1. 「**新規**」をクリック。
2. **プログラム/スクリプト**には、**必ず「venv 内の」python.exe のフルパス**を指定してください。  
   ※ **日本語訳を出すには**、`pip install -r requirements.txt` で入れた deep-translator が使える環境（＝venv）で実行する必要があります。  
   システムの Python を指定すると翻訳がスキップされ、英語のみ投稿されます。
   ```text
   c:\Users\akiko\OneDrive\ドキュメント\AIエンジニア\第５章\5-2オリジナルツール②\venv\Scripts\python.exe
   ```
   仮想環境を使っていない場合（deep-translator を入れている Python）の例:
   ```text
   C:\Users\akiko\AppData\Local\Programs\Python\Python311\python.exe
   ```
   （Pythonのバージョンやインストール場所は環境により異なります。不明な場合は `where python` で確認できます。）

3. **引数の追加（オプション）** に、スクリプトのファイル名を書きます。
   ```text
   ai_news_to_discord.py
   ```
4. **開始** に、スクリプトがあるフォルダのパスを指定します。
   ```text
   c:\Users\akiko\OneDrive\ドキュメント\AIエンジニア\第５章\5-2オリジナルツール②
   ```
5. 「**OK**」をクリック。

### 4-5. 条件・設定の確認

- **条件**タブ: 「コンピューターをAC電源で使用している場合のみ～」は**オフ**にしておくと、ノートPCでもバッテリー時に実行されます（任意）。
- **設定**タブ: 「タスクが失敗した場合の再起動間隔」などはお好みで設定し、「**OK**」でタスクを作成します。

### 4-6. 動作確認

- タスク一覧で作成したタスクを右クリック → 「**実行**」で、手動で1回実行して、Discordに投稿されるか確認してください。
- 問題なければ、設定した時刻に毎日自動で実行されます。

---

## 5. GitHub Actions で実行する（PCがオフでも動く）

**PCの電源を入れていなくても**、GitHub のサーバー上で毎日決まった時刻にスクリプトを実行できます。無料枠で利用可能です。

### 5-1. 必要なもの

- GitHub アカウント
- このプロジェクトを GitHub にプッシュしたリポジトリ（公開でも非公開でも可）

### 5-2. リポジトリに Secrets を登録する

1. GitHub でリポジトリを開く → **Settings** → 左メニュー **Secrets and variables** → **Actions**
2. **New repository secret** をクリックし、次を1つずつ追加する：
   - **Name**: `DISCORD_WEBHOOK_URL`  
     **Secret**: Discord の Webhook URL（`https://discord.com/api/webhooks/...`）
3. Reddit も使う場合は、同様に追加：
   - `REDDIT_CLIENT_ID`
   - `REDDIT_CLIENT_SECRET`
   - `REDDIT_USER_AGENT`（例：`AI News Bot by u/あなたのユーザー名`）

※ `.env` の中身を GitHub には上げず、ここにだけ登録します。

### 5-3. ワークフローファイルを入れてプッシュする

- このフォルダにはすでに **`.github/workflows/ai-news-discord.yml`** が含まれています。
- このフォルダ全体を Git でコミットし、GitHub にプッシュしてください。  
  （`.env` は **コミットしない**でください。`.gitignore` に `.env` を書いておくと安全です。）

### 5-4. 実行時刻

- ワークフローでは **毎日 日本時間 8:00** に実行されるように設定しています（cron: `0 23 * * *` = UTC 23:00 = JST 8:00）。
- 変更したい場合は、`.github/workflows/ai-news-discord.yml` の `cron: "0 23 * * *"` を編集してください（cron は UTC 基準です）。

### 5-5. 動作確認

- リポジトリの **Actions** タブを開く → 「AIニュースをDiscordに投稿」ワークフローを選ぶ → **Run workflow** で手動実行できます。
- 実行ログでエラーがないか、Discord に投稿されたか確認してください。

---

## トラブルシューティング

| 現象 | 確認すること |
|------|----------------|
| `DISCORD_WEBHOOK_URL が設定されていません` | `.env` に `DISCORD_WEBHOOK_URL=https://...` が正しく書かれているか、ファイルがスクリプトと同じフォルダにあるか確認してください。 |
| **タスクスケジューラで実行すると日本語訳が付かない** | タスクの「操作」で、**プログラム/スクリプト**に **venv 内の python.exe**（`…\venv\Scripts\python.exe`）を指定しているか確認してください。システムの Python だと deep-translator が入っておらず、翻訳がスキップされます。また、同じフォルダに `translation_error.log` ができていないか確認し、あれば中身（エラー内容）を参照してください。 |
| Redditがスキップされる | `.env` に `REDDIT_CLIENT_ID` と `REDDIT_CLIENT_SECRET` を設定していますか？ Redditのアプリタイプは「script」になっていますか？ |
| タスクスケジューラで動かない | 「プログラム/スクリプト」「開始」のパスが正しいか、手動で「タスクの実行」をしたときにエラーが出ないか確認してください。ログを残したい場合は、操作で「引数」に `ai_news_to_discord.py > log.txt 2>&1` のようにリダイレクトすることもできます。 |

---

## ファイル一覧

- **ai_news_to_discord.py** … メインのPythonスクリプト
- **requirements.txt** … インストールするパッケージ一覧
- **.env** … 環境変数（Webhook URL・Reddit設定）。自分で作成し、Gitには含めない
- **.github/workflows/ai-news-discord.yml** … GitHub Actions 用（PCがオフでも毎日実行する場合）
- **README.md** … この説明書

# -*- coding: utf-8 -*-
"""
AIニュースをDiscordに自動投稿するスクリプト

毎日1回実行し、以下の3件を取得してDiscordに投稿します：
1. GitHub（AI関連リポジトリ 1件）
2. Reddit r/MachineLearning（1件・研究論文は除外）
3. RSS（OpenAI Blog など 1件）
"""

import os
import re
import requests
import feedparser
from datetime import datetime
from typing import Optional

# .env から環境変数を読み込む（python-dotenv を使用）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv がなくても環境変数は使える


# ========== 設定 ==========
# Discord Webhook URL（必須）：.env の DISCORD_WEBHOOK_URL に設定
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

# Reddit API（無料）：.env に REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT を設定
REDDIT_CLIENT_ID = os.environ.get("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.environ.get("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.environ.get("REDDIT_USER_AGENT", "AI News Bot by u/your_username")

# RSSのURL（OpenAI Blog など）
RSS_URLS = [
    "https://openai.com/blog/rss.xml",
    "https://openai.com/news/rss.xml",
]

# 研究論文と判断するキーワード（タイトルに含まれると除外）
PAPER_KEYWORDS = ["[paper]", "[Paper]", "arxiv", "research paper", "論文", "preprint"]

# 翻訳する本文の最大文字数（長すぎるとAPIエラーになりやすいため制限）
DESCRIPTION_MAX_CHARS = 500


def strip_html(html_text: str) -> str:
    """
    HTMLタグを除去してプレーンテキストにする。
    RSSの summary などに含まれる <p> や <a> タグを取り除くためのヘルパーです。
    """
    if not html_text:
        return ""
    return re.sub(r"<[^>]+>", "", html_text).strip()


def translate_description(english_text: str) -> str:
    """
    英語の本文を日本語に翻訳する（無料の deep-translator を使用）。

    - 空文字や短い文字列はそのまま返す。
    - 長い文字列は DESCRIPTION_MAX_CHARS 文字までに切り詰めてから翻訳する。
    - 翻訳に失敗した場合は英語原文をそのまま返す（投稿は続行する）。
    """
    if not english_text or not english_text.strip():
        return ""

    # 長すぎるとエラーになりやすいため、先頭の N 文字だけ翻訳する
    to_translate = english_text.strip()[:DESCRIPTION_MAX_CHARS]

    try:
        from deep_translator import GoogleTranslator

        translated = GoogleTranslator(source="en", target="ja").translate(to_translate)
        return translated if translated else to_translate
    except Exception as e:
        # タスクスケジューラ実行時はコンソールがないため、ログファイルにも残す
        msg = f"[警告] 翻訳スキップ（エラー: {e}）。英語のまま投稿します。"
        print(msg)
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            log_path = os.path.join(script_dir, "translation_error.log")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} {msg}\n")
        except Exception:
            pass
        return to_translate


def get_github_item() -> Optional[dict]:
    """
    GitHub API で AI/ML 関連の最近更新されたリポジトリを1件取得する。
    認証なしでも60回/時まで利用可能（無料）。
    """
    try:
        # トピックで検索し、更新日時でソート（実装・OSS寄り）
        url = "https://api.github.com/search/repositories"
        params = {
            "q": "topic:machine-learning topic:python",  # 実用的なPython ML
            "sort": "updated",
            "order": "desc",
            "per_page": 5,
        }
        headers = {"Accept": "application/vnd.github.v3+json"}

        resp = requests.get(url, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        items = data.get("items", [])
        if not items:
            return None

        repo = items[0]
        description = (repo.get("description") or "").strip()
        return {
            "title": repo.get("full_name", "") + ": " + (description or "（説明なし）"),
            "url": repo.get("html_url", ""),
            "source": "GitHub",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "description": description,
        }
    except Exception as e:
        print(f"[エラー] GitHub 取得失敗: {e}")
        return None


def is_paper_title(title: str) -> bool:
    """タイトルが研究論文っぽいか判定（論文は除外する）"""
    if not title:
        return False
    lower = title.lower()
    for kw in PAPER_KEYWORDS:
        if kw in lower:
            return True
    # [Paper] のような表記
    if re.search(r"\[?\s*paper\s*\]?", lower):
        return True
    return False


def get_reddit_item() -> Optional[dict]:
    """
    Reddit r/MachineLearning から1件取得。研究論文は除外し、実装・実用寄りを優先。
    PRAW の「アプリのみ」認証（client_id + client_secret）で読み取り専用。
    """
    if not all([REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET]):
        print("[スキップ] Reddit: REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET が未設定です")
        return None

    try:
        import praw

        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT,
        )
        sub = reddit.subreddit("MachineLearning")
        # 新しい投稿から最大20件取得し、論文以外の最初の1件を採用
        for post in sub.new(limit=20):
            if is_paper_title(post.title):
                continue
            return {
                "title": post.title[:200],  # 長い場合は切り詰め
                "url": f"https://reddit.com{post.permalink}",
                "source": "Reddit",
                "date": datetime.fromtimestamp(post.created_utc).strftime("%Y-%m-%d"),
                "description": (getattr(post, "selftext", None) or "").strip(),
            }
        return None
    except ImportError:
        print("[エラー] Reddit: praw がインストールされていません。pip install praw")
        return None
    except Exception as e:
        print(f"[エラー] Reddit 取得失敗: {e}")
        return None


def get_rss_item() -> Optional[dict]:
    """
    RSSフィード（OpenAI Blog など）から1件取得。研究論文タイトルは除外。
    """
    for rss_url in RSS_URLS:
        try:
            resp = requests.get(rss_url, timeout=10, headers={"User-Agent": "AI-News-Bot/1.0"})
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
            if not feed.entries:
                continue

            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                if is_paper_title(title):
                    continue
                link = entry.get("link", "")
                if not link:
                    continue
                # 日付（feedparser がパースした published_parsed / updated_parsed を利用）
                parsed = entry.get("published_parsed") or entry.get("updated_parsed")
                if parsed:
                    date_formatted = datetime(*parsed[:6]).strftime("%Y-%m-%d")
                else:
                    date_formatted = datetime.now().strftime("%Y-%m-%d")
                # 本文は summary または description。HTMLタグは除去してプレーンテキストにする
                raw_desc = entry.get("summary", entry.get("description", ""))
                description = strip_html(raw_desc).strip() if raw_desc else ""

                return {
                    "title": title[:200],
                    "url": link,
                    "source": "RSS",
                    "date": date_formatted,
                    "description": description,
                }
        except Exception as e:
            print(f"[警告] RSS {rss_url} 取得失敗: {e}")
            continue
    return None


def post_to_discord(item: dict) -> bool:
    """
    1件のニュースをDiscord Webhookで投稿する。
    本文（description）がある場合は英語原文＋日本語訳を付けて投稿する。
    """
    if not DISCORD_WEBHOOK_URL or not DISCORD_WEBHOOK_URL.strip():
        print("[エラー] DISCORD_WEBHOOK_URL が設定されていません")
        return False

    # 本文を取得（無い場合は空文字）。長すぎる場合は先頭500文字までを使用
    description_en = (item.get("description") or "").strip()[:DESCRIPTION_MAX_CHARS]
    description_ja = translate_description(description_en) if description_en else ""

    # 指定フォーマットで投稿文を組み立てる
    # 【取得元】 / Title / 【English Summary】 / 【日本語訳】 / URL
    lines = [
        f"【{item['source']}】",
        "",
        "Title:",
        item["title"],
        "",
        "【English Summary】",
        description_en if description_en else "（本文なし）",
        "",
        "【日本語訳】",
        description_ja if description_ja else "（本文なし）",
        "",
        "URL:",
        item["url"],
    ]
    text = "\n".join(lines)

    try:
        resp = requests.post(
            DISCORD_WEBHOOK_URL,
            json={"content": text},
            timeout=10,
        )
        if resp.status_code in (200, 204):
            print(f"[OK] 投稿しました: {item['source']} - {item['title'][:50]}...")
            return True
        print(f"[エラー] Discord 投稿失敗: status={resp.status_code}, body={resp.text[:200]}")
        return False
    except Exception as e:
        print(f"[エラー] Discord 投稿失敗: {e}")
        return False


def main():
    """3件を取得し、それぞれDiscordに投稿する。"""
    print("=== AIニュース取得・Discord投稿を開始します ===\n")

    if not DISCORD_WEBHOOK_URL or not DISCORD_WEBHOOK_URL.strip():
        print("DISCORD_WEBHOOK_URL を .env または環境変数に設定してください。")
        return

    # 1. GitHub
    item = get_github_item()
    if item:
        post_to_discord(item)
    else:
        print("[スキップ] GitHub で取得できるアイテムがありませんでした")

    # 2. Reddit
    item = get_reddit_item()
    if item:
        post_to_discord(item)
    else:
        print("[スキップ] Reddit で取得できるアイテムがありませんでした（論文は除外）")

    # 3. RSS
    item = get_rss_item()
    if item:
        post_to_discord(item)
    else:
        print("[スキップ] RSS で取得できるアイテムがありませんでした")

    print("\n=== 処理を終了しました ===")


if __name__ == "__main__":
    main()

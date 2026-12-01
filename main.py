
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from html import unescape
import re
import time

GRAPHQL_URL = "https://www.soundofhope.org/graphql"
BASE_URL = "https://www.soundofhope.org"
TERM_ID = "5"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": BASE_URL,
    "Referer": BASE_URL + "/term/5",
}

LIST_QUERY = """
query PAGE_DATA(
  $term: String!
  $cursor: Int!
  $device: String!
  $count: Int!
) {
  term_of_page(
    cursor: $cursor,
    term: $term,
    device: $device,
    count: $count
  ) {
    cursor
    hasNextPage
    postList {
      img
      postId
      postTitle
      postDate
      termId
    }
  }
}
"""

DETAIL_QUERY = """
query POST_DATA($post: Int!) {
  postinfo(post: $post) {
    postId
    postDate
    postAuthor
    postTitle
    postBrief
  }
}
"""

def graphql(payload):
    response = requests.post(
        GRAPHQL_URL,
        json=payload,
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()
    result = response.json()

    if result.get("errors"):
        raise RuntimeError("GraphQL 错误：" + str(result["errors"]))

    if "data" not in result:
        raise RuntimeError("GraphQL 没有返回 data：" + str(result))

    return result["data"]

def get_news_list():
    news = []
    cursor = 0
    count = 10
    max_pages = 10

    for page in range(max_pages):
        print(f"正在获取新闻列表，第 {page + 1} 页，cursor={cursor}")

        payload = {
            "operationName": "PAGE_DATA",
            "query": LIST_QUERY,
            "variables": {
                "term": TERM_ID,
                "cursor": cursor,
                "device": "d",
                "count": count
            }
        }

        data = graphql(payload)
        result = data.get("term_of_page") or {}
        posts = result.get("postList") or []

        if not posts:
            break

        news.extend(posts)
        print(f"本页取得 {len(posts)} 篇新闻，累计 {len(news)} 篇")

        if not result.get("hasNextPage"):
            break

        cursor = result.get("cursor", cursor + count)
        time.sleep(0.5)

    return news

def get_article_detail(post_id):
    payload = {
        "operationName": "POST_DATA",
        "query": DETAIL_QUERY,
        "variables": {
            "post": int(post_id)
        }
    }

    data = graphql(payload)
    return data.get("postinfo") or {}

def clean_html(value):
    if not value:
        return ""

    value = re.sub(r"<script[\s\S]*?</script>", " ", value, flags=re.I)
    value = re.sub(r"<style[\s\S]*?</style>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    value = unescape(value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()

def make_rss(news):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")

    ET.SubElement(channel, "title").text = "希望之声 - 中国新闻"
    ET.SubElement(channel, "link").text = BASE_URL + "/term/5"
    ET.SubElement(channel, "description").text = "希望之声中国新闻栏目 RSS"
    ET.SubElement(channel, "language").text = "zh-cn"

    success = 0

    for index, item in enumerate(news, 1):
        post_id = item.get("postId")
        if not post_id:
            continue

        try:
            detail = get_article_detail(post_id)

            title = detail.get("postTitle") or item.get("postTitle") or ""
            summary = clean_html(detail.get("postBrief") or "")
            author = detail.get("postAuthor") or ""
            post_date = detail.get("postDate") or item.get("postDate")
            image_url = item.get("img") or ""

            if not title:
                continue

            description = summary

            if image_url:
                description += (
                    f'<p><img src="{image_url}" /></p>'
                )

            if author:
                description += f"<p>作者：{author}</p>"

            article_url = f"{BASE_URL}/post/{post_id}"

            entry = ET.SubElement(channel, "item")
            ET.SubElement(entry, "title").text = title
            ET.SubElement(entry, "link").text = article_url
            ET.SubElement(entry, "guid", isPermaLink="true").text = article_url
            ET.SubElement(entry, "description").text = description

            if post_date:
                dt = datetime.fromtimestamp(
                    int(post_date) / 1000,
                    tz=timezone.utc
                )
                ET.SubElement(entry, "pubDate").text = format_datetime(dt)

            success += 1
            print(f"[{index}/{len(news)}] 已处理：{title[:60]}")

            time.sleep(0.3)

        except Exception as error:
            print(f"处理文章 {post_id} 失败：{error}")
            continue

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")

    with open("feed.xml", "wb") as file:
        tree.write(file, encoding="utf-8", xml_declaration=True)

    print(f"RSS 生成完成，成功写入 {success} 篇新闻")

def main():
    print("开始获取希望之声中国新闻...")
    news = get_news_list()

    if not news:
        raise RuntimeError("没有取得新闻列表，停止生成 RSS，避免覆盖有效订阅源")

    print(f"新闻列表取得 {len(news)} 篇，开始获取文章详情...")
    make_rss(news)

if __name__ == "__main__":
    main()

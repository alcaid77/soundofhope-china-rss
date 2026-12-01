
import requests
import re
import json

URLS = [
    "https://www.soundofhope.org/term/5",
    "https://www.soundofhope.org/post/951264",
]

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://www.soundofhope.org/",
}

session = requests.Session()
session.headers.update(headers)

for url in URLS:
    print("\n" + "=" * 60)
    print("测试网址：", url)

    try:
        response = session.get(url, timeout=30)
        print("HTTP 状态码：", response.status_code)
        print("网页长度：", len(response.text))
        print("最终网址：", response.url)

        if response.status_code != 200:
            print("网页访问失败，返回内容：")
            print(response.text[:500])
            continue

        match = re.search(
            r'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',
            response.text,
            re.S
        )

        if not match:
            print("没有找到 __NEXT_DATA__")
            continue

        data = json.loads(match.group(1))
        print("成功读取 __NEXT_DATA__")

        state = data.get("props", {}).get(
            "apolloState", {}
        )

        if "/term/5" in url:
            items = [
                (key, value)
                for key, value in state.items()
                if ".postList." in key
                and "term_of_page" in key
            ]

            print("中国栏目新闻数量：", len(items))

            for key, item in items[:3]:
                print(
                    "新闻：",
                    item.get("postTitle_gb"),
                    "| ID：",
                    item.get("postId")
                )

        else:
            for key, item in state.items():
                if "postinfo" in key and isinstance(item, dict):
                    if item.get("postId") == 951264:
                        print("找到文章详情：")
                        print("标题：", item.get("postTitle_gb"))
                        print("摘要：", item.get("postBrief_gb"))
                        break
            else:
                print("没有直接找到文章详情记录")

    except Exception as e:
        print("请求异常：", repr(e))

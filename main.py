
import requests
import re
from urllib.parse import urljoin

url = "https://www.soundofhope.org/post/951264"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Safari/537.36"
    )
}

session = requests.Session()
session.headers.update(headers)

print("正在读取可访问的文章页面...")
r = session.get(url, timeout=30)
r.raise_for_status()

print("文章页面读取成功，长度：", len(r.text))

scripts = re.findall(
    r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)["\']',
    r.text
)

scripts = list(dict.fromkeys(
    urljoin(url, item) for item in scripts
))

print("找到 JavaScript 文件：", len(scripts))

keywords = [
    "term_of_page",
    "postinfo",
    "TermOfPage",
]

found = False

for i, js_url in enumerate(scripts, 1):
    try:
        response = session.get(js_url, timeout=30)
        if response.status_code != 200:
            continue

        content = response.text

        for keyword in keywords:
            pos = content.find(keyword)

            if pos >= 0:
                found = True
                print("\n" + "=" * 60)
                print("文件：", js_url)
                print("找到关键词：", keyword)
                print("相关代码：")
                print(content[max(0, pos - 500):pos + 1500])

    except Exception as e:
        print("文件读取失败：", js_url, repr(e))

if not found:
    print("\n暂时没有在 JavaScript 文件中找到目标接口定义。")


import requests
from bs4 import BeautifulSoup
import json
import re

URL = "https://www.soundofhope.org/term/5"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

print("开始读取希望之声中国栏目...")

response = requests.get(URL, headers=headers, timeout=30)

print("HTTP状态码:", response.status_code)
print("网页长度:", len(response.text))
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("\n网页标题:")
print(soup.title.get_text(strip=True) if soup.title else "未找到")

print("\n检查网页元数据...")
for tag in soup.find_all("meta"):
    key = tag.get("property") or tag.get("name")
    if key and key in [
        "description", "og:title", "og:description",
        "og:url", "og:type"
    ]:
        print(key, "=", tag.get("content", ""))

print("\n检查 Next.js 数据...")
next_data = soup.find("script", id="__NEXT_DATA__")

if next_data:
    data = json.loads(next_data.string or next_data.get_text())
    print("找到 Next.js 数据")
    print(json.dumps(data, ensure_ascii=False)[:12000])
else:
    print("没有找到 __NEXT_DATA__")

print("\n检查新闻链接...")
count = 0

for a in soup.find_all("a", href=True):
    href = a["href"]
    title = a.get_text(" ", strip=True)

    if title and len(title) > 8:
        if "soundofhope.org" in href or href.startswith("/"):
            print(title[:100], "=>", href)
            count += 1

    if count >= 30:
        break

print("\n探测完成")

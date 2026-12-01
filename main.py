
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json
import re
import time

URL = "https://www.soundofhope.org/term/5"

print("开始使用 Chromium 浏览器访问希望之声中国栏目...")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--no-sandbox"]
    )

    page = browser.new_page(
        locale="zh-CN",
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    )

    try:
        response = page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        print("HTTP状态码:", response.status if response else "未知")

        page.wait_for_timeout(8000)

        html = page.content()
        print("网页长度:", len(html))

        print("\n网页标题:")
        print(page.title())

        soup = BeautifulSoup(html, "html.parser")

        print("\n网页摘要信息:")
        for tag in soup.find_all("meta"):
            key = tag.get("property") or tag.get("name")
            if key in [
                "description",
                "og:title",
                "og:description"
            ]:
                print(key, "=", tag.get("content", ""))

        print("\n正在检查新闻链接...")
        count = 0

        for a in soup.find_all("a", href=True):
            title = a.get_text(" ", strip=True)
            href = a["href"]

            if title and len(title) > 8:
                if "soundofhope.org" in href or href.startswith("/"):
                    print(title[:120], "=>", href)
                    count += 1

            if count >= 30:
                break

        print("\n新闻链接数量:", count)

        print("\n检查页面中的结构化数据...")
        for script in soup.find_all("script"):
            if script.get("type") == "application/ld+json":
                print(script.get_text()[:3000])

        if count == 0:
            print("\n没有发现新闻链接，可能仍然受到网站限制。")

    finally:
        browser.close()

print("\n浏览器探测结束")

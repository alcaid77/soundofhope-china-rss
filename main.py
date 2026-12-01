
import requests
import json

URL = "https://www.soundofhope.org/graphql"

QUERY = """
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
      postTitle_gb @client
    }
  }
}
"""

payload = {
    "operationName": "PAGE_DATA",
    "query": QUERY,
    "variables": {
        "term": "5",
        "cursor": 0,
        "device": "d",
        "count": 10
    }
}

headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://www.soundofhope.org",
    "Referer": "https://www.soundofhope.org/term/5"
}

try:
    response = requests.post(
        URL,
        json=payload,
        headers=headers,
        timeout=30
    )

    print("HTTP 状态码：", response.status_code)
    print("返回内容：", response.text[:5000])

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        print("GraphQL 错误：", data["errors"])
    else:
        result = data.get("data", {}).get("term_of_page", {})
        posts = result.get("postList", [])

        print("\n成功取得新闻数量：", len(posts))
        print("是否还有下一页：", result.get("hasNextPage"))

        for post in posts:
            print(
                post.get("postId"),
                post.get("postTitle_gb") or post.get("postTitle")
            )

except Exception as e:
    print("测试失败：", repr(e))

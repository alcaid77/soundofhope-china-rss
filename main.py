
import requests
import json

url = "https://www.soundofhope.org/graphql"

query = """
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

payload = {
    "operationName": "POST_DATA",
    "query": query,
    "variables": {
        "post": 951264
    }
}

headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://www.soundofhope.org",
    "Referer": "https://www.soundofhope.org/post/951264"
}

response = requests.post(
    url,
    json=payload,
    headers=headers,
    timeout=30
)

print("HTTP 状态码：", response.status_code)
print("返回内容：", response.text[:8000])

try:
    data = response.json()

    if "errors" in data:
        print("GraphQL 错误：", data["errors"])
    else:
        article = data.get("data", {}).get("postinfo")
        print("文章详情：")
        print(json.dumps(article, ensure_ascii=False, indent=2))

except Exception as e:
    print("解析失败：", e)

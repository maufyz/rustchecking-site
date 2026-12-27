
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

RSS_URL = "https://rust.facepunch.com/rss/blog"

request = urllib.request.Request(
    RSS_URL,
    headers={"User-Agent": "RustChecking News Bot"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    rss_data = response.read()

root = ET.fromstring(rss_data)

channel = root.find("channel")
news = []

if channel is not None:
    for item in channel.findall("item"):
        title = item.findtext("title", default="Без названия")
        link = item.findtext("link", default="")
        description = item.findtext("description", default="")
        pub_date = item.findtext("pubDate", default="")

        news.append({
            "title": title,
            "link": link,
            "description": description,
            "date": pub_date
        })

result = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "news": news
}

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(result, file, ensure_ascii=False, indent=4)

print("Загружено новостей:", len(news))

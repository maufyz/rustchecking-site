
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from datetime import datetime, timezone
import time


RSS_URL = "https://rust.facepunch.com/rss/blog"


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_html(value):
    parser = TextExtractor()
    parser.feed(value)
    return " ".join(parser.parts).strip()


def translate_text(text):
    if not text:
        return text

    try:
        params = urllib.parse.urlencode({
            "q": text[:1200],
            "langpair": "en|ru"
        })

        url = "https://api.mymemory.translated.net/get?" + params

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "RustChecking"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))

        translated = result["responseData"]["translatedText"]

        if result.get("responseStatus") == 200 and translated:
            return translated

    except Exception as error:
        print("Ошибка перевода:", error)

    return text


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
    for item in channel.findall("item")[:3]:

        title = item.findtext("title", default="Без названия")
        link = item.findtext("link", default="")
        description = item.findtext("description", default="")
        pub_date = item.findtext("pubDate", default="")

        description = clean_html(description)

        print("Перевожу:", title)

        russian_title = translate_text(title)
        time.sleep(1)

        russian_description = translate_text(description)
        time.sleep(1)

        news.append({
            "title": russian_title,
            "original_title": title,
            "link": link,
            "description": russian_description,
            "date": pub_date
        })

result = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "news": news
}

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(result, file, ensure_ascii=False, indent=4)

print("Загружено новостей:", len(news))

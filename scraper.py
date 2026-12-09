import urllib.request
import html.parser
import json

url = "https://ricaucay-code.github.io/structiar-mina/app/pro/"

class SimpleExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.texts = []
        self.current_tag = None

    def handle_starttag(self, tag, attrs):
        self.current_tag = tag

    def handle_data(self, data):
        cleaned = data.strip()
        if cleaned:
            self.texts.append(cleaned)

try:
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}
    )
    with urllib.request.urlopen(req) as response:
        html_content = response.read().decode('utf-8')

    parser = SimpleExtractor()
    parser.feed(html_content)

    extracted = {
        "url": url,
        "raw_tokens_count": len(parser.texts),
        "tokens": parser.texts[:100]
    }

    with open("voladura-pro/extracted_data.json", "w", encoding="utf-8") as f:
        json.dump(extracted, f, ensure_ascii=False, indent=4)

    print("Web scraping estándar completado. Datos guardados en voladura-pro/extracted_data.json")

except Exception as e:
    print(f"Error en web scraping: {e}")

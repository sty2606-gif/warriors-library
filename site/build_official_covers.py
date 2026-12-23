import json, re, urllib.request
from html.parser import HTMLParser

URLS = [
    "https://warriorcats.com/books",
    "https://r.jina.ai/https://warriorcats.com/books",
]

class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = []
        self.records = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.current.append({"href": a.get("href"), "texts": [], "imgs": []})
        elif tag == "img" and self.current:
            src = (a.get("src") or a.get("data-src") or a.get("data-lazy-src")
                   or a.get("data-original") or a.get("data-image"))
            if not src and a.get("srcset"):
                src = a["srcset"].split(",")[0].strip().split(" ")[0]
            self.current[-1]["imgs"].append(src)
    def handle_data(self, data):
        if self.current:
            self.current[-1]["texts"].append(data.strip())
    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            r = self.current.pop()
            title = " ".join(x for x in r["texts"] if x)
            if title and r["href"] and r["imgs"] and r["imgs"][0]:
                self.records.append((title, r["href"], r["imgs"][0]))

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml",
    })
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

html = None
for url in URLS:
    try:
        html = fetch(url)
        print("Fetched official catalogue source:", url)
        break
    except Exception as e:
        print("Catalogue fetch failed:", url, e)

if html is None:
    print("No live catalogue source available; keeping existing fallback cover map.")
    open("site/official-covers.js", "w", encoding="utf-8").write(
        "window.WARRIORS_OFFICIAL_COVERS={};\n"
    )
    raise SystemExit(0)

p = Parser()
p.feed(html)

names = []
for filename in ("site/data.js", "site/index.html"):
    data = open(filename, encoding="utf-8").read()
    for m in re.finditer(r'["\']([^"\']+)["\']', data):
        s = m.group(1)
        if len(s) > 2 and s not in names:
            names.append(s)

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

by_norm = {norm(t): (t, h, i) for t, h, i in p.records}
out = {}
for name in names:
    hit = by_norm.get(norm(name))
    if hit:
        image = hit[2]
        if image.startswith("//"):
            image = "https:" + image
        elif image.startswith("/"):
            image = "https://warriorcats.com" + image
        elif image.startswith("http://"):
            image = "https://" + image[7:]
        out[name] = image

with open("site/official-covers.js", "w", encoding="utf-8") as f:
    f.write("window.WARRIORS_OFFICIAL_COVERS=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")

print(f"Matched {len(out)} official catalogue covers.")

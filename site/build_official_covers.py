import hashlib, json, os, re, urllib.request
from html.parser import HTMLParser

URLS = ["https://warriorcats.com/books", "https://r.jina.ai/https://warriorcats.com/books"]
SITE = "site"
ASSETS = os.path.join(SITE, "assets", "covers")
os.makedirs(ASSETS, exist_ok=True)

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
            src = a.get("src") or a.get("data-src") or a.get("data-lazy-src") or a.get("data-original") or a.get("data-image")
            if not src and a.get("srcset"):
                src = a["srcset"].split(",")[0].strip().split(" ")[0]
            if src:
                self.current[-1]["imgs"].append(src)
    def handle_data(self, data):
        if self.current:
            self.current[-1]["texts"].append(data.strip())
    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            r = self.current.pop()
            title = " ".join(x for x in r["texts"] if x)
            if title and r["href"] and r["imgs"]:
                self.records.append((title, r["href"], r["imgs"][0]))

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,image/avif,image/webp,*/*;q=0.8",
        "Referer": "https://warriorcats.com/books",
    })
    return urllib.request.urlopen(req, timeout=30).read()

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def absolute_image(image):
    if image.startswith("//"): return "https:" + image
    if image.startswith("/"): return "https://warriorcats.com" + image
    if image.startswith("http://"): return "https://" + image[7:]
    return image

html = None
for url in URLS:
    try:
        html = fetch(url).decode("utf-8", "ignore")
        print("Fetched official catalogue source:", url)
        break
    except Exception as e:
        print("Catalogue fetch failed:", url, e)

index = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
fallback = {}
m = re.search(r"const OFFICIAL_COVERS_FALLBACK=\{(.*?)\};\s*const OFFICIAL_COVERS=", index, re.S)
if m:
    for k, v in re.findall(r'"((?:\\.|[^"\\])*)":"((?:\\.|[^"\\])*)"', m.group(1)):
        fallback[k] = v

out_urls = dict(fallback)
if html:
    p = Parser(); p.feed(html)
    records = {norm(t):(t,h,absolute_image(i)) for t,h,i in p.records}
    names = set(fallback)
    for fn in ("data.js", "index.html"):
        data = open(os.path.join(SITE, fn), encoding="utf-8").read()
        names.update(x for x in re.findall(r'["\']([^"\']+)["\']', data) if len(x) > 2)
    for name in names:
        hit = records.get(norm(name))
        if hit:
            out_urls[name] = hit[2]

local = {}
for name, url in out_urls.items():
    try:
        raw = fetch(url)
        if len(raw) < 500:
            raise ValueError("image response too small")
        ext = ".jpg"
        lower = url.lower().split("?")[0]
        if lower.endswith(".png"): ext = ".png"
        elif lower.endswith(".webp"): ext = ".webp"
        safe = hashlib.sha1((name + "|" + url).encode()).hexdigest()[:12] + ext
        path = os.path.join(ASSETS, safe)
        with open(path, "wb") as f:
            f.write(raw)
        local[name] = "./assets/covers/" + safe
    except Exception as e:
        print("Cover download failed:", name, url, e)

with open(os.path.join(SITE, "official-covers.js"), "w", encoding="utf-8") as f:
    f.write("window.WARRIORS_OFFICIAL_COVERS=" + json.dumps(local, ensure_ascii=False, separators=(",", ":")) + ";\n")

print(f"Resolved {len(out_urls)} cover URLs; bundled {len(local)} local cover images.")

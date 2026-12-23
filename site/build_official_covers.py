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
        if self.current:
            candidates = []
            for key in ("src", "data-src", "data-lazy-src", "data-original", "data-image", "data-cover"):
                if a.get(key):
                    candidates.append(a[key])
            if a.get("srcset"):
                candidates.extend(x.strip().split(" ")[0] for x in a["srcset"].split(",") if x.strip())
            if a.get("style"):
                candidates.extend(re.findall(r"url\(['\"]?([^'\")]+)", a["style"], re.I))
            if tag in ("img", "source") and candidates:
                self.current[-1]["imgs"].extend(candidates)
    def handle_data(self, data):
        if self.current:
            self.current[-1]["texts"].append(data.strip())
    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            r = self.current.pop()
            title = " ".join(x for x in r["texts"] if x)
            if title and r["href"] and r["imgs"]:
                for img in dict.fromkeys(r["imgs"]):
                    self.records.append((title, r["href"], img))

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
    records = {}
    for title, href, img in p.records:
        records.setdefault(norm(title), []).append((title, href, absolute_image(img)))
    names = set(fallback)
    for fn in ("data.js", "index.html"):
        data = open(os.path.join(SITE, fn), encoding="utf-8").read()
        names.update(x for x in re.findall(r'["\']([^"\']+)["\']', data) if len(x) > 2)
    for name in names:
        hits = records.get(norm(name), [])
        if hits:
            # Prefer the first catalogue image; all candidates are tried below.
            out_urls[name] = hits[0][2]
            if len(hits) > 1:
                out_urls[name + "::__candidates__"] = json.dumps([x[2] for x in hits])

local = {}
for name, url in out_urls.items():
    if name.endswith("::__candidates__"):
        continue
    candidates = [url]
    marker = name + "::__candidates__"
    if marker in out_urls:
        try:
            candidates = json.loads(out_urls[marker])
        except Exception:
            pass
    for candidate in candidates:
        try:
            raw = fetch(candidate)
            if len(raw) < 500:
                continue
            ext = ".jpg"
            lower = candidate.lower().split("?")[0]
            if lower.endswith(".png"): ext = ".png"
            elif lower.endswith(".webp"): ext = ".webp"
            safe = hashlib.sha1((name + "|" + candidate).encode()).hexdigest()[:12] + ext
            path = os.path.join(ASSETS, safe)
            with open(path, "wb") as f:
                f.write(raw)
            local[name] = "./assets/covers/" + safe
            break
        except Exception as e:
            print("Cover candidate failed:", name, candidate, e)

with open(os.path.join(SITE, "official-covers.js"), "w", encoding="utf-8") as f:
    f.write("window.WARRIORS_OFFICIAL_COVERS=" + json.dumps(local, ensure_ascii=False, separators=(",", ":")) + ";\n")

print(f"Resolved {len(out_urls)} cover URLs/candidates; bundled {len(local)} local cover images.")

import hashlib, json, os, re, urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

URLS=["https://warriorcats.com/books","https://r.jina.ai/https://warriorcats.com/books"]
SITE="site"; ASSETS=os.path.join(SITE,"assets","covers"); os.makedirs(ASSETS,exist_ok=True)

class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.current=[]; self.records=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="a": self.current.append({"href":a.get("href"),"texts":[],"imgs":[]})
        urls=[]
        for k in ("src","data-src","data-lazy-src","data-original","data-image","data-cover","data-fallback-src"):
            if a.get(k): urls.append(a[k])
        if a.get("srcset"): urls += [x.strip().split(" ")[0] for x in a["srcset"].split(",") if x.strip()]
        if a.get("style"): urls += re.findall(r"url\(['\"]?([^'\")]+)",a["style"],re.I)
        if tag in ("img","source") and urls:
            alt=a.get("alt") or a.get("title") or a.get("data-alt") or ""
            href=self.current[-1]["href"] if self.current and self.current[-1]["href"] else ""
            for image_url in dict.fromkeys(urls):
                if alt: self.records.append((alt,href,image_url))
            if self.current:
                self.current[-1]["imgs"].append((urls,alt))
    def handle_data(self,data):
        if self.current and data.strip(): self.current[-1]["texts"].append(data.strip())
    def handle_endtag(self,tag):
        if tag=="a" and self.current:
            r=self.current.pop(); title=" ".join(r["texts"])
            if r["href"] and r["imgs"]:
                for urls,alt in r["imgs"]:
                    t=title or alt
                    if t:
                        for img in dict.fromkeys(urls): self.records.append((t,r["href"],img))

def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 Chrome/131 Safari/537.36","Accept":"text/html,application/xhtml+xml,image/avif,image/webp,*/*;q=0.8","Referer":"https://warriorcats.com/books"})
    return urllib.request.urlopen(req,timeout=30).read()

def norm(s): return re.sub(r"[^a-z0-9]+"," ",str(s).lower()).strip()
def slug(s): return re.sub(r"[^a-z0-9]+","-",str(s).lower()).strip("-")
def absolute_image(x): return urljoin("https://warriorcats.com/books",x)

def expected_names():
    names=set(); data=open(os.path.join(SITE,"data.js"),encoding="utf-8").read()
    for n in ("SUPER_EDITIONS","NOVELLA_COLLECTIONS","MANGA","GRAPHIC_NOVELS","FIELD_GUIDES","SPECIAL"):
        m=re.search(r"const\s+"+n+r"\s*=\s*\[(.*?)\];",data,re.S)
        if m: names.update(re.findall(r'["\']([^"\']+)["\']',m.group(1)))
    index=open(os.path.join(SITE,"index.html"),encoding="utf-8").read()
    m=re.search(r"const\s+MAIN_SERIES\s*=\s*\{(.*?)\};",index,re.S)
    if m: names.update(re.findall(r'["\']([^"\']+)["\']',m.group(1)))
    return names

html=None
for u in URLS:
    try: html=fetch(u).decode("utf-8","ignore"); print("Fetched official catalogue source:",u); break
    except Exception as e: print("Catalogue fetch failed:",u,e)

index=open(os.path.join(SITE,"index.html"),encoding="utf-8").read(); fallback={}
m=re.search(r"const OFFICIAL_COVERS_FALLBACK=\{(.*?)\};\s*const OFFICIAL_COVERS=",index,re.S)
if m:
    for k,v in re.findall(r'"((?:\\.|[^"\\])*)":"((?:\\.|[^"\\])*)"',m.group(1)): fallback[k]=v

out_urls=dict(fallback); names=expected_names()|set(fallback)
if html:
    p=Parser(); p.feed(html); by_title={}; by_slug={}
    for title,href,img in p.records:
        image=absolute_image(img); by_title.setdefault(norm(title),[]).append(image)
        hs=slug(urlparse(urljoin("https://warriorcats.com",href)).path.rstrip("/").split("/")[-1])
        if hs: by_slug.setdefault(hs,[]).append(image)
    for name in names:
        hits=[]; hits += by_title.get(norm(name),[]); hits += by_slug.get(slug(name),[])
        if not hits:
            nk=norm(name)
            for key,vals in by_title.items():
                if key.endswith(" "+nk) or nk.endswith(" "+key): hits += vals
        hits=list(dict.fromkeys(hits))
        if hits:
            out_urls[name]=hits[0]
            if len(hits)>1: out_urls[name+"::__candidates__"]=json.dumps(hits)

    # The official catalogue renders many main-series cards without image tags.
    # Fetch each missing book page and parse its image links using the same robust parser.
    missing=[n for n in names if n not in out_urls]
    for name in missing:
        page="https://warriorcats.com/books/"+slug(name)
        try:
            page_html=fetch(page).decode("utf-8","ignore")
            exact=[]
            # Read OpenGraph/Twitter image metadata with HTMLParser so attribute
            # order and quoting style cannot break the scraper.
            class MetaParser(HTMLParser):
                def __init__(self):
                    super().__init__(); self.images=[]
                def handle_starttag(self,tag,attrs):
                    if tag.lower() != "meta": return
                    a={k.lower():v for k,v in attrs}
                    key=(a.get("property") or a.get("name") or "").lower()
                    val=a.get("content")
                    if val and key in ("og:image","twitter:image"):
                        self.images.append(val)
            mp=MetaParser(); mp.feed(page_html)
            for val in mp.images:
                exact.append(absolute_image(val))
            pp=Parser(); pp.feed(page_html)
            page_title_images=[absolute_image(img) for title,href,img in pp.records if norm(title)==norm(name)]
            if page_title_images:
                # The front-cover element follows the wide header artwork, so
                # prioritize the last title-matched image and its lazy variants.
                exact=page_title_images[::-1]+exact
            # The official page places its hero artwork links BEFORE the H1.
            # The first upload is often a wide banner; the last upload before
            # the book title is the actual front cover shown on the book page.
            h1_match=re.search(r"<h1\b",page_html,re.I)
            hero_html=page_html[:h1_match.start()] if h1_match else page_html
            hero_media=[]
            href_pattern=re.compile(r"""href\s*=\s*["'](https?://warriorcats\.com/wp-content/uploads/[^"']+\.(?:png|jpe?g|webp))(?:\?[^"']*)?["']""",re.I)
            for media_url in href_pattern.findall(hero_html):
                hero_media.append(media_url)
            relative_pattern=re.compile(r"""href\s*=\s*["'](/wp-content/uploads/[^"']+\.(?:png|jpe?g|webp))(?:\?[^"']*)?["']""",re.I)
            for media_url in relative_pattern.findall(hero_html):
                hero_media.append(absolute_image(media_url))
            hero_media=list(dict.fromkeys(hero_media))
            if hero_media:
                exact.insert(0,hero_media[-1])
            # Last resort: collect image URLs from the page and choose cover-like
            # WordPress uploads, excluding logos/icons.
            if not exact:
                for mm in re.finditer(r"<img\b[^>]*?(?:src|data-src|data-lazy-src|data-original)=[\"']([^\"']+)[\"'][^>]*>",page_html,re.I|re.S):
                    u=absolute_image(mm.group(1))
                    if "/wp-content/uploads/" in u.lower() and not re.search(r'(logo|icon|avatar|social)',u,re.I):
                        exact.append(u)
            exact=list(dict.fromkeys(exact))
            if exact:
                out_urls[name]=exact[0]
                if len(exact)>1: out_urls[name+"::__candidates__"]=json.dumps(exact)
        except Exception as e:
            print("Book page fetch failed:",name,page,e)

local={}
for name,url in out_urls.items():
    if name.endswith("::__candidates__"): continue
    candidates=[url]
    marker=name+"::__candidates__"
    if marker in out_urls:
        try: candidates=json.loads(out_urls[marker])
        except Exception: pass
    for candidate in candidates:
        try:
            raw=fetch(candidate)
            if len(raw)<500: continue
            low=candidate.lower().split("?")[0]; ext=".png" if low.endswith(".png") else ".webp" if low.endswith(".webp") else ".jpg"
            safe=hashlib.sha1((name+"|"+candidate).encode()).hexdigest()[:12]+ext
            with open(os.path.join(ASSETS,safe),"wb") as f: f.write(raw)
            local[name]="./assets/covers/"+safe; break
        except Exception as e: print("Cover candidate failed:",name,candidate,e)

with open(os.path.join(SITE,"official-covers.js"),"w",encoding="utf-8") as f:
    f.write("window.WARRIORS_OFFICIAL_COVERS="+json.dumps(local,ensure_ascii=False,separators=(",",":"))+";\n")
main={"Into the Wild","Fire and Ice","Forest of Secrets","Rising Storm","A Dangerous Path","The Darkest Hour","Midnight","Moonrise","Dawn","Starlight","Twilight","Sunset","The Sight","Dark River","Outcast","Eclipse","Long Shadows","Sunrise","The Fourth Apprentice","Fading Echoes","Night Whispers","Sign of the Moon","The Forgotten Warrior","The Last Hope","The Sun Trail","Thunder Rising","The First Battle","The Blazing Star","A Forest Divided","Path of Stars","The Apprentice's Quest","Thunder and Shadow","Shattered Sky","Darkest Night","River of Fire","The Raging Storm","Lost Stars","The Silent Thaw","Veil of Shadows","Darkness Within","The Place of No Stars","A Light in the Mist","River","Sky","Shadow","Thunder","Wind","Star","The Elders' Quest","Hidden Moon","Chasing Shadows","Guiding Light"}
catalog_names=set()
for collection in ("SUPER_EDITIONS","NOVELLA_COLLECTIONS","MANGA","GRAPHIC_NOVELS","FIELD_GUIDES","SPECIAL"):
    match=re.search(r"const\\s+"+collection+r"\\s*=\\s*\\[(.*?)\\];",open(os.path.join(SITE,"data.js"),encoding="utf-8").read(),re.S)
    if match:
        catalog_names.update(re.findall(r'"((?:\\\\.|[^"\\\\])*)"',match.group(1)))
missing_catalog=sorted(x for x in catalog_names if x not in local)
print("Matched catalogue books:",len(local))
print("Main-series matches:",sum(1 for x in main if x in local),"/",len(main))
print("Non-main catalogue matches:",sum(1 for x in catalog_names if x in local),"/",len(catalog_names))
print("Missing non-main catalogue books:",", ".join(missing_catalog) if missing_catalog else "none")
print("Resolved",len(out_urls),"cover URLs/candidates; bundled",len(local),"local cover images.")

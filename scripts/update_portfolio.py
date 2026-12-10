import csv, io, os, re, html, urllib.request

CSV_URL = os.environ["PORTFOLIO_CSV_URL"]
PAGE = "public/portfolio.html"
IMG_DIR = "public/assets/img/portfolio"
STATIC_FILTERS = {"card", "web", "app"}  # filters already hardcoded in the page


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "other"


def drive_id(url):
    m = re.search(r"(?:/d/|[?&]id=)([A-Za-z0-9_-]{20,})", url)
    return m.group(1) if m else None


def download(url):
    """Save the image into IMG_DIR and return its filename, or None."""
    fid = drive_id(url)
    if fid:
        src, name = f"https://drive.google.com/uc?export=download&id={fid}", fid
    elif re.search(r"\.(jpe?g|png|webp|gif)(\?|$)", url, re.I):
        src, name = url, re.sub(r"\W+", "", url)[-40:]
    else:
        print("skip (unrecognized link):", url)
        return None
    for ext in ("jpg", "png", "webp", "gif"):
        if os.path.exists(f"{IMG_DIR}/{name}.{ext}"):
            return f"{name}.{ext}"
    try:
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        resp = urllib.request.urlopen(req, timeout=60)
        ctype = resp.headers.get("Content-Type", "").split(";")[0]
        data = resp.read(15_000_000)
    except Exception as e:
        print("skip (download failed):", url, e)
        return None
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif"}.get(ctype)
    if not ext:
        print("skip (not an image or not shared publicly):", url)
        return None
    os.makedirs(IMG_DIR, exist_ok=True)
    with open(f"{IMG_DIR}/{name}.{ext}", "wb") as f:
        f.write(data)
    return f"{name}.{ext}"


def swap(text, tag, new):
    pat = re.compile(rf"(<!-- {tag}:START -->).*?(<!-- {tag}:END -->)", re.S)
    return pat.sub(lambda m: f"{m.group(1)}\n{new}\n{m.group(2)}", text)


raw = urllib.request.urlopen(CSV_URL, timeout=60).read().decode("utf-8")
items, cats = [], {}
for r in csv.DictReader(io.StringIO(raw)):
    title = (r.get("Title") or "").strip()
    link = (r.get("Image") or "").strip()
    if not title or not link:
        continue
    fn = download(link)
    if not fn:
        continue
    typ = (r.get("Type") or "Project").strip()
    desc = (r.get("Description") or "").strip()
    s = slug(typ)
    cats[s] = typ
    t, d, ty = (html.escape(x, quote=True) for x in (title, desc, typ))
    items.append(f"""<div class="col-lg-4 col-md-6 portfolio-item filter-{s}">
  <img src="./assets/img/portfolio/{fn}" class="img-fluid" alt="{t} - {ty} project by Azur Agency volunteers" loading="lazy" />
  <div class="portfolio-info">
    <h4>{t}</h4>
    <p>{ty}</p>
    <a href="./assets/img/portfolio/{fn}" data-gallery="portfolioGallery" class="portfolio-lightbox preview-link" title="{t}" data-description="{d}"><i class="bx bx-plus"></i></a>
  </div>
</div>""")

if not items:
    print("No completed projects found; leaving page unchanged.")
    raise SystemExit(0)

filters = "\n".join(
    f'<li data-filter=".filter-{s}">{html.escape(n)}</li>'
    for s, n in cats.items() if s not in STATIC_FILTERS
)

page = open(PAGE, encoding="utf-8").read()
page = swap(page, "PORTFOLIO", "\n".join(items))
page = swap(page, "FILTERS", filters)
open(PAGE, "w", encoding="utf-8").write(page)
print(f"Wrote {len(items)} projects.")
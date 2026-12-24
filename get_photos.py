# 用法：放在 F1-work 資料夾裡，執行 python get_photos.py
import io, os, time, requests
from PIL import Image

IDS = """kimi-antonelli max-verstappen lewis-hamilton george-russell charles-leclerc
lando-norris oscar-piastri isack-hadjar liam-lawson yuki-tsunoda arvid-lindblad
pierre-gasly franco-colapinto esteban-ocon oliver-bearman ryo-hirakawa
nico-hulkenberg gabriel-bortoleto alexander-albon carlos-sainz fernando-alonso
lance-stroll valtteri-bottas sergio-perez michael-schumacher ayrton-senna
alain-prost juan-manuel-fangio niki-lauda sebastian-vettel kimi-raikkonen
jenson-button nico-rosberg mika-hakkinen nigel-mansell daniel-ricciardo""".split()

# 維基條目名稱和檔名不一樣的特例
SPECIAL = {"kimi-antonelli": "Andrea Kimi Antonelli", "carlos-sainz": "Carlos Sainz Jr.",
           "nico-hulkenberg": "Nico Hülkenberg", "sergio-perez": "Sergio Pérez",
           "kimi-raikkonen": "Kimi Räikkönen", "mika-hakkinen": "Mika Häkkinen"}

API = "https://en.wikipedia.org/w/api.php"
s = requests.Session()
s.headers["User-Agent"] = "F1-homework/1.1 (https://github.com/Yun961127/F1-work)"
os.makedirs("img/drivers", exist_ok=True)

def get(url, **kw):
    # 被限速 (429) 就等一下再試，最多 5 次
    for n in range(5):
        r = s.get(url, timeout=30, **kw)
        if r.status_code != 429:
            break
        wait = r.headers.get("Retry-After", "")
        wait = int(wait) if wait.isdigit() else 30 * (n + 1)
        print(f"  太快了，等 {wait} 秒...")
        time.sleep(wait)
    r.raise_for_status()
    time.sleep(2)
    return r

def query(api, **params):
    params.update(action="query", format="json", formatversion=2)
    r = get(api, params=params)
    return r.json()["query"]["pages"][0]

with open("img/credits.txt", "a", encoding="utf-8") as credits:
    for i in IDS:
        if os.path.exists(f"img/drivers/{i}.jpg"):
            print("已有", i)
            continue
        name = SPECIAL.get(i, i.replace("-", " ").title())
        try:
            page = query(API, titles=name, redirects=1, prop="pageimages",
                         piprop="thumbnail|name", pithumbsize=600, pilicense="free")
            url = page["thumbnail"]["source"]
            info = query(API, titles="File:" + page["pageimage"], prop="imageinfo",
                         iiprop="extmetadata|url")["imageinfo"][0]
            meta = info["extmetadata"]
            r = get(url)
            Image.open(io.BytesIO(r.content)).convert("RGB").save(f"img/drivers/{i}.jpg")
            author = meta.get("Artist", {}).get("value", "?")
            lic = meta.get("LicenseShortName", {}).get("value", "?")
            credits.write(f"{i} | {author} | {lic} | {info['descriptionurl']}\n")
            print("OK  ", i)
        except Exception as e:
            print("失敗", i, e)
        credits.flush()
        time.sleep(3)

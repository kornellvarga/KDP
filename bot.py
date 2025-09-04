import os, json, time, hashlib, urllib.parse
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import feedparser

TG_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TG_CHAN  = os.environ["TELEGRAM_CHANNEL"]
AFF_BASE = os.getenv("AFFILIATE_REDIRECT_BASE", "")  # e.g., CJ deeplink prefix
STATE = Path("state.json")

def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()

def send(msg):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    r = requests.post(url, json={"chat_id": TG_CHAN, "text": msg, "disable_web_page_preview": False})
    r.raise_for_status()

def aff(url):
    if AFF_BASE and "gog.com" in url:
        return AFF_BASE + urllib.parse.quote(url, safe="")
    return url

def epic_free_games():
    games = []
    try:
        r = requests.get("https://store.epicgames.com/en-US/free-games", timeout=30)
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            if "/p/" in a["href"] and ("Free Now" in a.text or "Free" in a.text):
                title = a.get_text(strip=True)[:80]
                url = "https://store.epicgames.com" + a["href"]
                games.append(("Epic Free", title, url))
    except Exception:
        pass
    if not games:
        r = requests.get("https://www.pcgamer.com/epic-games-store-free-games-list/", timeout=30)
        soup = BeautifulSoup(r.text, "html.parser")
        for li in soup.select("li"):
            txt = li.get_text(" ", strip=True)
            if "—" in txt and ("free" in txt.lower() or "Free" in txt):
                parts = txt.split("—", 1)
                games.append(("Epic Free", parts[0].strip()[:80], "https://store.epicgames.com/en-US/free-games"))
    return games[:4]

def gog_deals():
    items = []
    r = requests.get("https://www.gog.com/en/promo/2023_deals_of_the_week", timeout=30)
    soup = BeautifulSoup(r.text, "html.parser")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/game/" in href:
            title = a.get_text(" ", strip=True)[:90] or "GOG deal"
            items.append(("GOG Deal", title, urllib.parse.urljoin("https://www.gog.com", href)))
    return items[:8]

def itad_specials():
    feed = feedparser.parse("https://isthereanydeal.com/rss/specials/")
    items = []
    for e in feed.entries[:10]:
        title = e.title[:100]
        url = e.link
        items.append(("Deals", title, url))
    return items

def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"posted": []}

def save_state(s):
    STATE.write_text(json.dumps(s))

def main():
    st = load_state()
    candidates = epic_free_games() + gog_deals() + itad_specials()
    posted = 0
    for tag, title, url in candidates:
        key = h(title + url)
        if key in st["posted"]:
            continue
        final = aff(url)
        msg = f"{tag}:\n{title}\n{final}\n#ad #gaming #deals"
        send(msg)
        st["posted"].append(key)
        posted += 1
        time.sleep(2)
        if posted >= 6:
            break
    save_state(st)

if __name__ == "__main__":
    main()


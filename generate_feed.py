from patchright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator

URL = "https://xxxclub.to/torrents/browse/all/"
BASE_URL = "https://xxxclub.to"

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir="./browser_profile",
        headless=False,
        viewport={"width": 1280, "height": 800}
    )
    page = context.pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(10000)
    html = page.content()
    context.close()

soup = BeautifulSoup(html, "html.parser")
all_links = soup.find_all("a", href=True)

fg = FeedGenerator()
fg.title("XXXClub - All Torrents")
fg.link(href=URL, rel="alternate")
fg.description("Feed RSS automatico")

# Esclude le voci di menu per prendere solo i torrent
esclusioni = ("/browse/", "/topten/", "/catalog/", "/top100/", "/c/", "#")
seen = set()
count = 0

for a in all_links:
    href = a.get("href", "")
    title = a.get_text(strip=True)

    if not href.startswith("/torrents/") or any(ex in href for ex in esclusioni):
        continue
    if len(title) < 5:
        continue

    full_link = BASE_URL + href
    if full_link in seen:
        continue
    seen.add(full_link)

    fe = fg.add_entry()
    fe.title(title)
    fe.link(href=full_link)
    fe.guid(full_link)
    count += 1

print(f"Torrent trovati e aggiunti al feed: {count}")

# Se ne trova 0, stampa i link dal 25 al 55 per vedere il formato esatto
if count == 0:
    for a in all_links[25:55]:
        print("LINK:", a.get("href"), "| TESTO:", a.get_text(strip=True)[:40])
else:
    fg.rss_file("feed.xml")
    print("File feed.xml generato con successo.")
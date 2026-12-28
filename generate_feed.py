from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator

URL = "https://xxxclub.to/torrents/browse/all/"
BASE_URL = "https://xxxclub.to"

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--disable-blink-features=AutomationControlled"]
    )
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        viewport={"width": 1280, "height": 800}
    )
    page = context.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(8000)
    html = page.content()
    title_page = page.title()
    browser.close()

print(f"Titolo pagina caricata: {title_page}")

soup = BeautifulSoup(html, "html.parser")
all_links = soup.find_all("a", href=True)
print(f"Link totali trovati nella pagina: {len(all_links)}")

# Stampa i primi 20 link per vedere la struttura reale
for a in all_links[:20]:
    print("LINK:", a.get("href"), "| TESTO:", a.get_text(strip=True)[:40])

fg = FeedGenerator()
fg.title("XXXClub - All Torrents")
fg.link(href=URL, rel="alternate")
fg.description("Feed RSS automatico")

seen = set()
count = 0

for a in all_links:
    href = a.get("href", "")
    title = a.get_text(strip=True)
    if "/torrents/details/" in href and title:
        full_link = href if href.startswith("http") else BASE_URL + href
        if full_link not in seen:
            seen.add(full_link)
            fe = fg.add_entry()
            fe.title(title)
            fe.link(href=full_link)
            fe.guid(full_link)
            count += 1

print(f"Elementi trovati: {count}")
fg.rss_file("feed.xml")

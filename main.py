import pandas as pd
import requests
from collections import deque
from crawler import (
    extract_visible_text,
    extract_links,
    extract_images,
    check_status,
)
from spell_checker import traditional_spell_check, gemini_spell_check


MAX_PAGES = 200
GEMINI_KEY = "AIzaSyCgBpp8KT5rHO-_mnbk2Ady4V7OIWIdFyM"   


def crawl_website(start_url):
    visited = set()
    queue = deque([start_url])
    
    report = []

    while queue and len(visited) < MAX_PAGES:
        url = queue.popleft()
        print("Visiting:", url)

        if url in visited:
            continue
        visited.add(url)

        try:
            response = requests.get(url, timeout=8)
        except:
            continue

        if response.status_code != 200:
            continue

        html = response.text

        # Extract text, links, images
        text = extract_visible_text(html)
        links = extract_links(url, html)
        images = extract_images(url, html)

        # Spell checking
        misspelled = traditional_spell_check(text)

        # Broken links
        broken_links = []
        for link in links:
            status = check_status(link)
            if status not in [200, 201]:
                broken_links.append((link, status))

        # Broken images
        broken_images = []
        for img in images:
            status = check_status(img)
            if status not in [200, 201]:
                broken_images.append((img, status))

        # Add for crawling
        for link in links:
            if link not in visited:
                queue.append(link)

        report.append({
            "url": url,
            "misspelled_words": misspelled,
            "broken_links": broken_links,
            "broken_images": broken_images,
        })

    return report


if __name__ == "__main__":
    start = input("Enter website URL to crawl: ").strip()
    results = crawl_website(start)

    df = pd.DataFrame(results)
    df.to_csv("final_report.csv", index=False)

    print("Crawling completed.")
    print("Report saved as final_report.csv")





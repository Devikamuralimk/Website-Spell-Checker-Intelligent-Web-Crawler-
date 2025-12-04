import streamlit as st
import pandas as pd
import requests
from collections import deque
from crawler import extract_visible_text, extract_links, extract_images, check_status
from spell_checker import traditional_spell_check

st.set_page_config(page_title="Website Spell Checker", layout="wide")
st.title("🔎 Website Spell Checker")

st.write("""
This tool crawls a website, extracts visible text, checks for spelling mistakes,
and detects broken links and broken images.
""")

url = st.text_input("🌍 Enter Website URL")
max_pages = st.slider("Max Pages", 1, 50, 5)
max_depth = st.slider("Max Depth", 1, 5, 2)

if st.button("Start Crawling"):
    if not url:
        st.error("Please enter a URL")
    else:
        st.info("⏳ Crawling in progress, please wait...")

        visited = set()
        queue = deque([(url, 0)])
        results = []

        progress_bar = st.progress(0)
        page_count = 0

        while queue and page_count < max_pages:
            current_url, depth = queue.popleft()
            if current_url in visited or depth > max_depth:
                continue
            visited.add(current_url)
            page_count += 1
            progress_bar.progress(min(page_count / max_pages, 1.0))

            try:
                response = requests.get(current_url, timeout=8)
                if response.status_code != 200:
                    continue
            except:
                continue

            html = response.text
            text = extract_visible_text(html)
            links = extract_links(current_url, html)
            images = extract_images(current_url, html)
            misspelled = traditional_spell_check(text)

            broken_links = [{"url": l, "status": check_status(l)} for l in links if check_status(l) not in [200, 201]]
            broken_images = [{"url": i, "status": check_status(i)} for i in images if check_status(i) not in [200, 201]]

            results.append({
                "page_url": current_url,
                "misspelled_words": misspelled,
                "broken_links": broken_links,
                "broken_images": broken_images
            })

            for link in links:
                if link not in visited:
                    queue.append((link, depth + 1))

        st.success("✔ Crawling completed!")

        
        st.subheader("📊 Summary Report")
        total_misspellings = sum(len(r["misspelled_words"]) for r in results)
        st.write(f"Pages Crawled: {len(results)}")
        st.write(f"Pages with Issues: {sum(1 for r in results if r['misspelled_words'] or r['broken_links'] or r['broken_images'])}")
        st.write(f"Total Misspellings: {total_misspellings}")

        
        st.subheader("1) Page URLs With Spelling Issues")
        pages_with_issues = [r["page_url"] for r in results if r["misspelled_words"]]
        st.dataframe(pd.DataFrame(pages_with_issues, columns=["Page URL"]))

        st.subheader("2) All Misspelled Words")
        spell_data = []
        for item in results:
            for mis in item["misspelled_words"]:
                spell_data.append({
                    "Page URL": item["page_url"],
                    "Word": mis["word"],
                    "Suggestion": mis["suggestion"]
                })
        if spell_data:
            st.dataframe(pd.DataFrame(spell_data))
        else:
            st.info("No spelling mistakes found!")

        st.subheader("3) Full Results Table")
        full_results = []
        for r in results:
            for w in r["misspelled_words"]:
                full_results.append({
                    "Page URL": r["page_url"],
                    "Misspelled Word": w["word"]
                })
        if full_results:
            st.dataframe(pd.DataFrame(full_results))
        else:
            st.info("No misspelled words found!")

        df = pd.DataFrame(full_results)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Full Report (CSV)",
            data=csv,
            file_name="website_report.csv",
            mime="text/csv",
        )

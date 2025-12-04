import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def extract_visible_text(html):
    soup = BeautifulSoup(html, "html.parser")

    
    for tag in soup(["script", "style", "noscript"]):
        tag.extract()

    text = soup.get_text(separator=" ")
    clean_text = " ".join(text.split())
    return clean_text


def extract_links(base_url, html):
    soup = BeautifulSoup(html, "html.parser")
    links = []

    for tag in soup.find_all("a", href=True):
        new_url = urljoin(base_url, tag["href"])
        if is_valid_url(new_url):
            links.append(new_url)

    return links


def extract_images(base_url, html):
    soup = BeautifulSoup(html, "html.parser")
    images = []

    for img in soup.find_all("img", src=True):
        img_url = urljoin(base_url, img["src"])
        images.append(img_url)

    return images


def check_status(url):
    """Return HTTP status code or None"""
    try:
        res = requests.get(url, timeout=5)
        return res.status_code
    except:
        return None

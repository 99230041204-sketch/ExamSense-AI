import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
}

url = "https://indianexpress.com/article/india/gold-rate-today-july-3-check-18-22-and-24-carat-gold-prices-in-chennai-mumbai-delhi-kolkata-and-other-cities-10769230/"

resp = requests.get(url, headers=HEADERS, timeout=15)
soup = BeautifulSoup(resp.text, "lxml")

body_div = soup.find("div", id="pcl-full-content")
if body_div:
    print("=== FULL TEXT OF #pcl-full-content ===")
    print(body_div.get_text(separator="\n", strip=True))
else:
    print("pcl-full-content not found")
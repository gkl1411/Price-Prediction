import time
import random
import re
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


# ---------------- SETUP ---------------- #
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

URL = "https://www.amazon.in/s?k=bluetooth+headphones"
driver.get(URL)
time.sleep(3)


# ---------------- HELPERS ---------------- #

def safe_get(by, value):
    try:
        return driver.find_element(by, value).text.strip()
    except:
        return None


def extract_brand():
    try:
        text = driver.find_element(By.ID, "bylineInfo").text.strip()
        text = re.sub(r"Visit the\s+", "", text)
        text = re.sub(r"\s+Store", "", text)
        text = text.replace("Brand:", "").strip()
        return text
    except:
        return None


def clean_product_name(name, brand):
    if not name:
        return None

    name = re.sub(r"\(.*?\)", "", name)

    for word in ["with", "|", ",", "-", "–"]:
        if word in name:
            name = name.split(word)[0]

    name = name.strip()

    if brand and name.lower().startswith(brand.lower()):
        return name

    return f"{brand} {name}" if brand else name


def clean_reviews(text):
    if not text:
        return None
    return re.sub(r"[^\d]", "", text)


def extract_rating():
    try:
        rating = driver.find_element(By.XPATH, "//span[@data-hook='rating-out-of-text']").text
        return rating.split(" ")[0]
    except:
        try:
            rating = driver.find_element(By.CSS_SELECTOR, "span.a-icon-alt").text
            return rating.split(" ")[0]
        except:
            return None


def extract_technical_bullets():
    bullets = []
    try:
        elements = driver.find_elements(By.CSS_SELECTOR, "#feature-bullets ul li span")
        for el in elements:
            text = el.text.strip()
            if text and text.lower() != "about this item":
                bullets.append(text)
    except:
        pass
    return bullets


def extract_battery(text):
    match = re.search(r"(\d+)\s*hours?", text, re.IGNORECASE)
    return match.group(0) if match else None


# ---------------- FIXED EXTRACTIONS ---------------- #

def extract_weight(full_text):
    # Try tables
    for section in [
        "#productDetails_techSpec_section_1 tr",
        "#productDetails_detailBullets_sections1 tr"
    ]:
        try:
            rows = driver.find_elements(By.CSS_SELECTOR, section)
            for row in rows:
                key = row.find_element(By.TAG_NAME, "th").text.lower()
                val = row.find_element(By.TAG_NAME, "td").text.strip()
                if "weight" in key:
                    return val
        except:
            pass

    # Regex fallback
    match = re.search(r"(\d+\.?\d*\s?(g|kg))", full_text.lower())
    return match.group(0) if match else None


def extract_color(full_text):
    # Try tables
    for section in [
        "#productDetails_techSpec_section_1 tr",
        "#productDetails_detailBullets_sections1 tr"
    ]:
        try:
            rows = driver.find_elements(By.CSS_SELECTOR, section)
            for row in rows:
                key = row.find_element(By.TAG_NAME, "th").text.lower()
                val = row.find_element(By.TAG_NAME, "td").text.strip()
                if "colour" in key or "color" in key:
                    return val
        except:
            pass

    # Fallback
    colors = ["black", "white", "blue", "red", "green", "grey", "silver", "pink"]
    for c in colors:
        if c in full_text.lower():
            return c.capitalize()

    return None


def extract_frequency(full_text):
    match = re.search(
        r"(\d+\s*hz\s*[-–to]+\s*\d+\s*k?hz)",
        full_text.lower()
    )
    return match.group(1) if match else None


def extract_form_factor():
    for section in [
        "#productDetails_techSpec_section_1 tr",
        "#productDetails_detailBullets_sections1 tr"
    ]:
        try:
            rows = driver.find_elements(By.CSS_SELECTOR, section)
            for row in rows:
                key = row.find_element(By.TAG_NAME, "th").text.lower()
                val = row.find_element(By.TAG_NAME, "td").text.strip()
                if "form factor" in key:
                    return val
        except:
            pass
    return None


# Parent company mapping
parent_map = {
    "boAt": "Imagine Marketing Ltd",
    "Noise": "Nexxbase Marketing",
    "Realme": "BBK Electronics",
    "JBL": "Harman International",
    "Sony": "Sony Corporation",
    "pTron": "Palred Electronics",
}


# ---------------- GET LINKS ---------------- #

def get_links():
    links = []
    items = driver.find_elements(By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")

    for item in items:
        href = item.get_attribute("href")
        if href and "/dp/" in href:
            links.append(href.split("?")[0])

    return list(set(links))


product_links = get_links()
print(f"Found {len(product_links)} products")


# ---------------- SCRAPE ---------------- #

results = []

for link in product_links[:300]:  # ensures 30+ valid rows
    try:
        print("Scraping:", link)
        driver.get(link)
        time.sleep(random.uniform(2, 4))

        data = {}
        data["product_url"] = link

        # Brand
        brand = extract_brand()
        data["brand"] = brand
        data["parent_company"] = parent_map.get(brand, None)

        # Name
        raw_name = safe_get(By.ID, "productTitle")
        data["product_name"] = clean_product_name(raw_name, brand)

        # Price
        price = safe_get(By.CSS_SELECTOR, ".a-price-whole")
        data["price"] = price.replace(",", "") if price else None

        # Rating + Reviews
        data["rating"] = extract_rating()
        reviews = safe_get(By.ID, "acrCustomerReviewText")
        data["reviews"] = clean_reviews(reviews)

        # Product ID
        data["product_id"] = link.split("/dp/")[1][:10] if "/dp/" in link else None

        # Bullets
        bullets = extract_technical_bullets()
        data["technical_bullets"] = " | ".join(bullets)

        # Combine all text
        full_text = " ".join(bullets)

        try:
            desc = driver.find_element(By.ID, "productDescription").text
            full_text += " " + desc
        except:
            pass

        # Features
        data["noise_cancelling"] = "TRUE" if "noise" in full_text.lower() or "anc" in full_text.lower() else "FALSE"
        data["battery_life"] = extract_battery(full_text)

        # Fixed fields
        data["weight"] = extract_weight(full_text)
        data["color"] = extract_color(full_text)
        data["frequency"] = extract_frequency(full_text)
        data["form_factor"] = extract_form_factor()

        results.append(data)

    except Exception as e:
        print("Error:", e)


# ---------------- SAVE ---------------- #

df = pd.DataFrame(results)
df.to_csv("amazon_headphones_final_fixed.csv", index=False)

print("✅ DONE — Saved amazon_headphones_final_fixed.csv")

driver.quit()
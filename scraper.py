import sys
import subprocess
import json
import time
from collections import Counter
from urllib.parse import urljoin


def install_required_libraries():
    """Install required third-party libraries when they are missing."""
    required = {
        "requests": "requests",
        "bs4": "beautifulsoup4"
    }

    missing_packages = []

    for module_name, package_name in required.items():
        try:
            __import__(module_name)
        except ImportError:
            missing_packages.append(package_name)

    if missing_packages:
        print("Installing missing libraries:", ", ".join(missing_packages))
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", *missing_packages]
            )
        except subprocess.CalledProcessError:
            print("\nCould not install the required libraries.")
            print("Open Command Prompt and run:")
            print(f'"{sys.executable}" -m pip install requests beautifulsoup4')
            raise SystemExit(1)


install_required_libraries()

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://quotes.toscrape.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
}
TIMEOUT = 15
DELAY = 1


def get_text(element):
    """Return clean text from an element, or an empty string."""
    if element is None:
        return ""
    return element.get_text(strip=True)


def scrape_quotes():
    """Collect quote text, author and tags from all pages."""
    quotes = []
    url = BASE_URL

    try:
        with requests.Session() as session:
            while url:
                print("Fetching:", url)

                response = session.get(
                    url,
                    headers=HEADERS,
                    timeout=TIMEOUT
                )
                response.raise_for_status()

                soup = BeautifulSoup(response.text, "html.parser")
                quote_boxes = soup.select("div.quote")

                if not quote_boxes:
                    print("No quotes found on this page.")
                    break

                for box in quote_boxes:
                    quote_text = get_text(box.select_one("span.text"))
                    author = get_text(box.select_one("small.author"))

                    tags = [
                        tag.get_text(strip=True)
                        for tag in box.select("a.tag")
                    ]

                    if quote_text:
                        quotes.append({
                            "text": quote_text,
                            "author": author,
                            "tags": tags
                        })

                next_button = soup.select_one("li.next a")

                if next_button and next_button.get("href"):
                    url = urljoin(url, next_button["href"])
                    time.sleep(DELAY)
                else:
                    url = None

    except requests.exceptions.Timeout:
        print("ERROR: The website took too long to respond.")
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect. Check your internet connection.")
    except requests.exceptions.HTTPError as error:
        print("HTTP ERROR:", error)
    except requests.exceptions.RequestException as error:
        print("REQUEST ERROR:", error)

    return quotes


def save_json(quotes):
    """Save all quotes to a JSON file."""
    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(quotes, file, indent=4, ensure_ascii=False)

    print("Saved: quotes.json")


def save_text(quotes):
    """Save all quotes to a readable text file."""
    with open("quotes.txt", "w", encoding="utf-8") as file:
        for number, quote in enumerate(quotes, start=1):
            file.write(f"Quote Number: {number}\n")
            file.write(f"Quote: {quote['text']}\n")
            file.write(f"Author: {quote['author']}\n")
            file.write(f"Tags: {', '.join(quote['tags'])}\n")
            file.write("-" * 60 + "\n")

    print("Saved: quotes.txt")


def print_summary(quotes):
    """Display quote count, most frequent author and most common tag."""
    print("\n========== PROJECT SUMMARY ==========")
    print("Total Quotes:", len(quotes))

    author_counts = Counter(
        quote["author"] for quote in quotes if quote["author"]
    )
    tag_counts = Counter(
        tag for quote in quotes for tag in quote["tags"]
    )

    if author_counts:
        author, count = author_counts.most_common(1)[0]
        print("Most Quoted Author:", author)
        print("Number of Quotes:", count)
    else:
        print("Most Quoted Author: Not available")

    if tag_counts:
        tag, count = tag_counts.most_common(1)[0]
        print("Most Common Tag:", tag)
        print("Tag Count:", count)
    else:
        print("Most Common Tag: Not available")

    print("=====================================")


def main():
    print("========================================")
    print(" WEB SCRAPER FOR HEADLINES & QUOTES")
    print("========================================")
    print("Source:", BASE_URL)
    print("\nStarting web scraping...\n")

    quotes = scrape_quotes()

    if not quotes:
        print("\nNo quotes were collected.")
        print("Check your internet connection and try again.")
        return

    try:
        save_json(quotes)
        save_text(quotes)
        print_summary(quotes)
        print("\nPROJECT COMPLETED SUCCESSFULLY!")

    except OSError as error:
        print("FILE SAVING ERROR:", error)


if __name__ == "__main__":
    main()

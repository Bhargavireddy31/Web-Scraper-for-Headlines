import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import urllib.robotparser


HEADERS = {"User-Agent": "Mozilla/5.0"}
DELAY = 2


# -------- ROBOTS.TXT CHECK --------
def is_allowed(url):
    try:
        rp = urllib.robotparser.RobotFileParser()
        robots_url = url + "/robots.txt"
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch("*", url)
    except:
        return False


# -------- FETCH DATA --------
def get_data(url):
    try:
        if not is_allowed(url):
            print(f"Scraping not allowed for {url}")
            return None

        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.text

    except Exception as e:
        print("Error fetching page:", e)
        return None


# -------- PARSER: HACKER NEWS --------
def parse_hn(html, keyword=None):
    soup = BeautifulSoup(html, "html.parser")
    data = []

    articles = soup.find_all("tr", class_="athing")

    for article in articles:
        try:
            title_tag = article.find("a")
            title = title_tag.text.strip()
            link = title_tag.get("href")

            next_row = article.find_next_sibling("tr")
            time_tag = next_row.find("span", class_="age")
            time_text = time_tag.text if time_tag else "N/A"

            if keyword and keyword.lower() not in title.lower():
                continue

            data.append({
                "title": title,
                "url": link,
                "time": time_text,
                "source": "Hacker News"
            })

        except:
            continue

    return data


# -------- PARSER: BBC --------
def parse_bbc(html, keyword=None):
    soup = BeautifulSoup(html, "html.parser")
    data = []

    articles = soup.select("h3")

    for article in articles:
        try:
            title = article.text.strip()

            if keyword and keyword.lower() not in title.lower():
                continue

            data.append({
                "title": title,
                "url": "N/A",
                "time": "N/A",
                "source": "BBC"
            })

        except:
            continue

    return data


# -------- SAVE CSV --------
def save_csv(data):
    try:
        with open("output.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["title", "url", "time", "source"])
            writer.writeheader()
            writer.writerows(data)

        print("Saved CSV: output.csv")

    except Exception as e:
        print("Error saving CSV:", e)


# -------- SAVE JSON --------
def save_json(data):
    try:
        with open("output.json", "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        print("Saved JSON: output.json")

    except Exception as e:
        print("Error saving JSON:", e)


# -------- MAIN --------
def main():
    print("=== Web Scraper for Headlines ===\n")

    print("Choose source:")
    print("1. Hacker News")
    print("2. BBC News")
    print("3. Both")

    choice = input("Enter choice (1/2/3): ")

    keyword = input("Enter keyword filter (press Enter for none): ")
    if keyword == "":
        keyword = None

    all_data = []

    # Hacker News
    if choice == "1" or choice == "3":
        url = "https://news.ycombinator.com/"
        html = get_data(url)

        if html:
            data = parse_hn(html, keyword)
            all_data.extend(data)

        time.sleep(DELAY)

    # BBC News
    if choice == "2" or choice == "3":
        url = "https://www.bbc.com/news"
        html = get_data(url)

        if html:
            data = parse_bbc(html, keyword)
            all_data.extend(data)

        time.sleep(DELAY)

    print(f"\nTotal headlines collected: {len(all_data)}\n")

    for item in all_data[:10]:
        print(item)

    save_csv(all_data)
    save_json(all_data)


# -------- RUN --------
if __name__ == "__main__":
    main()
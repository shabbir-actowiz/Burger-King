from typing import List

import requests
from lxml import html

from db import create_database, create_table, get_connection, insert_data
from model import StoreRecord

BASE_URL = "https://stores.burgerking.in"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Language": "en-US,en;q=0.9",
}


def extract_details(page) -> List[dict]:
    sections = page.xpath("//div[@class='store-info-box']")
    result = []

    for section in sections:
        links = section.xpath('.//a[@title]/@href')
        spans = section.xpath('.//div[@class="info-text"]/span')
        if not spans:
            continue

        texts = [span.text_content().strip() for span in spans]
        addr = ' '.join(texts[:2]) if len(texts) >= 2 else (texts[0] if texts else None)
        state = texts[2] if len(texts) >= 3 else None
        numbers = section.xpath('.//a[starts-with(@href, "tel:")]/@href') or []
        timings = section.xpath('normalize-space(.//li[@class="outlet-timings"]//span/text())')

        store = StoreRecord(
            link=links[0] if links else None,
            address=addr,
            state=state,
            phone=numbers[0] if numbers else None,
            time=timings,
        )

        record = store.as_dict()
        result.append(record)
        print(record)

    return result


def fetch_stores() -> None:
    connection = get_connection()
    cursor = connection.cursor()

    try:
        create_database(cursor)
        create_table(cursor)

        page = 1
        while True:
            response = requests.get(f"{BASE_URL}/?page={page}", headers=HEADERS)
            if response.status_code != 200:
                print(f"Stopped: unexpected status code {response.status_code}")
                break

            root = html.fromstring(response.content)
            if root.xpath("//span[@class='causion-icon']"):
                print(f"Total pages scraped: {page}")
                print("No more pages to fetch")
                break

            data = extract_details(root)
            if not data:
                print(f"No store data found on page {page}. Stopping.")
                break

            insert_data(cursor, data)
            connection.commit()
            page += 1

    except Exception as error:
        print("Error during scraping:", error)
    finally:
        cursor.close()
        connection.close()


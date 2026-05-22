from request import request
from lxml import html
import json
from db import *

create_database()
create_url_table()
create_product_table()


def get_all_urls():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT cat_url FROM cat_url_table")
    urls = [row[0] for row in cursor.fetchall()]

    cursor.close()
    conn.close()
    return urls


def safe_join(val):
    """Convert list/dict to string safely for MySQL"""
    if isinstance(val, list):
        return ", ".join(val)
    if isinstance(val, dict):
        return json.dumps(val)
    return val


def process_itemlist(data, category_url):
    items = data.get("itemListElement", [])

    for i in items:
        item = i.get("item", {})

        name = item.get("name")
        url = item.get("url")
        image = safe_join(item.get("image"))

        offers = item.get("offers", {})

        # sometimes offers is list
        if isinstance(offers, list):
            offers = offers[0] if offers else {}

        price = offers.get("price")
        availability = offers.get("availability")

        if name and url:
            insert_product(
                name,
                url,
                image,
                price,
                availability,
                category_url
            )

            print("Inserted:", name)


urls = get_all_urls()
print("Total categories:", len(urls))


for category_url in urls:

    html_data = request(category_url)

    if not html_data:
        continue

    tree = html.fromstring(html_data)

    scripts = tree.xpath(
        "//script[@type='application/ld+json' and contains(text(),'ItemList')]/text()"
    )

    for s in scripts:
        try:
            s = s.strip()

            data = json.loads(s)

            # sometimes JSON-LD is list
            if isinstance(data, list):
                for d in data:
                    process_itemlist(d, category_url)
            else:
                process_itemlist(data, category_url)

        except Exception as e:
            print("JSON-LD parse error:", e)
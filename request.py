import requests as re
import json


# -------------------------------
# CATEGORY PATH BUILDER
# -------------------------------
def build_category_path(url):
    if "3m-mro-essentials" in url:
        return "Shop & Hangar Supplies;3M MRO Essentials"

    parts = url.strip("/").split("/")[-2:]
    return ";".join([p.replace("-", " ").title() for p in parts])


# -------------------------------
# SAFE API FETCH
# -------------------------------
def fetch_all_products(category_path):
    offset = 0
    limit = 12
    all_items = []

    while True:
        payload = {
            "context": {
                "apiKeys": ["klevu-173860548023217884"]
            },
            "recordQueries": [
                {
                    "id": "productList",
                    "typeOfRequest": "CATNAV",
                    "settings": {
                        "query": {
                            "term": "*",
                            "categoryPath": category_path
                        },
                        "typeOfRecords": ["KLEVU_PRODUCT"],
                        "offset": offset,
                        "limit": limit,
                        "typeOfSearch": "AND"
                    }
                }
            ]
        }

        headers = {
            "content-type": "application/json",
            "origin": "https://skygeek.com",
            "referer": "https://skygeek.com/",
            "user-agent": "Mozilla/5.0",
            "x-klevu-api-key": "klevu-173860548023217884",
            "x-klevu-integration-type": "jsv2",
            "x-klevu-integration-version": "2.13.1",
        }

        res = re.post(
            "https://eucs34v2.ksearchnet.com/cs/v2/search",
            headers=headers,
            json=payload
        )

        try:
            data = res.json()
        except Exception:
            print("Invalid JSON response")
            break

        # -------------------------------
        # SAFE RESPONSE HANDLING
        # -------------------------------
        query_results = None

        if isinstance(data, dict):
            if "data" in data and isinstance(data["data"], dict):
                query_results = data["data"].get("queryResults")

            if not query_results:
                query_results = data.get("queryResults")

        if not query_results:
            print(" No queryResults for:", category_path)
            break

        if not query_results:
            print("No queryResults found")
            break

        records = query_results[0].get("records", [])

        if not records:
            break

        # -------------------------------
        # NORMALIZE PRODUCTS
        # -------------------------------
        for p in records:
            all_items.append({
                "item": {
                    "name": p.get("name"),
                    "url": p.get("url"),
                    "image": p.get("image"),
                    "offers": {
                        "price": p.get("price"),
                        "availability": p.get("availability")
                    }
                }
            })

        print (all_items)
        offset += limit

    return all_items


# -------------------------------
# MAIN REQUEST FUNCTION
# -------------------------------
def request(url):
    headers = {
        "accept": "text/html,application/xhtml+xml",
        "user-agent": "Mozilla/5.0"
    }

    response = re.get(url, headers=headers)

    if response.status_code != 200:
        print("Page error:", response.status_code)
        return None

    html_text = response.text

    # -------------------------------
    # CATEGORY PAGE LOGIC
    # -------------------------------
    if "shop-hangar-supplies" in url:

        category_path = build_category_path(url)
        print("CATEGORY:", category_path)

        all_items = fetch_all_products(category_path)

        print("TOTAL PRODUCTS:", len(all_items))

        fake_jsonld = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": all_items
        }

        injection = f"""
<script type="application/ld+json">
{json.dumps(fake_jsonld)}
</script>
"""

        return html_text + injection

    return html_text
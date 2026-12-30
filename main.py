import csv
import re
from multiprocessing import Pool
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

headers = {"User-Agent": "Mozilla/5.0"}


def fetch_logo(website):
    website_name = website.split(".")[0]
    url = f"https://{website}"

    found_logos = []
    error = None

    try:
        page = requests.get(url, headers=headers, timeout=5)
        page.raise_for_status()

        soup = BeautifulSoup(page.content, "html.parser")

        for img in soup.find_all("img"):
            src = img.get("src")
            alt = img.get("alt")

            if isinstance(src, str) and (
                re.search(r"logo", src, re.IGNORECASE)
                or (isinstance(alt, str) and re.search(r"logo", alt, re.IGNORECASE))
            ):
                found_logos.append(
                    {
                        "website": website_name,
                        "logo_url": urljoin(page.url, src),
                    }
                )
                break

    except requests.exceptions.RequestException as err:
        error = {"website": website, "error": str(err)}

    return found_logos, error


if __name__ == "__main__":
    with open("websites.csv") as sites:
        websites = [site.strip() for site in sites if site.strip()]

    failed_websites = []
    images = []

    with Pool(processes=4) as pool:
        for i, (found, error) in enumerate(
            pool.imap_unordered(fetch_logo, websites), 1
        ):
            images.extend(found)
            if error:
                failed_websites.append(error)

            print(f"[{i}/{len(websites)}] Now checking {websites[i]}.")

    with open("url_logos.csv", "w", newline="") as urls:
        writer = csv.DictWriter(urls, fieldnames=["website", "logo_url"])
        writer.writeheader()
        writer.writerows(images)

    print(f"Saved {len(images)} logos. Failed: {len(failed_websites)}")

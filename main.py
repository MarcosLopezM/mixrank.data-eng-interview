import csv
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

headers = {"User-Agent": "Mozilla/5.0"}
failed_websites = []
images = []

with open("websites.csv") as websites:
    for line in websites:
        website = line.strip()
        website_name = website.split(".")[0]
        print(f"Checking {website_name}")

        if not website:
            continue

        url = f"https://{website}"

        try:
            page = requests.get(url, headers=headers, timeout=5)
            page.raise_for_status()

            soup = BeautifulSoup(page.content, "html.parser")

            for img in soup.find_all("img"):
                src = img.get("src")
                alt = img.get("alt")

                if (
                    isinstance(src, str) and re.search(r"logo", src, re.IGNORECASE)
                ) or (isinstance(src, str) and re.search(r"logo", src, re.IGNORECASE)):
                    images.append(
                        {
                            "website": website_name,
                            "logo_url": urljoin(page.url, src),
                        }
                    )

        except requests.exceptions.HTTPError as errh:
            failed_websites.append({"website": website, "error": errh})
        except requests.exceptions.ConnectionError as errc:
            failed_websites.append({"website": website, "error": errc})
        except requests.exceptions.Timeout as errt:
            failed_websites.append({"website": website, "error": errt})
        except requests.exceptions.RequestException as err:
            failed_websites.append({"website": website, "error": err})

        time.sleep(1)


with open("url_logos.csv", "w") as urls:
    writer = csv.DictWriter(urls, fieldnames=["website", "logo_url"])
    writer.writeheader()
    writer.writerows(images)

import requests

with open("websites.csv", "r") as webs:
    for web in webs:
        re = requests.get(web)

        if re.status_code == "200":
            continue
        else:
            pass

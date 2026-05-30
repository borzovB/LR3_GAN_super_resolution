import requests

API_KEY = "YOUR_API_KEY"

url = "https://api.pexels.com/v1/search"

headers = {
    "Authorization": API_KEY
}

params = {
    "query": "cat",
    "per_page": 50,
    "page": 1
}

response = requests.get(url, headers=headers, params=params)

print("STATUS CODE:", response.status_code)
print(response.text[:300])

if response.status_code == 200:
    data = response.json()

    for i, photo in enumerate(data["photos"]):
        img_url = photo["src"]["original"]
        img_data = requests.get(img_url).content

        with open(f"img_{i}.jpg", "wb") as f:
            f.write(img_data)
else:
    print("Ошибка запроса")
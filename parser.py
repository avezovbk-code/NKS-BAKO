import requests

url = "https://eticket.railway.uz/api/v1/handbook/trains"

headers = {
    "Accept": "application/json",
    "Accept-Language": "uz",
    "Authorization": "Bearer eyJhbGciOiJIUzM4NCIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3ODI1NTM3MjUsImlhdCI6MTc4MjU1MDEyNSwiaWQiOiIyMzdjZTQ3MS01MjliLTQ2NjMtOTdkOC1kMThmMDhmZjk5ZGUiLCJsZ3R5cGUiOiJHb29nbGUiLCJyb2xlcyI6WyJVU0VSIl0sInNzb2lkIjoiZTdlMTJmMWEtNmIzNC00YzUzLWE2YzEtNjE2YmJkOTU3ZTU0Iiwic3ViIjoiZ29vZ2xlXzEwMzkzMTc4OTg0NDc5ODQwMzI0MyJ9.pZU4CMPCKgLihhAelQ4SduzOtGSEpqAGVNnj8uR9gnWgOHirFBgXqAAhaleL0POM",
    "Content-Type": "application/json",
    "Origin": "https://eticket.railway.uz",
    "Referer": "https://eticket.railway.uz/uz/pages/cars-page",
    "X-XSRF-TOKEN": "1695a8fb-1608-433a-8f6a-65a65c3e4abb",
    "device-type": "BROWSER"
}

cookies = {
    "XSRF-TOKEN": "1695a8fb-1608-433a-8f6a-65a65c3e4abb"
}

payload = {
    "depDate": "2026-07-24",
    "depStationCode": "2900000",
    "arvStationCode": "2900970",
    "trainNumber": "054Ф",
    "trainId": None
}

r = requests.post(url, headers=headers, cookies=cookies, json=payload)

data = r.json()
train = data["data"]["train"]

print("Поезд:", train["number"])
print("Маршрут:", train["route"]["depStationName"], "->", train["route"]["arvStationName"])

for group in train["carGroup"]:
    print("\nТип:", group["typeShow"])
    print("Цена:", group["tariff"], "сум")

    for car in group["cars"]:
        print("Вагон:", car["number"])
        print("Свободно:", len(car["places"]))
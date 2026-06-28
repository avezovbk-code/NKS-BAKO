import requests
import asyncio
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command

BOT_TOKEN = "8288154648:AAGzmZC8dRoe5E5eZk2zQFX8jQaeaHCB_pU"
CHAT_ID = "529825623"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

URL = "https://eticket.railway.uz/api/v1/handbook/trains"

HEADERS = {
    "Accept": "application/json",
    "Accept-Language": "uz",
    "Authorization": "Bearer eyJhbGciOiJIUzM4NCIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3ODI1NTM3MjUsImlhdCI6MTc4MjU1MDEyNSwiaWQiOiIyMzdjZTQ3MS01MjliLTQ2NjMtOTdkOC1kMThmMDhmZjk5ZGUiLCJsZ3R5cGUiOiJHb29nbGUiLCJyb2xlcyI6WyJVU0VSIl0sInNzb2lkIjoiZTdlMTJmMWEtNmIzNC00YzUzLWE2YzEtNjE2YmJkOTU3ZTU0Iiwic3ViIjoiZ29vZ2xlXzEwMzkzMTc4OTg0NDc5ODQwMzI0MyJ9.pZU4CMPCKgLihhAelQ4SduzOtGSEpqAGVNnj8uR9gnWgOHirFBgXqAAhaleL0POM",
    "Content-Type": "application/json",
    "Origin": "https://eticket.railway.uz",
    "Referer": "https://eticket.railway.uz/uz/pages/cars-page",
    "X-XSRF-TOKEN": "1695a8fb-1608-433a-8f6a-65a65c3e4abb",
    "device-type": "BROWSER"
}

COOKIES = {
    "XSRF-TOKEN": "1695a8fb-1608-433a-8f6a-65a65c3e4abb"
}

CITIES = {
    "Ташкент": "2900000",
    "Самарканд": "2900700",
    "Бухара": "2900800",
    "Навои": "2900850",
    "Джизак": "2900400",
    "Гулистан": "2900300",
    "Андижан": "2900600",
    "Фергана": "2900550",
    "Наманган": "2900650",
    "Карши": "2900900",
    "Термез": "2901000",
    "Ургенч": "2900940",
    "Нукус": "2900970",
    "Сырдарья": "2900350"
}

active_routes = []
monitoring = False
sent_places = set()


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Команды:\n"
        "/addroute ГОРОД1 ГОРОД2 ДАТА ТИП\n"
        "Пример:\n"
        "/addroute Ташкент Нукус 24/07/26 Купе\n\n"
        "/routes\n"
        "/remove НОМЕР\n"
        "/startcheck\n"
        "/stop\n"
        "/reset"
    )


@dp.message(Command("addroute"))
async def add_route(message: Message):
    if len(active_routes) >= 5:
        await message.answer("Максимум 5 маршрутов")
        return

    parts = message.text.split()

    if len(parts) < 5:
        await message.answer(
            "Пример:\n/addroute Ташкент Нукус 24/07/26 Купе"
        )
        return

    dep = parts[1]
    arr = parts[2]
    date_raw = parts[3]
    wagon = parts[4]

    if dep not in CITIES or arr not in CITIES:
        await message.answer("Город не найден")
        return

    try:
        date = datetime.strptime(date_raw, "%d/%m/%y").strftime("%Y-%m-%d")
    except:
        await message.answer("Дата: dd/mm/yy")
        return

    route = {
        "dep": dep,
        "arr": arr,
        "depCode": CITIES[dep],
        "arrCode": CITIES[arr],
        "date": date,
        "wagon": wagon,
        "trainNumber": "054Ф"
    }

    active_routes.append(route)

    await message.answer(
        f"Добавлен маршрут:\n"
        f"{dep} → {arr}\n"
        f"{date_raw}\n"
        f"{wagon}"
    )


@dp.message(Command("routes"))
async def show_routes(message: Message):
    if not active_routes:
        await message.answer("Маршрутов нет")
        return

    text = ""

    for i, route in enumerate(active_routes, start=1):
        text += (
            f"{i}. {route['dep']} → {route['arr']} | "
            f"{route['date']} | {route['wagon']}\n"
        )

    await message.answer(text)


@dp.message(Command("remove"))
async def remove_route(message: Message):
    parts = message.text.split()

    if len(parts) < 2:
        await message.answer("Пример: /remove 2")
        return

    try:
        index = int(parts[1]) - 1

        if 0 <= index < len(active_routes):
            removed = active_routes.pop(index)
            await message.answer(
                f"Удален:\n{removed['dep']} → {removed['arr']}"
            )
        else:
            await message.answer("Неверный номер")

    except:
        await message.answer("Ошибка")


@dp.message(Command("reset"))
async def reset_routes(message: Message):
    active_routes.clear()
    sent_places.clear()
    await message.answer("Все маршруты очищены")


@dp.message(Command("startcheck"))
async def start_check(message: Message):
    global monitoring

    if not active_routes:
        await message.answer("Сначала добавь маршруты")
        return

    monitoring = True
    await message.answer("Мониторинг запущен 🚆")
    asyncio.create_task(check_tickets())


@dp.message(Command("stop"))
async def stop_check(message: Message):
    global monitoring
    monitoring = False
    await message.answer("Мониторинг остановлен ⛔")


async def check_tickets():
    global monitoring

    while monitoring:
        for route in active_routes:
            payload = {
                "depDate": route["date"],
                "depStationCode": route["depCode"],
                "arvStationCode": route["arrCode"],
                "trainNumber": route["trainNumber"],
                "trainId": None
            }

            r = requests.post(
                URL,
                headers=HEADERS,
                cookies=COOKIES,
                json=payload
            )

            if r.status_code == 200:
                data = r.json()
                train = data["data"]["train"]

                for group in train["carGroup"]:
                    if group["typeShow"] == route["wagon"]:
                        for car in group["cars"]:
                            for place in car["places"]:
                                unique = (
                                    f"{route['dep']}-"
                                    f"{route['arr']}-"
                                    f"{car['number']}-"
                                    f"{place}"
                                )

                                if unique not in sent_places:
                                    sent_places.add(unique)

                                    await bot.send_message(
                                        CHAT_ID,
                                        f"🚆 Новый билет!\n"
                                        f"{route['dep']} → {route['arr']}\n"
                                        f"Дата: {route['date']}\n"
                                        f"Тип: {group['typeShow']}\n"
                                        f"Вагон: {car['number']}\n"
                                        f"Место: {place}\n"
                                        f"Цена: {group['tariff']} сум"
                                    )

        print("Проверил все маршруты...")
        await asyncio.sleep(10)


async def main():
    await dp.start_polling(bot)


asyncio.run(main())
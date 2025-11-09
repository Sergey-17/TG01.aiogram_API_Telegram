import asyncio
import aiohttp
import sys
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils.token import TokenValidationError

try:
    from config import BOT_TOKEN
except ValueError as e:
    print(f"❌ Ошибка конфигурации: {e}")
    sys.exit(1)

# Инициализация бота и диспетчера
try:
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
except TokenValidationError:
    print("❌ Ошибка: Невалидный BOT_TOKEN!")
    print("Пожалуйста, проверьте токен в файле .env")
    print("Получить токен можно у @BotFather в Telegram")
    sys.exit(1)


async def get_weather(city: str = "Moscow") -> str:
    """
    Получает погоду с бесплатного API Open-Meteo
    """
    try:
        # Сначала получаем координаты города через геокодинг API
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {
            "name": city,
            "count": 1,
            "language": "ru",
            "format": "json"
        }
        
        async with aiohttp.ClientSession() as session:
            # Получаем координаты города
            async with session.get(geocoding_url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as geo_response:
                if geo_response.status != 200:
                    return f"❌ Не удалось найти город '{city}'"
                
                geo_data = await geo_response.json()
                if not geo_data.get('results') or len(geo_data['results']) == 0:
                    return f"❌ Город '{city}' не найден. Попробуйте указать город на английском или уточнить название."
                
                location = geo_data['results'][0]
                city_name = location.get('name', city)
                latitude = location['latitude']
                longitude = location['longitude']
                
                # Получаем текущую погоду по координатам
                weather_url = "https://api.open-meteo.com/v1/forecast"
                weather_params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                    "timezone": "auto",
                    "forecast_days": 1
                }
                
                async with session.get(weather_url, params=weather_params, timeout=aiohttp.ClientTimeout(total=10)) as weather_response:
                    if weather_response.status != 200:
                        return f"❌ Не удалось получить данные о погоде (код: {weather_response.status})"
                    
                    weather_data = await weather_response.json()
                    current = weather_data['current']
                    
                    temp = current['temperature_2m']
                    feels_like = current['apparent_temperature']
                    humidity = current['relative_humidity_2m']
                    wind_speed = current['wind_speed_10m']
                    weather_code = current['weather_code']
                    
                    # Преобразуем код погоды в описание
                    weather_descriptions = {
                        0: "☀️ Ясно",
                        1: "🌤 Малооблачно",
                        2: "⛅ Переменная облачность",
                        3: "☁️ Пасмурно",
                        45: "🌫 Туман",
                        48: "🌫 Туман с изморозью",
                        51: "🌦 Легкая морось",
                        53: "🌦 Умеренная морось",
                        55: "🌦 Сильная морось",
                        56: "🌦 Легкая ледяная морось",
                        57: "🌦 Сильная ледяная морось",
                        61: "🌧 Небольшой дождь",
                        63: "🌧 Умеренный дождь",
                        65: "🌧 Сильный дождь",
                        66: "🌧 Легкий ледяной дождь",
                        67: "🌧 Сильный ледяной дождь",
                        71: "🌨 Небольшой снег",
                        73: "🌨 Умеренный снег",
                        75: "🌨 Сильный снег",
                        77: "🌨 Снежные зерна",
                        80: "🌦 Небольшой ливень",
                        81: "🌦 Умеренный ливень",
                        82: "🌦 Сильный ливень",
                        85: "🌨 Небольшой снегопад",
                        86: "🌨 Сильный снегопад",
                        95: "⛈ Гроза",
                        96: "⛈ Гроза с градом",
                        99: "⛈ Сильная гроза с градом"
                    }
                    
                    description = weather_descriptions.get(weather_code, "❓ Неизвестно")
                    
                    weather_text = (
                        f"🌤 Погода в {city_name}\n\n"
                        f"🌡 Температура: {temp}°C\n"
                        f"🤔 Ощущается как: {feels_like}°C\n"
                        f"💧 Влажность: {humidity}%\n"
                        f"💨 Ветер: {wind_speed} км/ч\n"
                        f"📝 {description}"
                    )
                    return weather_text
                    
    except (asyncio.TimeoutError, aiohttp.ServerTimeoutError):
        return "⏱ Превышено время ожидания ответа от сервера. Попробуйте позже."
    except aiohttp.ClientError as e:
        return f"❌ Ошибка подключения к серверу погоды: {str(e)}"
    except KeyError as e:
        return f"❌ Неожиданный формат данных от API. Попробуйте другой город."
    except Exception as e:
        return f"❌ Ошибка при получении погоды: {str(e)}"


@dp.message(Command("pogoda"))
async def cmd_pogoda(message: types.Message):
    """
    Обработчик команды /pogoda
    """
    # Извлекаем город из текста сообщения, если указан
    args = message.text.split()[1:] if len(message.text.split()) > 1 else []
    city = " ".join(args) if args else "Благовещенск"
    
    # Отправляем сообщение о загрузке
    loading_msg = await message.answer("⏳ Загружаю данные о погоде...")
    
    # Получаем погоду
    weather_info = await get_weather(city)
    
    # Обновляем сообщение с результатом
    await loading_msg.edit_text(weather_info)


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """
    Обработчик команды /start
    """
    await message.answer(
        "👋 Привет! Я бот для получения погоды.\n\n"
        "Используй команду /pogoda для получения погоды в Благовещенске\n"
        "Или укажи город: /pogoda Хабаровск"
    )


async def main():
    """
    Главная функция для запуска бота
    """
    print("Бот запущен...")
    await dp.start_polling(bot, skip_updates=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")


from datetime import date, timedelta
import requests

# Number of days before the photo date that the weather is averaged over.
AVERAGE_DAYS = 14

# Free Open-Meteo APIs; no API key needed. The forecast API only serves roughly the
# last 3 months, so older periods come from the historical archive API instead.
API_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_API_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_HISTORY_DAYS = 90


def _average(values):
    """Mean of the non-null values, or None when there are none."""
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def weather_period(photo_date=None):
    """(first day, last day) of the AVERAGE_DAYS days before photo_date (default today).
    The photo day itself is not included."""
    photo_date = photo_date or date.today()
    return photo_date - timedelta(days=AVERAGE_DAYS), photo_date - timedelta(days=1)


def get_weather(lat, lon, photo_date=None):
    """
    Average weather at (lat, lon) over the AVERAGE_DAYS days before photo_date
    (default today): (humidity %, temperature °C, sunshine hours per day),
    each rounded to 1 decimal.
    """
    start, end = weather_period(photo_date)
    if start < date.today() - timedelta(days=FORECAST_HISTORY_DAYS):
        url = ARCHIVE_API_URL
    else:
        url = API_URL
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,sunshine_duration",
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "timezone": "Asia/Colombo",
    }
    response = requests.get(url, params=params, timeout=20)
    data = response.json()

    hourly = data.get("hourly") if isinstance(data, dict) else None
    if not hourly or not hourly.get("time"):
        reason = data.get("reason", data) if isinstance(data, dict) else data
        raise RuntimeError(f"Open-Meteo returned no hourly weather data ({reason})")

    humidity = _average(hourly.get("relative_humidity_2m", []))
    temperature = _average(hourly.get("temperature_2m", []))
    sunshine_seconds = [s for s in hourly.get("sunshine_duration", []) if s is not None]
    if humidity is None or temperature is None or not sunshine_seconds:
        raise RuntimeError("Open-Meteo returned hourly data, but humidity, temperature "
                           "or sunshine values are all missing")
    sunshine_hours = sum(sunshine_seconds) / 3600 / AVERAGE_DAYS

    return round(humidity, 1), round(temperature, 1), round(sunshine_hours, 1)


if __name__ == "__main__":
    lat, lon = 6.4679318, 80.2960776  # Hedigalla
    start, end = weather_period()
    humidity, temperature, sunshine_hours = get_weather(lat, lon)
    print(f"Hedigalla — average of {start} to {end}:")
    print(f"Humidity: {humidity}%")
    print(f"Temperature: {temperature}°C")
    print(f"Sunshine: {sunshine_hours} h/day")

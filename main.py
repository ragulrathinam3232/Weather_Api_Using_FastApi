from fastapi import FastAPI, HTTPException, Request
from cachetools import TTLCache
import requests

app = FastAPI(title="Weather API Service", version="1.0")

# Cache: maxsize 100, TTL 10 minutes
cache = TTLCache(maxsize=100, ttl=600)

API_KEY = "03264aa4456c9445f012bbcc198a2366"  # Replace with your OpenWeatherMap API key
BASE_URL = "http://api.openweathermap.org/data/2.5"

def fetch_weather(endpoint, params):
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Weather service error: {e}")

# Current weather endpoint
@app.get("/weather/current")
def get_current_weather(location: str):
    cache_key = f"current_{location}"
    if cache_key in cache:
        return cache[cache_key]
    params = {"q": location, "appid": API_KEY, "units": "metric"}
    data = fetch_weather("weather", params)
    cache[cache_key] = data
    return data

# Forecast endpoint
@app.get("/weather/forecast")
def get_forecast(location: str, days: int = 3):
    if days < 1 or days > 7:
        raise HTTPException(status_code=400, detail="Days must be between 1 and 7")
    cache_key = f"forecast_{location}_{days}"
    if cache_key in cache:
        return cache[cache_key]
    params = {"q": location, "cnt": days, "appid": API_KEY, "units": "metric"}
    data = fetch_weather("forecast/daily", params)
    cache[cache_key] = data
    return data

# Location search endpoint
@app.get("/locations/search")
def search_location(q: str):
    params = {"q": q, "limit": 5, "appid": API_KEY}
    data = fetch_weather("geo/1.0/direct", params)
    return data

# Health check
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Weather API is running"}

# Logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    print(f"Response status: {response.status_code}")
    return response

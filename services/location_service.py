import httpx
from timezonefinder import TimezoneFinder
import pytz
from datetime import datetime
from typing import Dict, Any, Optional
from models.weather_models import LocationModel

tf = TimezoneFinder()


async def get_location_details(query: str) -> Optional[LocationModel]:
    # Basic Lat/Lon check
    if "," in query:
        try:
            lat_str, lon_str = query.split(",")
            lat, lon = float(lat_str), float(lon_str)
            return await get_location_from_coords(lat, lon)
        except ValueError:
            pass

    # City Name search using Nominatim
    url = f"https://nominatim.openstreetmap.org/search?q={query}&format=json&limit=1&addressdetails=1"
    headers = {"User-Agent": "WeatherstackReplacementAPI/1.0"}

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200 and response.json():
            data = response.json()[0]
            lat = float(data["lat"])
            lon = float(data["lon"])
            address = data.get("address", {})

            return await get_location_from_coords(
                lat,
                lon,
                name=address.get("city")
                or address.get("town")
                or address.get("village")
                or data["display_name"].split(",")[0],
                country=address.get("country", ""),
                region=address.get("state") or address.get("region", ""),
            )

    return None


async def get_location_from_coords(
    lat: float, lon: float, name: str = None, country: str = None, region: str = None
) -> LocationModel:
    timezone_id = tf.timezone_at(lng=lon, lat=lat) or "UTC"
    tz = pytz.timezone(timezone_id)
    now = datetime.now(tz)

    utc_offset = now.strftime("%z")
    # Convert +HHMM to H.M format if needed, but Weatherstack uses "-5.0"
    offset_hours = now.utcoffset().total_seconds() / 3600

    # If name/country/region not provided, we might need a reverse geocode
    if not name:
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
        headers = {"User-Agent": "WeatherstackReplacementAPI/1.0"}
        async with httpx.AsyncClient() as client:
            res = await client.get(url, headers=headers)
            if res.status_code == 200:
                data = res.json()
                address = data.get("address", {})
                name = (
                    address.get("city")
                    or address.get("town")
                    or address.get("village")
                    or "Unknown"
                )
                country = address.get("country", "Unknown")
                region = address.get("state") or address.get("region", "Unknown")

    return LocationModel(
        name=name or "Unknown",
        country=country or "Unknown",
        region=region or "Unknown",
        lat=str(round(lat, 3)),
        lon=str(round(lon, 3)),
        timezone_id=timezone_id,
        localtime=now.strftime("%Y-%m-%d %H:%M"),
        localtime_epoch=int(now.timestamp()),
        utc_offset=f"{offset_hours:.1f}",
    )


async def get_autocomplete_suggestions(query: str) -> list:
    url = f"https://nominatim.openstreetmap.org/search?q={query}&format=json&limit=10&addressdetails=1"
    headers = {"User-Agent": "WeatherstackReplacementAPI/1.0"}

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            suggestions = []
            for item in data:
                address = item.get("address", {})
                lat = float(item["lat"])
                lon = float(item["lon"])
                timezone_id = tf.timezone_at(lng=lon, lat=lat) or "UTC"
                tz = pytz.timezone(timezone_id)
                now = datetime.now(tz)
                offset_hours = now.utcoffset().total_seconds() / 3600

                from models.weather_models import AutocompleteLocation

                suggestions.append(
                    AutocompleteLocation(
                        id=int(item["place_id"]),
                        name=address.get("city")
                        or address.get("town")
                        or address.get("village")
                        or item["display_name"].split(",")[0],
                        country=address.get("country", ""),
                        region=address.get("state") or address.get("region", ""),
                        lat=str(round(lat, 3)),
                        lon=str(round(lon, 3)),
                        timezone_id=timezone_id,
                        utc_offset=f"{offset_hours:.1f}",
                    )
                )
            return suggestions
    return []

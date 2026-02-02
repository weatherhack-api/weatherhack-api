from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Union


class RequestModel(BaseModel):
    type: str
    query: str
    language: str
    unit: str


class LocationModel(BaseModel):
    name: str
    country: str
    region: str
    lat: str
    lon: str
    timezone_id: str
    localtime: str
    localtime_epoch: int
    utc_offset: str


class AstroModel(BaseModel):
    sunrise: str
    sunset: str
    moonrise: str
    moonset: str
    moon_phase: str
    moon_illumination: int


class AirQualityModel(BaseModel):
    co: str
    no2: str
    o3: str
    so2: str
    pm2_5: str
    pm10: str
    us_epa_index: str = Field(alias="us-epa-index")
    gb_defra_index: str = Field(alias="gb-defra-index")

    class Config:
        populate_by_name = True


class CurrentWeatherModel(BaseModel):
    observation_time: str
    temperature: int
    weather_code: int
    weather_icons: List[str]
    weather_descriptions: List[str]
    wind_speed: int
    wind_degree: int
    wind_dir: str
    pressure: int
    precip: float
    humidity: int
    cloudcover: int
    feelslike: int
    uv_index: int
    visibility: int
    is_day: str
    astro: Optional[AstroModel] = None
    air_quality: Optional[AirQualityModel] = None


class HourlyWeatherModel(BaseModel):
    time: str
    temperature: int
    wind_speed: int
    wind_degree: int
    wind_dir: str
    weather_code: int
    weather_icons: List[str]
    weather_descriptions: List[str]
    precip: float
    humidity: int
    visibility: int
    pressure: int
    cloudcover: int
    heatindex: int
    dewpoint: int
    windchill: int
    windgust: int
    feelslike: int
    chanceofrain: int
    chanceofremdry: int
    chanceofwindy: int
    chanceofovercast: int
    chanceofsunshine: int
    chanceoffrost: int
    chanceofhightemp: int
    chanceoffog: int
    chanceofsnow: int
    chanceofthunder: int
    uv_index: int


class HistoricalDayModel(BaseModel):
    date: str
    date_epoch: int
    astro: AstroModel
    mintemp: int
    maxtemp: int
    avgtemp: int
    totalsnow: float
    sunhour: float
    uv_index: int
    hourly: Optional[List[HourlyWeatherModel]] = None


class WeatherResponse(BaseModel):
    request: RequestModel
    location: LocationModel
    current: Optional[CurrentWeatherModel] = None
    historical: Optional[Dict[str, HistoricalDayModel]] = None
    forecast: Optional[Dict[str, HistoricalDayModel]] = None


class AutocompleteLocation(BaseModel):
    id: int
    name: str
    country: str
    region: str
    lat: str
    lon: str
    timezone_id: str
    utc_offset: str


class AutocompleteResponse(BaseModel):
    request: Dict[str, str]
    locations: List[AutocompleteLocation]


class ErrorDetail(BaseModel):
    code: int
    type: str
    info: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail

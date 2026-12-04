"""MET Norway's forecast, turned into the mornings, afternoons and evenings of a plan.

Locationforecast 2.0 "compact" answers with a time series in UTC: an entry every hour for the next two and a half
days or so, then one every six hours, up to about nine days ahead. Each entry has the temperature and the wind at
that instant, and for the period after it a summary (a symbol such as `lightrain_day`) and the precipitation:
`next_1_hours`, `next_6_hours`. Near the switch, the hourly entries carry `next_1_hours` only, and the six-hourly
ones carry `next_6_hours` only.

So `hourly()` first makes one value per hour, each from the shortest period that covers that hour, and `day_part()`
then reads one part of one local day from those hours. Everything here is plain arithmetic on the data the service
sent: no model is involved, and every figure a plan quotes comes from here.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone, tzinfo
from typing import Any

#: The parts of a day a plan has, in the city's local time: (name, first hour, the hour it ends).
DAY_PARTS: tuple[tuple[str, int, int], ...] = (
    ("morning", 6, 12),
    ("afternoon", 12, 18),
    ("evening", 18, 23),
)

#: A part this wet (millimetres over the part) counts as wet even when no hour's symbol says rain.
WET_MM = 0.2
#: Wind from this speed (metres per second, about 36 km/h) makes a part windy.
WINDY_MS = 10.0

#: MET's symbols that need no assembling into words.
_PLAIN_SYMBOLS = {
    "clearsky": "clear sky",
    "fair": "fair",
    "partlycloudy": "partly cloudy",
    "cloudy": "cloudy",
    "fog": "fog",
}
_WET_WORDS = ("rain", "sleet", "snow")


@dataclass(frozen=True)
class Hour:
    """One hour of the forecast. `precipitation` is that hour's share of its period's amount, in mm."""

    temperature: float | None
    wind: float | None
    symbol: str
    precipitation: float | None


@dataclass(frozen=True)
class PartForecast:
    """The forecast for one part of one local day."""

    part: str
    low: float | None
    high: float | None
    precipitation: float
    conditions: str
    wet: bool
    wind: float | None

    @property
    def windy(self) -> bool:
        return self.wind is not None and self.wind >= WINDY_MS

    def temperatures(self) -> str:
        """"4 to 7°C", or "5°C" when the part has one reading, or "" when it has none."""
        if self.low is None or self.high is None:
            return ""
        low, high = round(self.low), round(self.high)
        return f"{low}°C" if low == high else f"{low} to {high}°C"

    def line(self) -> str:
        """The part in a few words, for `data`: "6 to 8°C, light rain, 1.2 mm, wind up to 7 m/s"."""
        words = [self.temperatures(), self.conditions,
                 f"{self.precipitation:.1f} mm" if self.precipitation >= 0.05 else "dry"]
        if self.wind is not None:
            words.append(f"wind up to {round(self.wind)} m/s")
        return ", ".join(word for word in words if word)


def parse_time(text: Any) -> datetime | None:
    """A timestamp from the forecast ("2026-12-03T20:00:00Z") as an aware UTC datetime, or None."""
    if not isinstance(text, str):
        return None
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def _inside(data: Any, *keys: str) -> Any:
    """`data[k1][k2]...`, or None as soon as one level is missing or is not a mapping."""
    for key in keys:
        if not isinstance(data, Mapping):
            return None
        data = data.get(key)
    return data


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def hourly(timeseries: Any) -> dict[datetime, Hour]:
    """The forecast as one `Hour` per UTC hour, from the `timeseries` list of a compact answer.

    An entry with `next_1_hours` covers its own hour. One with only `next_6_hours` covers the hours up to the next
    entry (six at most), so the switch from hourly to six-hourly entries leaves no gap and counts no rain twice.
    The last entry, an instant with no period after it, covers nothing. Anything malformed is skipped, never
    guessed at.
    """
    entries = []
    for entry in timeseries if isinstance(timeseries, list) else []:
        moment = parse_time(_inside(entry, "time"))
        data = _inside(entry, "data")
        if moment is not None and isinstance(data, Mapping):
            entries.append((moment, data))
    entries.sort(key=lambda pair: pair[0])

    hours: dict[datetime, Hour] = {}
    for index, (moment, data) in enumerate(entries):
        if isinstance(data.get("next_1_hours"), Mapping):
            block, span = data["next_1_hours"], 1
        elif isinstance(data.get("next_6_hours"), Mapping):
            block = data["next_6_hours"]
            following = entries[index + 1][0] if index + 1 < len(entries) else moment + timedelta(hours=6)
            span = max(1, min(6, int((following - moment).total_seconds() // 3600)))
        else:
            continue
        amount = _number(_inside(block, "details", "precipitation_amount"))
        hour = Hour(
            temperature=_number(_inside(data, "instant", "details", "air_temperature")),
            wind=_number(_inside(data, "instant", "details", "wind_speed")),
            symbol=str(_inside(block, "summary", "symbol_code") or ""),
            precipitation=None if amount is None else amount / span,
        )
        for offset in range(span):
            hours.setdefault(moment + timedelta(hours=offset), hour)
    return hours


def local_hours(hours: Mapping[datetime, Hour], zone: tzinfo) -> list[tuple[datetime, Hour]]:
    """The hours in the city's local time, in order. Converting each UTC hour, rather than counting local hours
    from midnight, keeps a day with a daylight-saving change right: it has 23 or 25 hours, and so does this."""
    return sorted(((moment.astimezone(zone), hour) for moment, hour in hours.items()), key=lambda pair: pair[0])


def forecast_dates(local: list[tuple[datetime, Hour]]) -> list[date]:
    """The local dates the forecast covers: those with at least one hour inside a part of the day."""
    first, end = DAY_PARTS[0][1], DAY_PARTS[-1][2]
    return sorted({moment.date() for moment, _ in local if first <= moment.hour < end})


def day_part(local: list[tuple[datetime, Hour]], day: date, part: str, first_hour: int,
             end_hour: int) -> PartForecast | None:
    """The forecast for one part of one local day, or None when the forecast has no hour in it."""
    chosen = [hour for moment, hour in local if moment.date() == day and first_hour <= moment.hour < end_hour]
    if not chosen:
        return None
    temperatures = [hour.temperature for hour in chosen if hour.temperature is not None]
    winds = [hour.wind for hour in chosen if hour.wind is not None]
    precipitation = round(sum(hour.precipitation or 0.0 for hour in chosen), 1)
    wet_symbols = [hour.symbol for hour in chosen if is_wet(hour.symbol)]
    # The words describe the part's usual weather, except that rain, sleet or snow in any hour wins: that is
    # what changes a plan.
    pool = wet_symbols or [hour.symbol for hour in chosen if hour.symbol]
    symbol = Counter(pool).most_common(1)[0][0] if pool else ""
    return PartForecast(
        part=part,
        low=min(temperatures) if temperatures else None,
        high=max(temperatures) if temperatures else None,
        precipitation=precipitation,
        conditions=describe_symbol(symbol) if symbol else "",
        wet=bool(wet_symbols) or precipitation >= WET_MM,
        wind=max(winds) if winds else None,
    )


def is_wet(symbol: str) -> bool:
    """Whether a symbol means rain, sleet or snow (showers and thunder included)."""
    return any(word in (symbol or "") for word in _WET_WORDS)


def describe_symbol(symbol: str) -> str:
    """MET's symbol code in words: "lightrainshowers_day" is "light rain showers".

    The codes are assembled from parts (light/heavy, rain/sleet/snow, showers, and thunder) with a `_day`,
    `_night` or `_polartwilight` ending on some. Two codes are spelt `lightss...` by MET itself
    (`lightssleetshowersandthunder`, `lightssnowshowersandthunder`), and are read the same as the rest.
    """
    base = (symbol or "").split("_")[0]
    if not base:
        return ""
    if base in _PLAIN_SYMBOLS:
        return _PLAIN_SYMBOLS[base]
    words = []
    if base.startswith("lightss"):
        words.append("light")
        base = base[len("lights"):]
    elif base.startswith("light"):
        words.append("light")
        base = base[len("light"):]
    elif base.startswith("heavy"):
        words.append("heavy")
        base = base[len("heavy"):]
    thunder = base.endswith("andthunder")
    base = base.removesuffix("andthunder")
    showers = base.endswith("showers")
    base = base.removesuffix("showers")
    words.append(base)
    if showers:
        words.append("showers")
    if thunder:
        words.append("and thunder")
    return " ".join(word for word in words if word)

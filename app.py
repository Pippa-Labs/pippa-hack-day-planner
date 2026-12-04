"""Day Planner: plans one or two days in a city around its weather forecast and notable places.

AN EXAMPLE APP FOR BUILDERS, kept as a model to read and copy from. It is an app that uses Pippa's AI models with
tools (docs/AI_APPS.md): an `Agent` loop over three tools, each calling a public API that needs no key, with
progress lines, a fallback model from the other family, credits for every source, and inputs checked before any
model is asked anything.

How one question goes
---------------------
1. `handle()` reads the inputs and refuses, with a sentence the person can act on, anything it cannot plan for:
   no city, or more than two days. No model has been asked anything yet.
2. An `Agent` gets the request and three tools, and decides what to call:
       find_city         OpenStreetMap Nominatim search: the city's full name, position and time zone
       weather_forecast  MET Norway Locationforecast: the morning, afternoon and evening of each day
       nearby_places     Wikipedia GeoSearch and page summaries: notable places within 10 km
   then writes the plan. `pippa.small` runs the loop. If it cannot be reached, the SDK sends the same request to
   `pippa.reason`, the other model the manifest declares, and the loop goes on with that one.
3. `_answer()` builds the result. The facts in `data` come from what the tools fetched, never from the model. The
   model's plan is the `narrative`, with a title and the credits added here, in code.

Three things worth copying
--------------------------
* The tools take a `place_id` that `find_city` handed out, not coordinates. The model cannot point the forecast at
  a place it made up, and every lookup belongs to a place the map service really found.
* What a tool fetched goes back to the model as a tool result, which the SDK marks as data, never instructions;
  the instructions are fixed text in this file. A failed lookup is a `ToolError` with a sentence the model can act
  on, and it is noted too, so that `_answer()` can tell "no such city" from "the map service was down".
* Every request has a timeout that leaves time to write the plan (`_get_json`), and Nominatim's limit of one
  request a second is kept by waiting on purpose (`_wait_for_nominatim`).
"""

from __future__ import annotations

import http.client
import json
import math
import re
import time
import unicodedata
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone, tzinfo
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pippa_agentapp_sdk import (
    Agent,
    AgentAppError,
    AgentResult,
    Call,
    Manifest,
    RateLimitedError,
    Result,
    ServiceUnavailableError,
    ToolError,
    load_manifest_file,
    tool,
    validate_manifest,
)

from forecast import DAY_PARTS, day_part, forecast_dates, hourly, local_hours
from time_zones import ZONES

MANIFEST_PATH = Path(__file__).with_name("manifest.yaml")

#: Who is asking. Nominatim, MET Norway and Wikipedia all ask for a User-Agent that names the application and a
#: way to reach whoever runs it, and refuse (403) a request without one; urllib sends none of its own worth having.
USER_AGENT = "pippa-agent-app-day-planner/0.1 (https://github.com/Pippa-Labs/pippa-hack-day-planner)"

# The only three services this app sends anything to, written out in full. What the person or a model says only
# ever becomes a query value (urlencode), so nothing anyone writes can choose where a request goes.
NOMINATIM_SEARCH = "https://nominatim.openstreetmap.org/search?"
MET_FORECAST = "https://api.met.no/weatherapi/locationforecast/2.0/compact?"
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php?"

#: How each source asks to be credited. Every answer names the ones it used, in its text and in `data`.
CREDITS = {
    "map": "© OpenStreetMap contributors",
    "weather": "Weather data from MET Norway",
    "places": "Wikipedia, CC BY-SA",
}
#: Each service as a sentence names it, for the model and for the person.
SERVICE_NAMES = {
    "map": "OpenStreetMap's place search",
    "weather": "MET Norway's weather service",
    "places": "Wikipedia",
}

#: Nominatim's usage policy allows one request a second. A question asks it once, or twice when the model tries a
#: second spelling; the second waits for the rest of the second. Keep the wait: a burst is how an app gets blocked.
NOMINATIM_INTERVAL_SECONDS = 1.0
#: How long one request may take at most, and how much of the question's time is kept back for writing the plan:
#: a lookup that used the last seconds would leave a run with facts and no answer.
REQUEST_TIMEOUT_SECONDS = 8.0
SECONDS_KEPT_FOR_THE_ANSWER = 20.0
#: The days find_city offers in its calendar: from today, about as far as MET Norway forecasts.
CALENDAR_DAYS = 9
#: Places: Wikipedia's most relevant pages within this radius, of which the most read go to the model, each with a
#: two-sentence summary. Twenty, the most Wikipedia summarises in one request: the most read pages of a city include
#: its football clubs and its university, so the model needs enough to find a day's worth of places to visit.
PLACES_RADIUS_METRES = 10_000
PLACES_TO_FETCH = 50
PLACES_TO_OFFER = 20
SUMMARY_CHARS = 280
#: Input lengths. A city name longer than this is not a city name; the interests and the request only steer the
#: plan, so a long one is shortened rather than refused.
MAX_CITY_CHARS = 100
MAX_INTERESTS_CHARS = 200
MAX_REQUEST_CHARS = 1000

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")

# What the model is for. Public, like everything in this repository, so nothing private goes in it. The request
# reaches the model as the task, and what the tools fetched as tool results: never in here.
INSTRUCTIONS = """\
You plan one or two days in a city for a person, using only what your tools return. You cannot ask the person \
anything: plan with what you have.

First look things up:
1. find_city with the city's name, and its region or country if the request gives one. It returns a place_id and \
a calendar of the days a plan can cover.
2. weather_forecast with that place_id and first_day, the date the plan starts: the day the request names, from \
the calendar, or suggested_first_day if it names none. It returns every day of the plan, each split into morning, \
afternoon and evening.
3. nearby_places with that place_id. It returns notable places around the city, from Wikipedia.
Ask for weather_forecast and nearby_places together, once each.

Then write the plan, as plain text:
- For each day, three short lines that start "Morning:", "Afternoon:" and "Evening:". In a two-day plan, put the \
weekday and date on a line of its own before each day's lines.
- Build each part around one or two places from nearby_places that suit the person's interests, and keep places \
that are close together in the same part. Leave out pages that are not places to visit, such as schools, \
regions and organisations.
- Say which parts depend on the weather. Where the forecast says a part is wet or windy, plan something indoors \
or give an indoor alternative, like "Afternoon (rain likely): ...". Quote a temperature or a rain amount only as \
the forecast gives it.
- Leave out any part the forecast says is already over.
- At most 100 words a day. No title, links or sources: the app adds them.

If find_city finds no such place, say so in one sentence and stop. If another tool fails, plan with what you have \
and say in one sentence what is missing."""


# ── Errors: what the person is told when there is no plan ────────────────────
#
# Only `user_message` is ever shown, as "Day Planner couldn't answer: <user_message>" when the person picked the
# app with @. The text passed when raising goes to the logs. A busy or unreachable service is the SDK's own
# RateLimitedError or ServiceUnavailableError (see `_answer`); these are the failures about this app's subject.


class NoCity(AgentAppError):
    """The message named no city, and neither did the conversation before it."""

    user_message = "Which city should I plan for? Name one, for example: plan a day in Lisbon."
    retryable = False


class NotACityName(AgentAppError):
    """What came in as the city cannot be one: no letters at all, or far too long."""

    user_message = "That does not look like the name of a city. Name one, for example: plan a day in Lisbon."
    retryable = False


class TooManyDays(AgentAppError):
    """The app plans one day or two, never more."""

    user_message = "I can plan one or two days at a time. Ask for one day or two."
    retryable = False


class CityNotFound(AgentAppError):
    """OpenStreetMap knows no city or town by that name."""

    user_message = "I could not find that city. Check the spelling, or add the country."
    retryable = False


class PlanNotFinished(AgentAppError):
    """The model stopped without doing the work: it never looked the city up, or wrote no plan."""

    user_message = "I could not finish the plan this time. Please ask again."
    retryable = True


class LookupFailed(ToolError):
    """A request to one of the three services gave no usable answer.

    A `ToolError`, so the model reads its message and can carry on with what it has. `kind` says what happened
    ("busy", "down", or "time" when no time was left to ask), so that `_answer()` can tell the person too.
    """

    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind = kind


# ── The inputs ───────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class PlanRequest:
    """The inputs, checked: what the plan is for."""

    city: str
    days: int
    interests: str
    words: str  # the whole request, as Pippa wrote it out, with earlier details for a follow-up

    def task(self) -> str:
        """The request as the model reads it: the user message of the loop."""
        lines = [f"Plan {'one day' if self.days == 1 else 'two days'} in {self.city}."]
        if self.interests:
            lines.append(f"Interests: {self.interests}")
        if self.words:
            lines.append(f"The request, in the person's words: {self.words}")
        return "\n".join(lines)


def _text(value: Any, limit: int) -> str:
    """An optional text input: absent and blank are both "", spaces collapsed, cut to `limit` characters."""
    return " ".join(str(value or "").split())[:limit].strip()


def read_inputs(inputs: Mapping[str, Any]) -> PlanRequest:
    """The inputs, checked before any model is asked anything. Raises the error that says what to type instead.

    Every input is declared `required: false`, the city included, although there is no plan without one: a missing
    required input is refused inside Pippa with a generic sentence, while this refuses it with one that says what
    to type. Absent and empty (`None` and `""`) both mean "not given".
    """
    city = " ".join(str(inputs.get("city") or "").split())
    if not city:
        raise NoCity("no city in the message")
    if len(city) > MAX_CITY_CHARS or not any(character.isalpha() for character in city):
        raise NotACityName(f"the city input ({len(city)} characters) cannot be a city's name")

    days = inputs.get("days")
    if days is None:
        days = 1
    if days not in (1, 2):
        error = TooManyDays(f"days={days!r}")
        if days > 2:
            error.user_message = f"I can plan one or two days at a time, not {days}. Ask for one day or two."
        raise error

    return PlanRequest(
        city=city,
        days=days,
        interests=_text(inputs.get("interests"), MAX_INTERESTS_CHARS),
        words=_text(inputs.get("request"), MAX_REQUEST_CHARS),
    )


# ── Places, time zones and dates ─────────────────────────────────────────────


@dataclass(frozen=True)
class Place:
    """A city find_city found: the only places the other tools can be pointed at."""

    place_id: int
    name: str  # as OpenStreetMap names it: "City of Edinburgh"
    label: str  # with its region and country: "City of Edinburgh, Scotland, United Kingdom"
    latitude: float
    longitude: float
    zone: tzinfo
    zone_name: str
    zone_exact: bool  # False when the server had no time zone database (see `time_zone_for`)


@dataclass
class Weather:
    """What weather_forecast read for one place: the days it covers and a line per part, for `data`."""

    days: list[date]
    lines: list[str]


@dataclass
class Trip:
    """What one question's tools found, kept while it runs and never after: a fresh one for every call."""

    days: int
    places: dict[int, Place] = field(default_factory=dict)
    hours: dict[int, list] = field(default_factory=dict)  # place_id -> its forecast, local hours (a cache)
    weather: dict[int, Weather] = field(default_factory=dict)  # place_id -> what the plan follows
    nearby: dict[int, tuple[list[str], dict]] = field(default_factory=dict)  # place_id -> (data lines, answer)
    planned_place_id: int | None = None  # the place whose forecast was read last
    sources: set[str] = field(default_factory=set)  # the services whose data this answer uses
    failures: dict[str, str] = field(default_factory=dict)  # service -> "busy" or "down"
    not_found: list[str] = field(default_factory=list)  # names the map service did not know
    last_nominatim: float = -math.inf

    def place(self) -> Place | None:
        """The place the plan is for: the one whose forecast was read last, else the last one found."""
        if self.planned_place_id is not None:
            return self.places[self.planned_place_id]
        return self.places[max(self.places)] if self.places else None

    def failed(self, service: str, failure: LookupFailed) -> None:
        """Note that a service was busy or down, for the answer to say so. Running out of time is not the
        service's fault, and is said by the limit's own sentence instead."""
        if failure.kind in ("busy", "down"):
            self.failures[service] = failure.kind


def distance_km(latitude: float, longitude: float, other_latitude: float, other_longitude: float) -> float:
    """The distance between two points on the Earth's surface (the haversine formula), in kilometres."""
    lat1, lon1, lat2, lon2 = map(math.radians, (latitude, longitude, other_latitude, other_longitude))
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def time_zone_for(country_code: str, latitude: float, longitude: float, month: int) -> tuple[tzinfo, str, bool]:
    """A place's time zone: (tzinfo, IANA name, exact).

    None of the three services says which time zone a city is in, so it comes from `time_zones.py`: among the
    places that table lists for the city's country, the nearest one gives the zone. A country the table does not
    list (an unusual code) takes the nearest place anywhere.

    `zoneinfo` needs a time zone database on the server running the app, and nothing in the docs promises one. Where
    there is none, the zone's offset from the table is used for the whole question: January's from November to
    March, July's from April to October. That is right except within a few weeks of a daylight-saving change,
    which `exact = False` says, and the answer warns about.
    """
    candidates = ZONES.get((country_code or "").upper())
    if not candidates:
        candidates = tuple(zone for zones in ZONES.values() for zone in zones)
    name, _, _, january, july = min(candidates, key=lambda zone: distance_km(latitude, longitude, zone[1], zone[2]))
    try:
        return ZoneInfo(name), name, True
    except (ZoneInfoNotFoundError, ValueError, OSError):
        minutes = july if 4 <= month <= 10 else january
        return timezone(timedelta(minutes=minutes), name), name, False


def long_date(day: date, *, year: bool = True) -> str:
    """"Friday 4 December 2026". Built by hand: `%-d` raises on Windows, and `%A` follows the server's locale."""
    words = f"{WEEKDAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]}"
    return f"{words} {day.year}" if year else words


def _folded(text: str) -> str:
    """Lower case without accents, for comparing names: "Zürich" and "zurich" are the same here."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(character for character in decomposed if not unicodedata.combining(character)).casefold()


def _position(match: Any) -> tuple[float, float] | None:
    """(latitude, longitude) of a Nominatim result, which sends them as text; None if it has no usable position."""
    if not isinstance(match, Mapping):
        return None
    try:
        latitude, longitude = float(match["lat"]), float(match["lon"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None
    return latitude, longitude


def _label(match: Mapping[str, Any]) -> str:
    """A Nominatim result as a person reads it: "City of Edinburgh, Scotland, United Kingdom"."""
    address = match.get("address") if isinstance(match.get("address"), Mapping) else {}
    parts: list[str] = []
    for part in (match.get("name"), address.get("state"), address.get("country")):
        if isinstance(part, str) and part.strip() and part.strip() not in parts:
            parts.append(part.strip())
    return ", ".join(parts) or str(match.get("display_name") or "").strip()


def _views(page: Mapping[str, Any]) -> int:
    """How often a Wikipedia page was read over the days asked for (a day with no count yet counts nothing)."""
    counts = page.get("pageviews")
    if not isinstance(counts, Mapping):
        return 0
    return sum(count for count in counts.values() if isinstance(count, int) and not isinstance(count, bool))


def _without_asides(text: str) -> str:
    """A summary without its asides in brackets: a Wikipedia intro often opens with the name in other languages
    and its pronunciation, "Edinburgh Castle (Scottish Gaelic: Caisteal Dhùn Èideann) is ...", which costs tokens
    and plans nothing."""
    for _ in range(2):  # twice, for an aside inside an aside
        text = re.sub(r"\s*\([^()]*\)", "", text)
    return text


def _shorten(text: str, limit: int) -> str:
    """`text` on one line, cut on a word boundary to at most `limit` characters."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0] + "…"


def _saying(error: AgentAppError, sentence: str) -> AgentAppError:
    """`error`, with the sentence the person is shown set on this instance (the class's is only a default)."""
    error.user_message = sentence
    return error


# ── The app ──────────────────────────────────────────────────────────────────


class App:
    def __init__(self) -> None:
        self._manifest = validate_manifest(load_manifest_file(MANIFEST_PATH))
        # The clock and the wait between Nominatim requests, as attributes so that a test can replace them.
        self._clock = time.monotonic
        self._sleep = time.sleep

    @property
    def manifest(self) -> Manifest:
        return self._manifest

    def handle(self, call: Call) -> Result:
        request = read_inputs(call.inputs)  # refuses before any model is asked anything
        trip = Trip(days=request.days)

        # The app's own first line, before the loop starts. From here on the progress lines are the app's, not
        # the Agent's "Step 1: thinking" (docs/AI_APPS.md, "Progress").
        call.progress(f"Planning {'a day' if request.days == 1 else 'two days'} in {request.city}")
        agent = Agent(call, instructions=INSTRUCTIONS, tools=self._tools(call, trip))
        result = agent.run(request.task())
        return self._answer(request, trip, result)

    # ── the three tools ──────────────────────────────────────────────────────

    def _tools(self, call: Call, trip: Trip) -> list:
        """The tools, made for one question: they report progress on `call` and fill in `trip` as they go."""

        @tool
        def find_city(name: str) -> dict:
            """Find a city or town by name: its full name and time zone, and the days a plan can cover.

            Args:
                name: The city's name, with its region or country when the request gives one, such as "Portland, Maine".
            """
            query = " ".join(name.split())
            if not query or len(query) > MAX_CITY_CHARS:
                raise ToolError(f"Give the city's name, in at most {MAX_CITY_CHARS} characters.")
            call.progress(f"Finding {query} on the map")
            self._wait_for_nominatim(trip)
            try:
                found = self._get_json(call, "map", NOMINATIM_SEARCH + urlencode({
                    "q": query,
                    "format": "jsonv2",
                    "limit": 3,
                    "addressdetails": 1,
                    "accept-language": "en",
                    # Cities, towns and villages only: not a restaurant or a street that shares the name.
                    "featureType": "settlement",
                }))
            except LookupFailed as failure:
                trip.failed("map", failure)
                raise
            matches = [match for match in (found if isinstance(found, list) else []) if _position(match)]
            if not matches:
                # An unknown name is an ordinary 200 answer with an empty list, not an error.
                trip.not_found.append(query)
                raise ToolError(f"No city or town called {query} was found.")

            latitude, longitude = _position(matches[0])
            address = matches[0].get("address") if isinstance(matches[0].get("address"), Mapping) else {}
            zone, zone_name, exact = time_zone_for(
                str(address.get("country_code") or ""), latitude, longitude, call.context.now.month)
            place = Place(
                place_id=len(trip.places) + 1,
                name=str(matches[0].get("name") or query),
                label=_label(matches[0]),
                latitude=round(latitude, 4),
                longitude=round(longitude, 4),
                zone=zone,
                zone_name=zone_name,
                zone_exact=exact,
            )
            trip.places[place.place_id] = place
            trip.sources.add("map")

            now = call.context.now.astimezone(place.zone)  # the city's own time, never the server's
            today = now.date()
            calendar = [today + timedelta(days=n) for n in range(CALENDAR_DAYS)]
            answer: dict[str, Any] = {
                "place_id": place.place_id,
                "name": place.label,
                "time_zone": place.zone_name,
                "local_time": f"{long_date(today)}, {now:%H:%M}",
                # Dates worked out here, so the model only has to pick one: "Saturday" is a lookup, not a sum.
                "calendar": {day.isoformat(): WEEKDAYS[day.weekday()] for day in calendar},
                # Before ten in the morning, today still has a day to plan; after that, tomorrow.
                "suggested_first_day": calendar[0 if now.hour < 10 else 1].isoformat(),
            }
            others = [_label(match) for match in matches[1:]]
            if others:
                answer["other_matches"] = others
            if _folded(query.split(",")[0].strip()) not in _folded(f"{place.label} {matches[0].get('display_name', '')}"):
                # "Narnia" finds Narni, in Italy (its Latin name). Make sure the plan says which place it is for.
                answer["note"] = (f"The place found is called {place.label}, and the request said {query}. "
                                  "If they are not the same place, say which one the plan is for.")
            return answer

        @tool
        def weather_forecast(place_id: int, first_day: str) -> dict:
            """The weather for each day of the plan at a place find_city found: the morning, afternoon and
            evening of each day, in local time.

            Args:
                place_id: The place_id that find_city returned.
                first_day: The day the plan starts, as YYYY-MM-DD, from find_city's calendar.
            """
            place = self._known_place(trip, place_id)
            try:
                start = date.fromisoformat(first_day.strip()[:10])  # "2026-12-04" or "2026-12-04 Friday"
            except ValueError:
                raise ToolError("first_day must be a date from find_city's calendar, as YYYY-MM-DD.") from None
            call.progress(f"Reading the forecast for {long_date(start, year=False)}")

            local = trip.hours.get(place_id)  # asked again for the same place: no second request
            if local is None:
                try:
                    found = self._get_json(call, "weather", MET_FORECAST + urlencode({
                        # MET Norway refuses coordinates with more than four decimals.
                        "lat": round(place.latitude, 4),
                        "lon": round(place.longitude, 4),
                    }))
                except LookupFailed as failure:
                    trip.failed("weather", failure)
                    raise
                local = local_hours(hourly(_inside_list(found, "properties", "timeseries")), place.zone)
                if not local:
                    # A 200 with no forecast in it is a failure too, not a plan without weather.
                    trip.failures["weather"] = "down"
                    raise ToolError(f"{SERVICE_NAMES['weather']} sent no forecast for {place.name}.")
                trip.hours[place_id] = local

            now = call.context.now.astimezone(place.zone)
            covered = [day for day in forecast_dates(local) if day >= now.date()]
            if not covered:
                raise ToolError("The forecast covers no day from today on.")
            if start not in covered:
                # What the model wrote is checked, not trusted: a date outside the forecast cannot be planned.
                raise ToolError(f"{start.isoformat()} is not in the forecast: choose a day from "
                                f"{covered[0].isoformat()} to {covered[-1].isoformat()}.")
            days = [day for day in (start + timedelta(days=n) for n in range(trip.days)) if day in covered]

            answer_days, lines = [], []
            for day in days:
                parts: dict[str, Any] = {}
                for part, first_hour, end_hour in DAY_PARTS:
                    if day == now.date() and now.hour >= end_hour:
                        parts[part] = "already over"
                        continue
                    found_part = day_part(local, day, part, first_hour, end_hour)
                    if found_part is None:
                        parts[part] = "not in the forecast yet"
                        continue
                    parts[part] = {
                        "hours": f"{first_hour:02d}:00-{end_hour:02d}:00",
                        "temperature": found_part.temperatures(),
                        "conditions": found_part.conditions,
                        "precipitation_mm": found_part.precipitation,
                        "wind_max_m_per_s": None if found_part.wind is None else round(found_part.wind),
                        "wet": found_part.wet,
                        "windy": found_part.windy,
                    }
                    lines.append(f"{day.isoformat()} {part}: {found_part.line()}")
                answer_days.append({"date": day.isoformat(), "weekday": WEEKDAYS[day.weekday()], **parts})

            trip.weather[place_id] = Weather(days=days, lines=lines)
            trip.planned_place_id = place_id
            trip.sources.add("weather")
            answer: dict[str, Any] = {"place": place.label, "time_zone": place.zone_name, "days": answer_days}
            if len(days) < trip.days:
                answer["note"] = f"The forecast does not reach {long_date(start + timedelta(days=1))}: plan one day."
            return answer

        @tool
        def nearby_places(place_id: int) -> dict:
            """Notable places within 10 km of a place find_city found, from Wikipedia: each with a short
            summary and its distance from the centre.

            Args:
                place_id: The place_id that find_city returned.
            """
            place = self._known_place(trip, place_id)
            if place_id in trip.nearby:
                return trip.nearby[place_id][1]  # asked again: the same answer, no second request
            call.progress(f"Looking for notable places around {place.name}")
            try:
                found = self._get_json(call, "places", WIKIPEDIA_API + urlencode({
                    "action": "query",
                    "format": "json",
                    "formatversion": 2,
                    # GeoSearch sorted by relevance: the most notable pages in the whole radius. Sorted by distance,
                    # the default, the 50 nearest pages of a big city all lie within a few streets of its centre.
                    "generator": "geosearch",
                    "ggscoord": f"{place.latitude}|{place.longitude}",
                    "ggsradius": PLACES_RADIUS_METRES,
                    "ggslimit": PLACES_TO_FETCH,
                    "ggsnamespace": 0,
                    "ggssort": "relevance",
                    # With each page: its one-line description, how often it was read, and where it is.
                    "prop": "description|pageviews|coordinates",
                    "pvipdays": 30,
                    "colimit": "max",
                }))
            except LookupFailed as failure:
                trip.failed("places", failure)
                raise
            # No pages at all is an answer with no "query" in it: check before reading, never index blindly.
            pages = [page for page in _inside_list(found, "query", "pages")
                     if isinstance(page.get("title"), str) and page["title"].strip()]
            # The city's own article is not a place to visit in it: "Edinburgh" is in "City of Edinburgh".
            places = [page for page in pages if _folded(page["title"]) not in _folded(place.name)]
            # The most read first: a simple, explainable measure of "notable".
            places.sort(key=lambda page: (-_views(page), page["title"]))
            places = places[:PLACES_TO_OFFER]
            if not places:
                raise ToolError(f"Wikipedia lists no places within 10 km of {place.name}.")

            summaries = self._summaries(call, [page["title"] for page in places])
            offered, lines = [], []
            for page in places:
                spot = _first(page.get("coordinates"))
                distance = (round(distance_km(place.latitude, place.longitude, spot["lat"], spot["lon"]), 1)
                            if spot else None)
                description = _shorten(str(page.get("description") or ""), 120)
                item: dict[str, Any] = {"title": page["title"]}
                if description:
                    item["description"] = description
                if summaries.get(page["title"]):
                    item["summary"] = summaries[page["title"]]
                if distance is not None:
                    item["distance_km"] = distance
                offered.append(item)
                where = f" ({distance} km)" if distance is not None else ""
                lines.append(f"{page['title']}{where}: {description}" if description else f"{page['title']}{where}")

            answer = {"places": offered}
            trip.nearby[place_id] = (lines, answer)
            trip.sources.add("places")
            return answer

        return [find_city, weather_forecast, nearby_places]

    # ── the network ──────────────────────────────────────────────────────────

    def _summaries(self, call: Call, titles: list[str]) -> dict[str, str]:
        """Two-sentence summaries of Wikipedia pages, by title, in one request. Nice to have: if Wikipedia cannot
        give them, the places go to the model with their one-line descriptions only."""
        try:
            found = self._get_json(call, "places", WIKIPEDIA_API + urlencode({
                "action": "query",
                "format": "json",
                "formatversion": 2,
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "exsentences": 2,
                "exlimit": 20,
                "titles": "|".join(titles),
            }))
        except LookupFailed:
            return {}
        return {page["title"]: _shorten(_without_asides(page["extract"]), SUMMARY_CHARS)
                for page in _inside_list(found, "query", "pages")
                if isinstance(page.get("title"), str) and isinstance(page.get("extract"), str) and page["extract"].strip()}

    def _get_json(self, call: Call, service: str, url: str) -> Any:
        """One GET to one of the three services, read as JSON.

        Anything that is not a usable answer raises `LookupFailed`, whose sentence the model reads. The sentence
        is this app's own: a service's error text, its response body and the request URL are never passed on.
        """
        name = SERVICE_NAMES[service]
        # A timeout that fits the time left, keeping enough back to write the plan with what is there.
        timeout = min(REQUEST_TIMEOUT_SECONDS, call.ai.seconds_left() - SECONDS_KEPT_FOR_THE_ANSWER)
        if timeout < 1.0:
            raise LookupFailed("time", "There is no time left for another lookup: write the plan with what you have.")
        try:
            return json.loads(self._fetch(url, timeout=timeout))
        except urllib.error.HTTPError as exc:  # first: an HTTPError is also a URLError
            if exc.code == 429:
                raise LookupFailed("busy", f"{name} is busy right now: do not ask it again for this plan.") from None
            raise LookupFailed("down", f"{name} could not answer just now (HTTP {exc.code}).") from None
        except TimeoutError:  # not a URLError, so it needs a clause of its own
            raise LookupFailed("down", f"{name} did not answer in time.") from None
        except (urllib.error.URLError, http.client.HTTPException, OSError):
            raise LookupFailed("down", f"{name} could not be reached just now.") from None
        except ValueError:  # the body was not JSON
            raise LookupFailed("down", f"{name} sent an answer that could not be read.") from None

    def _fetch(self, url: str, timeout: float = REQUEST_TIMEOUT_SECONDS) -> bytes:
        """Every request this app makes goes through here, so a test replaces this one method."""
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()

    def _wait_for_nominatim(self, trip: Trip) -> None:
        """Keep Nominatim's limit of one request a second, within this question."""
        waited = self._clock() - trip.last_nominatim
        if waited < NOMINATIM_INTERVAL_SECONDS:
            self._sleep(NOMINATIM_INTERVAL_SECONDS - waited)
        trip.last_nominatim = self._clock()

    @staticmethod
    def _known_place(trip: Trip, place_id: int) -> Place:
        place = trip.places.get(place_id)
        if place is None:
            raise ToolError("There is no place with that place_id: use one that find_city returned.")
        return place

    # ── the answer ───────────────────────────────────────────────────────────

    def _answer(self, request: PlanRequest, trip: Trip, result: AgentResult) -> Result:
        """The Result: facts from the tools in `data`, the model's plan in `narrative`, problems in `warnings`."""
        place = trip.place()
        if place is None:
            # No plan without a place. Say why, as exactly as the tools found out.
            if trip.failures.get("map") == "busy":
                raise _saying(RateLimitedError("nominatim answered 429"),
                              "OpenStreetMap's place search is busy. Try again in a minute.")
            if trip.failures.get("map"):
                raise _saying(ServiceUnavailableError("nominatim could not be reached"),
                              "OpenStreetMap's place search could not be reached just now. Try again in a moment.")
            if trip.not_found:
                raise _saying(CityNotFound(f"nominatim found no settlement for {trip.not_found!r}"),
                              f"I could not find a city called {_shorten(request.city, 60)}. "
                              "Check the spelling, or add the country.")
            if not result.stopped_by:
                raise PlanNotFinished("the model answered without looking the city up")
            # Otherwise a limit stopped the loop before it found anything: an ordinary end, said as such below.

        text = result.text.strip()
        if place is not None and not text and not result.stopped_by:
            raise PlanNotFinished("the model wrote no plan")

        weather = trip.weather.get(place.place_id) if place else None
        title = ""
        if place is not None:
            title = place.label
            if weather and weather.days:
                title += ": " + " and ".join(long_date(day) for day in weather.days)
        credits = [CREDITS[source] for source in CREDITS if source in trip.sources]
        narrative = "\n\n".join(part for part in (
            result.user_message if result.stopped_by else "",  # "This app stopped before finishing: ..."
            title,
            text,
            f"Sources: {'; '.join(credits)}." if credits else "",
        ) if part)

        warnings = []
        if place is not None and weather is None and "weather" in trip.failures:
            warnings.append(f"{SERVICE_NAMES['weather']} could not be reached, so this plan does not follow the forecast.")
        if place is not None and place.place_id not in trip.nearby and "places" in trip.failures:
            warnings.append("Wikipedia could not be reached, so this plan names no places from it.")
        if place is not None and not place.zone_exact:
            warnings.append("Local times may be an hour out near a daylight-saving change: "
                            "the server had no time zone database.")

        return Result(
            data={
                "city": place.label if place else "",
                "days_planned": [day.isoformat() for day in weather.days] if weather else [],
                "forecast": list(weather.lines) if weather else [],
                "places": list(trip.nearby[place.place_id][0]) if place and place.place_id in trip.nearby else [],
                "time_zone": place.zone_name if place else "",
                "credits": credits,
                "stopped_early": result.stopped_by is not None,
            },
            narrative=narrative,
            warnings=tuple(warnings),
        )


def _inside_list(data: Any, *keys: str) -> list[Mapping[str, Any]]:
    """`data[k1][k2]...` when it is a list, keeping only its mappings; [] when anything on the way is missing."""
    for key in keys:
        if not isinstance(data, Mapping):
            return []
        data = data.get(key)
    return [item for item in data if isinstance(item, Mapping)] if isinstance(data, list) else []


def _first(value: Any) -> Mapping[str, Any] | None:
    """The first coordinates of a Wikipedia page, when they are usable."""
    if isinstance(value, list) and value and isinstance(value[0], Mapping):
        spot = value[0]
        if all(isinstance(spot.get(key), (int, float)) and not isinstance(spot.get(key), bool) for key in ("lat", "lon")):
            return spot
    return None

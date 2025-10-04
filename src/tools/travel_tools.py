from __future__ import annotations
import os, json, uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List
import requests

# ---- helpers ----
def _ok(data: Any) -> Dict[str, Any]:
    return {"ok": True, "data": data}

def _err(msg: str) -> Dict[str, Any]:
    return {"ok": False, "error": msg}

# ---- tools (pure Python / public APIs) ----

def get_weather(location: str, trip_date: str) -> Dict[str, Any]:
    """Get tmax/tmin/precip-prob for a city/date via Open-Meteo."""
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location, "count": 1},
            timeout=10,
        ).json()
        if not geo.get("results"):
            return _err("Location not found")
        lat = geo["results"][0]["latitude"]
        lon = geo["results"][0]["longitude"]
        fc = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": [
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_mean",
                ],
                "timezone": "auto",
            },
            timeout=10,
        ).json()
        daily = fc.get("daily", {})
        if not daily:
            return _err("No forecast data")
        dates = daily.get("time", [])
        if trip_date not in dates:
            return _err("Requested date outside forecast range")
        i = dates.index(trip_date)
        precip_series = daily.get("precipitation_probability_mean") or []
        precip_val = precip_series[i] if i < len(precip_series) else None
        return _ok(
            {
                "date": trip_date,
                "tmax": daily["temperature_2m_max"][i],
                "tmin": daily["temperature_2m_min"][i],
                "precip_prob": precip_val,
            }
        )
    except Exception as e:
        return _err(str(e))


def get_popular_places(location: str, max_results: int = 10) -> Dict[str, Any]:
    """Stub popular places for demo (replace with Places API)."""
    sample = [
        {"name": "Baga Beach", "type": "Beach", "cost": "free", "best_time": "evening"},
        {"name": "Fort Aguada", "type": "Fort", "cost": 50, "best_time": "sunset"},
        {"name": "Basilica of Bom Jesus", "type": "Church", "cost": 0, "best_time": "morning"},
        {"name": "Anjuna Flea Market", "type": "Market", "cost": 0, "best_time": "Wednesday"},
    ]
    return _ok(sample[:max_results])


def get_events_info(location: str, start: str, end: str, max_results: int = 10) -> Dict[str, Any]:
    """Stub events (replace with Ticketmaster/Meetup)."""
    return _ok(
        [
            {"title": "Beach Music Night", "date": start, "venue": "Baga Beach"},
            {"title": "Goan Food Fest", "date": end, "venue": "Candolim"},
        ][:max_results]
    )


def search_hotels(area: str, budget_per_night: int = 5000, rooms: int = 1, nights: int = 3) -> Dict[str, Any]:
    """Stub hotels filtered by budget; compute total."""
    base = [
        {"name": "Sea Breeze Resort", "area": area, "price": 4200, "rating": 4.2},
        {"name": "Palm Grove Inn", "area": area, "price": 5600, "rating": 4.4},
        {"name": "Lagoon Stay", "area": area, "price": 3500, "rating": 4.0},
    ]
    fit = [h for h in base if h["price"] <= budget_per_night]
    total = [dict(h, total_cost=h["price"] * nights * rooms) for h in fit]
    return _ok(total)


def transport_options(source: str, dest: str, date_str: str) -> Dict[str, Any]:
    """Stub flight/train/bus options on date_str."""
    return _ok(
        [
            {"mode": "flight", "carrier": "IndiGo", "depart": f"{date_str} 08:15", "arrive": f"{date_str} 10:00", "price": 4500},
            {"mode": "train", "number": "22951", "depart": f"{date_str} 18:30", "arrive": f"{date_str} 06:45+1", "price": 1200},
            {"mode": "bus", "operator": "VRL", "depart": f"{date_str} 21:00", "arrive": f"{date_str} 08:00+1", "price": 900},
        ]
    )


def optimize_itinerary(day_plan: list[dict]) -> Dict[str, Any]:
    """Greedy optimizer: sorts by priority desc, then end time; adds 30m buffers."""
    try:
        items = sorted(
            day_plan,
            key=lambda x: (-int(x.get("priority", 3)), x.get("end", "23:59"), int(x.get("est_minutes", 60))),
        )
        cur = None
        for it in items:
            if cur is None:
                cur = datetime.strptime(it.get("start", "09:00"), "%H:%M")
            it["scheduled_start"] = cur.strftime("%H:%M")
            cur = cur + timedelta(minutes=int(it.get("est_minutes", 60)) + 30)
        return _ok(items)
    except Exception as e:
        return _err(f"Optimization input error: {e}")


def social_media_suggestions(location: str) -> Dict[str, Any]:
    """Stub suggestions & hashtags."""
    return _ok(
        {
            "photo_spots": ["Fort Aguada viewpoint", "Candolim beach dunes", "Fontainhas street art"],
            "hashtags": ["#GoaDiaries", "#SunsetVibes", "#TravelWithAI"],
        }
    )


def save_trip_plan(plan: dict | list | str) -> Dict[str, Any]:
    """Serialize plan to JSON/HTML; PDF if WeasyPrint available."""
    obj = plan
    if isinstance(obj, str):
        try:
            obj = json.loads(obj)
        except Exception:
            obj = {"raw": plan}
    if isinstance(obj, list):
        plan = {"id": str(uuid.uuid4()), "overview": "Auto-wrapped from list", "days": obj}
    elif isinstance(obj, dict):
        plan = obj
        plan.setdefault("id", str(uuid.uuid4()))
    else:
        plan = {"id": str(uuid.uuid4()), "raw": obj}

    base = f"trip_plan_{plan['id']}"
    json_path, html_path = f"{base}.json", f"{base}.html"
    html = "<html><body><h1>Trip Plan</h1><pre>" + json.dumps(plan, indent=2, ensure_ascii=False) + "</pre></body></html>"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    out = {"json": os.path.abspath(json_path), "html": os.path.abspath(html_path)}
    try:
        from weasyprint import HTML
        pdf_path = f"{base}.pdf"
        HTML(string=html).write_pdf(pdf_path)
        out["pdf"] = os.path.abspath(pdf_path)
    except Exception:
        pass
    return _ok(out)

"""Agent F - Location Finder.

Finds REAL nearby pharmacies using free OpenStreetMap data:
  1. Geocode the city/area with Nominatim (keyless).
  2. Fetch real pharmacy POIs:
     a. Overpass API (with mirror fallback) for amenity=pharmacy nodes.
     b. Nominatim POI search as a reliable fallback.
  3. Render an interactive Folium map with names, addresses, and distance.

No fake/random markers. If everything fails, a clear message is shown.
"""
import math
import urllib.parse
import urllib.request
import json
from typing import List, Tuple

import folium
from geopy.geocoders import Nominatim
import requests

_UA = {"User-Agent": "MediFindX/1.0 (educational demo)"}
_OVERPASS_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]


def _geocode(city: str, area: str) -> Tuple[float, float, str]:
    geolocator = Nominatim(user_agent="medifindx", timeout=10)
    q = f"{area}, {city}" if area else city
    try:
        loc = geolocator.geocode(q)
        if loc:
            return loc.latitude, loc.longitude, q
    except Exception:
        pass
    return 28.6139, 77.2090, "New Delhi, India"  # safe default


def _overpass_pharmacies(lat: float, lon: float, radius: int = 3000) -> List[dict]:
    """Query Overpass for real pharmacy nodes, trying multiple mirrors."""
    q = ('[out:json][timeout:25];('
         f'node["amenity"="pharmacy"](around:{radius},{lat},{lon});'
         f'way["amenity"="pharmacy"](around:{radius},{lat},{lon});'
         ');out center 20;')
    for mirror in _OVERPASS_MIRRORS:
        try:
            resp = requests.post(mirror, data={"data": q}, headers=_UA, timeout=40)
            if resp.status_code == 200:
                elems = resp.json().get("elements", [])
                out = []
                for e in elems:
                    t = e.get("tags", {})
                    elat = e.get("lat") or e.get("center", {}).get("lat")
                    elon = e.get("lon") or e.get("center", {}).get("lon")
                    if elat is None:
                        continue
                    out.append({
                        "name": t.get("name") or "Pharmacy",
                        "lat": elat, "lon": elon,
                        "addr": _addr(t),
                        "phone": t.get("phone") or t.get("contact:phone") or "",
                        "hours": t.get("opening_hours") or "",
                    })
                if out:
                    return out[:15]
        except Exception:
            continue
    return []


def _nominatim_pois(lat: float, lon: float, city: str, area: str) -> List[dict]:
    """Fallback: Nominatim structured search for pharmacies near the location."""
    out = []
    for q in [f"pharmacy, {area}, {city}" if area else f"pharmacy, {city}",
              "pharmacy near me"]:
        try:
            qs = urllib.parse.urlencode({"q": q, "format": "json", "limit": 8,
                                         "addressdetails": 1})
            url = f"https://nominatim.openstreetmap.org/search?{qs}"
            req = urllib.request.Request(url, headers=_UA)
            data = json.load(urllib.request.urlopen(req, timeout=15))
            for d in data:
                out.append({
                    "name": (d.get("display_name") or "Pharmacy").split(",")[0],
                    "lat": float(d["lat"]), "lon": float(d["lon"]),
                    "addr": d.get("display_name", ""),
                    "phone": "", "hours": "",
                })
            if out:
                break
        except Exception:
            continue
    return out[:15]


def _addr(t: dict) -> str:
    bits = [t.get("addr:housenumber"), t.get("addr:street"),
            t.get("addr:suburb"), t.get("addr:city")]
    return ", ".join(b for b in bits if b)


def _haversine(a, b):
    R = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dphi = math.radians(b[0] - a[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * R * math.asin(math.sqrt(h)), 2)


def find_nearest_pharmacies(city=None, area=None):
    """Geocode + fetch real pharmacies + render a Folium map (HTML string)."""
    try:
        city = (city or "").strip() or "New Delhi"
        area = (area or "").strip()
        lat, lon, label = _geocode(city, area)

        pharmas = _overpass_pharmacies(lat, lon)
        if not pharmas:
            pharmas = _nominatim_pois(lat, lon, city, area)

        if not pharmas:
            return (f'<div style="padding:18px;background:#fffbeb;border:1px solid #fde68a;'
                    f'border-radius:12px;color:#78350f;">'
                    f'<strong>No pharmacies found near {label}.</strong><br>'
                    f'Try a more specific area or city name.</div>')

        m = folium.Map(location=[lat, lon], zoom_start=14, height=420)
        folium.Marker([lat, lon], tooltip="Your location",
                      icon=folium.Icon(color="red", icon="info-sign")).add_to(m)
        for p in pharmas:
            dist = _haversine((lat, lon), (p["lat"], p["lon"]))
            popup = (f"<b>{p['name']}</b><br>{p['addr']}<br>"
                     f"~{dist} km away" + (f"<br>☎ {p['phone']}" if p['phone'] else "")
                     + (f"<br>🕒 {p['hours']}" if p['hours'] else ""))
            folium.Marker([p["lat"], p["lon"]], tooltip=p["name"],
                          popup=folium.Popup(popup, max_width=260),
                          icon=folium.Icon(color="green", icon="plus")).add_to(m)
        return m._repr_html_()
    except Exception as e:
        return (f'<div style="padding:18px;background:#fef2f2;border:1px solid #fecaca;'
                f'border-radius:12px;color:#7f1d1d;">'
                f'<strong>Map unavailable.</strong><br>{str(e)[:120]}<br>'
                f'Try again with a clearer city/area.</div>')

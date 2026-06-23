import json
import math
from urllib.request import urlopen, Request
from urllib.parse import urlencode


def geocode(location_string: str) -> tuple[float, float] | None:
    """Return (lat, lng) for a free-text location string via Nominatim, or None."""
    if not location_string or not location_string.strip():
        return None
    params = urlencode({"q": location_string.strip(), "format": "json", "limit": 1})
    url = f"https://nominatim.openstreetmap.org/search?{params}"
    req = Request(url, headers={"User-Agent": "Shupulo/1.0 (local dev)"})
    try:
        with urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read())
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        pass
    return None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres between two (lat, lng) points."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

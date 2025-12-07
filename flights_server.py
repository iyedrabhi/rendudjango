from mcp.server.fastmcp import FastMCP
import os
import json
import unicodedata
from datetime import datetime

mcp = FastMCP(name="flights_server")

FLIGHTS_PATH = os.path.join(os.path.dirname(__file__), "flights.json")

def _load_flights():
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f).get("flights", [])


def _normalize(text: str) -> str:
    """Lowercase ASCII-only comparison helper (handles accents)."""

    return (
        unicodedata.normalize("NFKD", text or "")
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )
    
@mcp.resource("flights://today")

def flights_resource():
    """
    Resource qui expose la liste des vols du jour.
    L'URL 'flights://today' sera visible par Copilot/Claude.
    """
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return f.read()
    
@mcp.tool()
def find_flight(flight_number: str) -> str:
    """Trouve un vol par son numéro (ex: AF1234)"""
 
    flights = _load_flights()
 
    for flight in flights:
        if flight.get("flight_number", "").upper() == flight_number.upper():
            return f"""
                 Vol {flight["flight_number"]} ({flight["airline"]})
            {flight["departure_city"]} → {flight["arrival_city"]}
            Départ : {flight["departure_time"]} | Arrivée : {flight["arrival_time"]}
            Statut : {flight["status"]}
            """
    return f"Vol {flight_number} non trouvé aujourd'hui."


@mcp.tool()
def flights_to(destination: str) -> str:
    """Liste tous les vols à destination d'une ville aujourd'hui."""

    flights = _load_flights()
    matches = [f for f in flights if destination.lower() in f.get("arrival_city", "").lower()]

    if not matches:
        return f"Aucun vol trouvé vers {destination.title()} aujourd'hui."

    result = f"Vols vers {destination.title()} ({len(matches)} trouvé(s)) :\n\n"
    for flight in matches:
        result += (
            f"• {flight.get('flight_number', '?')} ({flight.get('airline', '?')}) → "
            f"{flight.get('arrival_city', '?')} à {flight.get('arrival_time', '?')} – "
            f"{flight.get('status', '?')}\n"
        )

    return result.strip()


@mcp.tool()
def flights_with_status(status: str) -> str:
    """Renvoie les vols ayant un statut donné (ex: retardé)."""

    flights = _load_flights()
    target = _normalize(status)
    matches = [f for f in flights if _normalize(f.get("status", "")) == target]

    if not matches:
        return f"Aucun vol avec le statut '{status}'."

    result = f"Vols avec statut {status} ({len(matches)} trouvé(s)) :\n\n"
    for flight in matches:
        result += (
            f"• {flight.get('flight_number', '?')} ({flight.get('airline', '?')}) → "
            f"{flight.get('arrival_city', '?')} à {flight.get('arrival_time', '?')} – "
            f"Statut : {flight.get('status', '?')}\n"
        )

    return result.strip()


@mcp.tool()
def next_departures_from(departure_city: str, limit: int = 3) -> str:
    """Liste les prochains départs depuis une ville (triés par heure)."""

    flights = _load_flights()
    city_norm = _normalize(departure_city)

    def parse_time(value: str):
        try:
            return datetime.strptime(value, "%H:%M")
        except Exception:
            return datetime.max

    matches = [f for f in flights if _normalize(f.get("departure_city", "")) == city_norm]
    matches.sort(key=lambda f: parse_time(f.get("departure_time", "")))

    if not matches:
        return f"Aucun départ trouvé depuis {departure_city}."

    trimmed = matches[: max(1, limit)]
    result = f"Prochains départs depuis {departure_city.title()} ({len(trimmed)} affiché(s)) :\n\n"
    for flight in trimmed:
        result += (
            f"• {flight.get('flight_number', '?')} ({flight.get('airline', '?')}) → "
            f"{flight.get('arrival_city', '?')} à {flight.get('departure_time', '?')} – "
            f"Statut : {flight.get('status', '?')}\n"
        )

    return result.strip()

if __name__ == "__main__":
    mcp.run(transport="stdio")
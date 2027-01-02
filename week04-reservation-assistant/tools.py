import json
import os
from datetime import date
import httpx

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")


def rooms_with_yen(rooms: list[dict]) -> str:
    """Write each price as ¥15,000, so Claude does not have to guess the currency."""
    return json.dumps([{**room, "price_per_night": f"¥{room['price_per_night']:,}"} for room in rooms],
                      ensure_ascii=False)


def check_availability(check_in: str, guests: int, nights: int) -> str:
    response = httpx.get(
        f"{API_BASE}/availability",
        params={"check_in": check_in, "guests": guests, "nights": nights},
    )
    response.raise_for_status()
    return rooms_with_yen(response.json())

def create_booking(room_id: int, check_in: str, guests: int, nights: int) -> str:
    response = httpx.post(
        f"{API_BASE}/bookings",
        json={"room_id": room_id, "check_in": check_in, "guests": guests, "nights": nights},
    )
    response.raise_for_status()
    return response.text

def get_booking(booking_id: int) -> str:
    response = httpx.get(f"{API_BASE}/bookings/{booking_id}")
    response.raise_for_status()
    return response.text


def cancel_booking(booking_id: int) -> str:
    response = httpx.delete(f"{API_BASE}/bookings/{booking_id}")
    response.raise_for_status()
    return response.text

TOOLS = [
    {
        "name": "check_availability",
        "description": (
        "Check which rooms are free for every night of a stay, given the check-in date, "
        "number of guests, and number of nights. Use this before offering a booking or "
        "answering any question about room availability. Returns each free room with its id, "
        "name, price per night, and capacity. "
        "All prices are in Japanese yen. In every language, write each price only as ¥ and the number, for example ¥15,000. "
        "The hotel has Single, Double, and Family rooms; if one is missing from the results, "
        "it is already booked for those dates or too small for the group. "
        "Does not reserve anything."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "check_in": {"type": "string", "description": "Check-in date as YYYY-MM-DD, e.g. 2026-12-24"},
                "guests": {"type": "integer", "description": "Number of guests, from 1 to 10"},
                "nights": {"type": "integer", "description": "Number of nights, from 1 to 10. Ask the customer if they have not said."},
            },
            "required": ["check_in", "guests", "nights"],
        },
    },
    {
        "name": "create_booking",
        "description": "Create a booking for a room. Only call this after you have checked availability with check_availability and the customer has confirmed the room, check-in date, number of guests, and number of nights. Returns the new booking, including its id.",
        "input_schema": {
            "type": "object",
            "properties": {
                "room_id": {"type": "integer", "description": "Room id from the check_availability results"},
                "check_in": {"type": "string", "description": "Check-in date as YYYY-MM-DD, e.g. 2026-12-24"},
                "guests": {"type": "integer", "description": "Number of guests, from 1 to 10"},
                "nights": {"type": "integer", "description": "Number of nights, from 1 to 10"},
            },
            "required": ["room_id", "check_in", "guests", "nights"],
        },
    },
    {
        "name": "get_booking",
        "description": "Get the details of one existing booking by its id. Use this when the customer asks about a booking they already made. Returns the room, check-in date, guests, and nights. Does not change anything.",
        "input_schema": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking id, a positive whole number"},
            },
            "required": ["booking_id"],
        },
    },
    {
        "name": "cancel_booking",
        "description": "Cancel one existing booking by its id. Only call this after the customer has explicitly confirmed they want to cancel that specific booking. Returns a confirmation message. This cannot be undone.",
        "input_schema": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking id to cancel"},
            },
            "required": ["booking_id"],
        },
    },    
]

CONFIRM_REQUIRED = {"create_booking", "cancel_booking"}

def check_input(tool_input: dict) -> str | None:
    """Return an error message if an input is not allowed, otherwise None."""
    try:
        if "check_in" in tool_input:
            date.fromisoformat(tool_input["check_in"])
        if "guests" in tool_input and not 1 <= tool_input["guests"] <= 10:
            return "guests must be between 1 and 10."
        if "nights" in tool_input and not 1 <= tool_input["nights"] <= 10:
            return "nights must be between 1 and 10."
        for key in ("room_id", "booking_id"):
            if key in tool_input and tool_input[key] < 1:
                return f"{key} must be a positive number."
    except (ValueError, TypeError):
        return "Invalid input: check the date (YYYY-MM-DD) and the numbers."
    return None

def run_tool(name: str, tool_input: dict) -> tuple[str, bool]:
    # if name in CONFIRM_REQUIRED:
    #     print(f"\n[Claude wants to run {name} with {tool_input}]")
    #     answer = input("Customer, do you confirm? (yes/no): ").strip().lower()
    #     if answer not in ("yes", "y"):
    #         return ("The customer did not confirm. Nothing was booked or cancelled.", True)

    try:
        if name == "check_availability":
            return check_availability(**tool_input), False
        if name == "create_booking":
            return create_booking(**tool_input), False
        if name == "get_booking":
            return get_booking(**tool_input), False
        if name == "cancel_booking":
            return cancel_booking(**tool_input), False
        return f"Unknown tool: {name}", True
    except httpx.HTTPStatusError as e:
        return (f"API error {e.response.status_code}: {e.response.text}", True)
    except httpx.RequestError:
        return ("The booking system is unavailable right now. Please try again later.", True)


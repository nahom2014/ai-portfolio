import httpx

API_BASE = "http://127.0.0.1:8000"


def check_availability(check_in: str, guests: int) -> str:
    response = httpx.get(
        f"{API_BASE}/availability",
        params={"check_in": check_in, "guests": guests},
    )
    response.raise_for_status()
    return response.text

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
        "description": "Check which rooms are free for a given check-in date and number of guests. Use this before offering a booking or answering any question about room availability. Returns each free room with its id, name, price per night, and capacity. Does not reserve anything.",
        "input_schema": {
            "type": "object",
            "properties": {
                "check_in": {"type": "string", "description": "Check-in date as YYYY-MM-DD, e.g. 2026-12-24"},
                "guests": {"type": "integer", "description": "Number of guests, from 1 to 10"},
            },
            "required": ["check_in", "guests"],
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


def run_tool(name: str, tool_input: dict) -> tuple[str, bool]:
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
        return f"API error {e.response.status_code}: {e.response.text}", True


if __name__ == "__main__":
    create_booking(room_id=2, check_in="2026-12-28", guests=1, nights=1)
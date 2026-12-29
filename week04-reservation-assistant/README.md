# Hotel Reservation Assistant

A chat assistant that checks room availability and makes, looks up, and cancels hotel bookings.
It replies in the customer's language (tested in Japanese, English, Nepali, and Hindi) and
never changes a booking until the customer clicks **Confirm**.

Built with Python, the Claude API (tool use), FastAPI, Streamlit, and Docker.

![Chat page waiting for confirmation](screenshot.png)

## How it works

```
Customer ──► Streamlit page (app.py)
                  │
                  ▼
             Agent loop (agents.py) ◄──► Claude API
                  │
                  │  Claude asks for a tool; this code decides whether to run it
                  ▼
             Tools (tools.py) ──► Reservation API (FastAPI)
```

1. The customer's message is sent to Claude with a list of four tools:
   `check_availability`, `create_booking`, `get_booking`, `cancel_booking`.
2. Claude either answers or asks for a tool. It never calls the API itself.
3. The code checks the input, asks for confirmation if needed, runs the tool, and sends the result back.
4. Claude writes the reply from the real result.

The agent loop is plain Python with no agent framework, so every step is visible in `agents.py`.

## Safety: rules enforced in code

A prompt is a request, and a model can ignore it. The important rules are also enforced in code.

| Risk | Protection |
|---|---|
| Booking or cancelling without permission | Both tools stop and wait for a **Confirm** click |
| Invalid dates or numbers | `check_input` rejects them before the API is called |
| Double booking or past dates | The API returns 409 or 400, even if the agent makes a mistake |
| Too many bookings | At most 3 per conversation |
| Very long messages | Rejected above 500 characters, before reaching Claude |
| Endless tool calls | At most 5 model calls per turn |
| Reservation API is down | The customer gets a clear message instead of a crash |


## Run it with Docker

You need Docker and an Anthropic API key. Clone both repos into the same folder, because
`compose.yaml` looks for the API next to `ai-portfolio`:

```bash
git clone https://github.com/nahom2014/reservation-api.git
git clone https://github.com/nahom2014/ai-portfolio.git
cd ai-portfolio/week04-reservation-assistant
echo "ANTHROPIC_API_KEY=your-key-here" > .env
docker compose up --build
```

Open http://localhost:8501. To stop, press Ctrl+C and run `docker compose down`.

The containers use Japan time (`TZ` in each `Dockerfile`).

## Run it without Docker

You need Python 3.12+, [uv](https://docs.astral.sh/uv/), and an Anthropic API key.


**1. Start the reservation API** ([separate repo](https://github.com/nahom2014/reservation-api)):

```bash
git clone https://github.com/nahom2014/reservation-api.git
cd reservation-api
uv run uvicorn app:app
```

**2. In a second terminal, start the assistant:**

```bash
git clone https://github.com/nahom2014/ai-portfolio.git
cd ai-portfolio/week04-reservation-assistant
echo "ANTHROPIC_API_KEY=your-key-here" > .env
uv run streamlit run app.py
```

Open http://localhost:8501. For a terminal version, run `uv run python agents.py`.

## Example (Japanese, shortened)

> **Customer:** 2026年12月28日に1名で1泊、ダブルルームはありますか？
>
> **Assistant:** はい、2026年12月28日、1名、1泊でダブルルームの空きがあります。料金: 1泊 15,000。ご予約をご希望でしたら「はい」とお返事ください。
>
> **Customer:** はい
>
> *(The page shows Confirm and Cancel. The customer clicks Confirm.)*
>
> **Assistant:** ご予約が確定しました。予約ID: 3

## Known limitations

- **No login.** Anyone who knows a booking ID can view or cancel it.
- **Bookings are kept in memory** and are lost when the API restarts.
- **The booking limit is per conversation**, so starting a new chat resets it.
- **Tested by hand.** There are no automated tests yet.

## What I learned

- Claude only *asks* to use a tool. My code decides whether to run it.
- Prompt rules were not always enough. The assistant once suggested a 6-person room that does not
  exist, so I gave it the room facts and kept the hard limits in code.
- Testing the booking cap exposed a double-booking bug in the API.
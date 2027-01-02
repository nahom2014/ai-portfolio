# Hotel Reservation Assistant

A chat assistant that checks room availability and makes, looks up, and cancels hotel bookings.
It replies in the customer's language (tested in Japanese, English, Nepali, and Hindi) and
never changes a booking until the customer clicks **Confirm**.

Built with Python, the Claude API (tool use), FastAPI, Streamlit, and Docker.

![Chat page waiting for confirmation](screenshot.png)



## Demo

**[Watch the 45-second video](images/demo.mp4)**, recorded on my phone. The app ran on AWS with https
in January 2027. I deleted the server afterwards to save cost.

| The customer must click Confirm | Booking in Japanese |
|---|---|
| <img src="images/confirm.png" width="300"> | <img src="images/japanese.png" width="300"> |

| The same chat, now in Hindi | The 4th booking is refused |
|---|---|
| <img src="images/hindi.png" width="300"> | <img src="images/limit.png" width="300"> |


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
| Strangers using the demo | An access code is needed before the chat opens |
| High costs | At most 100 messages per day for all visitors together |

## Results

`check.py` has 15 test conversations in English, Japanese, Nepali, Hindi, and Korean, and runs each one
twice because the model's answers change. It checks which tool the bot uses, the values it sends, and the
reply. It uses a fake hotel API, so no real bookings are made.

| Version | 12 questions, asked twice | 3 new questions, written after the fixes |
|---|---|---|
| Before | 14/24 (58%) | not measured |
| After | 24/24 (100%) | 6/6 |

What was wrong, and how it was fixed:

- **Wrong currency.** The API returns only a number, so the bot guessed from the customer's language:
  rupees in Nepali and Hindi. The tool description now says that prices are in yen and shows an example.
- **Impossible offers.** The bot offered another date to groups too big for any room, because the prompt
  told it to. That rule was changed.

The model costs about $0.04 for 100 conversations, and one conversation takes about 2 seconds.
Run the test with `uv run check.py`.
Two more tests change the language in the middle of a chat, because a phone test showed Japanese answers to
a Hindi question. The old version scored 6/12. A clearer rule in the prompt did not help. Now the code finds
the language of each message. When it changes, Claude gets only the facts (rooms and bookings), not the old
messages. In 9 test chats in English, Japanese, Nepali, and Hindi, every answer was in the right language.
Prices are now sent to Claude as ¥9,000, not 9000, so it does not guess the currency.


## Run it with Docker

You need Docker and an Anthropic API key. Clone both repos into the same folder, because
`compose.yaml` looks for the API next to `ai-portfolio`:

```bash
git clone https://github.com/nahom2014/reservation-api.git
git clone https://github.com/nahom2014/ai-portfolio.git
cd ai-portfolio/week04-reservation-assistant
echo "ANTHROPIC_API_KEY=your-key-here" > .env
echo "ACCESS_CODE=choose-your-own-code" >> .env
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
echo "ACCESS_CODE=choose-your-own-code" >> .env
uv run streamlit run app.py
```

Open http://localhost:8501. For a terminal version, run `uv run python agents.py`.

## Example (Japanese, shortened)

> **Customer:** 2026年12月28日に1名で1泊、ダブルルームはありますか？
>
> **Assistant:** はい、2026年12月28日、1名、1泊でダブルルームの空きがあります。料金: 1泊 ¥15,000。ご予約をご希望でしたら「はい」とお返事ください。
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
- **The test is small** and uses a fake API, so it does not test the real API or the web page.
- **The bot sometimes offers to find a booking by name or date**, but it can only search by booking ID.
- **The daily message count is kept in memory**, so restarting the app sets it back to 0.
- **The bot may say a booking succeeded when it did not.** This may have happened in 1 of 9 test chats, after
  the limit of 3 bookings. The cause is not confirmed yet.

## What I learned

- **Claude does not call the API by itself.** It analyzes the request and says which tool is needed.
  My program then calls the API.
- **Testing one thing can reveal another bug.** I was testing the limit of 3 bookings per
  conversation. When I used the same check-in date and room type again, the API accepted it, and
  that is how I found the double-booking bug.
- **Important rules need a double guard.** Claude can make a mistake even when the prompt has the
  rule, but the code applies the rule every time.
- **If the data is unclear, the AI guesses.** The API sent only a number for the price, so the bot chose
  the currency from the customer's language and said rupees. Telling it that prices are in yen, with an
  example, fixed it.
- **One right answer can be luck.** AI can answer the same question differently each time, so I ask every
  question twice to measure the accuracy better.
  
import datetime
import json

import anthropic
from dotenv import load_dotenv

from tools import TOOLS, CONFIRM_REQUIRED, check_input, run_tool

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM = """You are a hotel reservation assistant.
Use the tools to check availability, create bookings, look up bookings, and cancel bookings.
Never invent prices, availability, or booking details. If a tool fails, say so honestly.
Before you create or cancel a booking, summarize the details (room, dates, guests, nights) and ask the customer to confirm. Only call the tool after a clear yes.
Do not promise to check again later or contact anyone on the customer's behalf. You can only help during this conversation.
Reply in the same language the customer uses.
Only say a booking exists if a tool result in this conversation shows it. Do not rely on memory for booking status or availability.
Each booking is for one room. The largest room holds 4 guests (Family). Never suggest splitting a group into several bookings, and never suggest a room for more guests than its capacity.
If the customer asks for more than 4 guests, say that one room cannot hold that many guests on any date, and offer to check a smaller group. Do not suggest another date or any other way to arrange the group.
Only offer rooms, prices, or availability that a tool result in this conversation shows.
Reply directly in the customer's language. Do not announce the language or comment on it.
"""

def log(event, data):
    record = {"time": datetime.datetime.now().isoformat(), "event": event, "data": data}
    with open("conversation.log", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

MAX_BOOKINGS_PER_CONVERSATION = 3

def new_state():
    return {"bookings_made": 0}


MAX_MESSAGE_CHARS = 500

def check_message(text):
    """Return a note for the customer if the message is too long, otherwise None."""
    if len(text) > MAX_MESSAGE_CHARS:
        return f"Your message is too long ({len(text)} characters). Please keep it under {MAX_MESSAGE_CHARS} characters."
    return None

def tool_result(block, output, is_error):
    return {
        "type": "tool_result",
        "tool_use_id": block.id,
        "content": output,
        "is_error": is_error,
    }

def run_until_reply(messages, state):
    """Ask Claude until it gives a text answer, or until it asks for a tool that needs confirmation.
    Returns ("text", answer) or ("confirm", pending)."""
    for _ in range(5):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            thinking={"type": "disabled"},
            system=f"Today's date is {datetime.date.today().isoformat()}.\n{SYSTEM}",
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            answer = "".join(block.text for block in response.content if block.type == "text")
            messages.append({"role": "assistant", "content": answer})
            log("answer", answer)
            return "text", answer

        messages.append({"role": "assistant", "content": response.content})

        results = []
        gated = None
        for block in response.content:
            if block.type != "tool_use":
                continue
            problem = check_input(block.input)
            if problem:
                results.append(tool_result(block, problem, True))
                continue
            if block.name in CONFIRM_REQUIRED:
                if block.name == "create_booking" and state["bookings_made"] >= MAX_BOOKINGS_PER_CONVERSATION:
                    results.append(tool_result(block, "Booking limit reached for this conversation. Tell the customer they cannot make more bookings here.", True))
                    continue
                if gated is None:
                    gated = block
                else:
                    results.append(tool_result(block, "Only one booking change can be confirmed at a time.", True))
                continue
            output, is_error = run_tool(block.name, block.input)
            log("tool", {"name": block.name, "input": block.input, "output": output, "is_error": is_error})
            results.append(tool_result(block, output, is_error))

        if gated is not None:
            return "confirm", {"block": gated, "results": results}

        messages.append({"role": "user", "content": results})

    sorry = "Sorry, I could not finish this request. Please contact our front desk."
    messages.append({"role": "assistant", "content": sorry})
    log("limit_reached", sorry)
    return "text", sorry


def finish_confirmed(messages, pending, approved, state):
    block = pending["block"]
    if approved:
        output, is_error = run_tool(block.name, block.input)
        if block.name == "create_booking" and not is_error:
            state["bookings_made"] += 1
    else:
        output, is_error = "The customer did not confirm. Nothing was booked or cancelled.", True
    log("tool", {"name": block.name, "input": block.input, "output": output,
                 "is_error": is_error, "approved": approved})
    messages.append({"role": "user", "content": pending["results"] + [tool_result(block, output, is_error)]})




if __name__ == "__main__":
    messages = []
    state = new_state()
    print("Hotel assistant. Type 'quit' to exit.")
    while True:
        user_message = input("You: ").strip()
        if user_message.lower() in ("quit", "exit"):
            break
        if not user_message:
            continue
        problem = check_message(user_message)
        if problem:
            print("Assistant:", problem)
            continue
        messages.append({"role": "user", "content": user_message})
        log("user", user_message)

        kind, data = run_until_reply(messages, state)
        while kind == "confirm":
            block = data["block"]
            print(f"\n[Claude wants to run {block.name} with {block.input}]")
            answer = input("Customer, do you confirm? (yes/no): ").strip().lower()
            finish_confirmed(messages, data, approved=answer in ("yes", "y"), state=state)
            kind, data = run_until_reply(messages, state)
        print("Assistant:", data)


# if __name__ == "__main__":
#     messages = []
#     print("Hotel assistant. Type 'quit' to exit.")
#     while True:
#         user_message = input("You: ").strip()
#         if user_message.lower() in ("quit", "exit"):
#             break
#         if not user_message:
#             continue
#         messages.append({"role": "user", "content": user_message})
#         log("user", user_message)
#         print("Assistant:", chat(messages))
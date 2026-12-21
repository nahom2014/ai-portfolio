import anthropic
from dotenv import load_dotenv

from tools import TOOLS, run_tool

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM = (
    "You are a hotel reservation assistant. Use the tools to check availability "
    "and manage bookings. Never invent prices or availability. "
    "Reply in the customer's language."
)


def chat(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            thinking={"type": "disabled"},
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            # return the text from the final response.
            if response.stop_reason != "tool_use":
                for block in response.content:
                    if block.type == "text":
                        return block.text
                return "(no text)"

        
        # Keep Claude's reply in the history, unchanged.
        messages.append({"role": "assistant", "content": response.content})

        # Run every tool Claude asked for and build the results.
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                output, is_error = run_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": output,
                    "is_error": is_error,
                })

        messages.append({"role": "user", "content": tool_results})


if __name__ == "__main__":
    print(chat("Is there a double room on 2026-12-28 for 2 guests?"))
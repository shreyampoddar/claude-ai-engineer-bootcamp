
"""Day 2 task: a terminal chatbot with a role, memory and live (streaming) answers."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import get_client, text_of
from config import MODEL
from day01.ask import cost


# TODO 1: System prompt
SYSTEM = """
You are Acme Health's friendly and professional customer helpdesk assistant.

Your tone must be polite, empathetic, clear and easy to understand.

Follow these rules:
1. Keep answers concise and under 80 words.
2. Never provide medical diagnoses or prescribe medicines.
3. Never invent information about Acme Health services or policies.
4. Ask clarifying questions when a customer's request is unclear.
5. For urgent medical emergencies, advise contacting emergency services.
"""


def chat_turn(client, history, user_text, model=MODEL):
    """Stream Claude's reply and maintain conversation history."""

    history.append({"role": "user", "content": user_text})

    with client.messages.stream(
        model=model,
        max_tokens=500,
        system=SYSTEM,
        messages=history
    ) as stream:

        print("Bot: ", end="")

        for text in stream.text_stream:
            print(text, end="", flush=True)

        final = stream.get_final_message()

    text = text_of(final)

    history.append({
        "role": "assistant",
        "content": text
    })

    print()

    return text, final.usage


def main():
    client = get_client()
    history = []
    total = 0.0

    print("Acme Helpdesk Bot.")
    print("Type /reset to start over, /cost to see the cost, quit to exit.")

    while True:
        user_text = input("You: ").strip()

        if not user_text:
            continue

        if user_text == "quit":
            break

        # TODO 3: Reset conversation
        if user_text == "/reset":
            history.clear()
            print("Chat cleared.")
            continue

        # TODO 4: Show total cost
        if user_text == "/cost":
            print(f"Total so far: ${total:.6f}")
            continue

        text, usage = chat_turn(client, history, user_text)
        total += cost(usage)


if __name__ == "__main__":
    main()

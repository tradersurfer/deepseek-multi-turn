"""
deepseek_multi_turn.py
----------------------
Multi-turn conversation with DeepSeek-R1 via the OpenAI SDK.
Supports extended thinking (reasoning_content) display and full
conversation history across turns.

Usage:
    python deepseek_multi_turn.py
    python deepseek_multi_turn.py --model deepseek-chat
    python deepseek_multi_turn.py --system "You are a CFO analyst."
    python deepseek_multi_turn.py --no-thinking

Models:
    deepseek-reasoner  → DeepSeek-R1 (extended thinking, default)
    deepseek-chat      → DeepSeek-V3 (fast, no reasoning trace)
"""

import os
import argparse
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ── Config ───────────────────────────────────────────────────────────────────

DEFAULT_MODEL  = "deepseek-reasoner"
DEFAULT_SYSTEM = (
    "You are a sharp, direct assistant. "
    "Think carefully before answering. Be concise and specific."
)
BASE_URL = "https://api.deepseek.com"

# ── Argument Parsing ─────────────────────────────────────────────────────────

def parse_args():
    p = argparse.ArgumentParser(description="DeepSeek multi-turn conversation with extended thinking")
    p.add_argument("--model",      default=DEFAULT_MODEL,  help="DeepSeek model to use")
    p.add_argument("--system",     default=DEFAULT_SYSTEM, help="System prompt")
    p.add_argument("--no-thinking", action="store_true",   help="Hide reasoning trace")
    p.add_argument("--max-tokens", type=int, default=8000, help="Max tokens per response")
    return p.parse_args()

# ── Client ───────────────────────────────────────────────────────────────────

def get_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError(
            "DEEPSEEK_API_KEY not set. "
            "Copy .env.example to .env and add your key from platform.deepseek.com"
        )
    return OpenAI(api_key=api_key, base_url=BASE_URL)

# ── Chat ─────────────────────────────────────────────────────────────────────

def chat(
    client: OpenAI,
    history: list[dict],
    model: str,
    max_tokens: int,
    show_thinking: bool,
) -> tuple[str, str | None]:
    """
    Send current history to DeepSeek and return (answer, reasoning).
    reasoning is None for deepseek-chat (no extended thinking).
    """
    response = client.chat.completions.create(
        model=model,
        messages=history,
        max_tokens=max_tokens,
    )

    message   = response.choices[0].message
    answer    = message.content or ""
    reasoning = getattr(message, "reasoning_content", None)

    return answer, reasoning

# ── Display ──────────────────────────────────────────────────────────────────

SEPARATOR = "─" * 60

def print_thinking(reasoning: str | None) -> None:
    if not reasoning:
        return
    print(f"\n\033[90m{SEPARATOR}")
    print("🧠 REASONING TRACE")
    print(SEPARATOR)
    print(reasoning.strip())
    print(f"{SEPARATOR}\033[0m")

def print_answer(answer: str) -> None:
    print(f"\n\033[1m\033[97m🤖 Assistant:\033[0m\n{answer.strip()}\n")

def print_header(model: str) -> None:
    print(f"\n\033[1m\033[93m{'═' * 60}")
    print(f"  DeepSeek Multi-Turn · {model}")
    print(f"{'═' * 60}\033[0m")
    print("  Type your message and press Enter.")
    print("  Commands: 'quit' / 'exit' to stop · 'clear' to reset history")
    print(f"\033[93m{'═' * 60}\033[0m\n")

# ── Main Loop ────────────────────────────────────────────────────────────────

def main() -> None:
    args   = parse_args()
    client = get_client()

    show_thinking = not args.no_thinking and args.model == "deepseek-reasoner"

    print_header(args.model)

    # Conversation history — persists across turns
    history: list[dict] = [
        {"role": "system", "content": args.system}
    ]

    turn = 0

    while True:
        try:
            user_input = input("\033[1m\033[96m👤 You:\033[0m ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nConversation ended.")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            print("\nConversation ended.")
            break

        if user_input.lower() == "clear":
            history = [{"role": "system", "content": args.system}]
            turn = 0
            print("\n\033[90mHistory cleared. Starting fresh.\033[0m\n")
            continue

        # Add user turn to history
        history.append({"role": "user", "content": user_input})
        turn += 1

        print(f"\n\033[90mTurn {turn} · thinking...\033[0m", end="", flush=True)

        try:
            answer, reasoning = chat(
                client=client,
                history=history,
                model=args.model,
                max_tokens=args.max_tokens,
                show_thinking=show_thinking,
            )
        except Exception as e:
            print(f"\n\033[91mError: {e}\033[0m\n")
            # Remove the user turn we just added so history stays clean
            history.pop()
            turn -= 1
            continue

        print("\r" + " " * 40 + "\r", end="")  # clear "thinking..." line

        if show_thinking:
            print_thinking(reasoning)

        print_answer(answer)

        # Add assistant turn to history
        # Note: deepseek-reasoner history must use content only (not reasoning_content)
        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    main()

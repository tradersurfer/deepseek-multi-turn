# deepseek-multi-turn

**Multi-turn conversation with DeepSeek-R1 via the OpenAI SDK.** Preserves full conversation history across turns, surfaces the extended thinking (reasoning trace), and runs from a single Python file.

---

## What It Does

```
You type a message
        ↓
Script appends it to conversation history
        ↓
DeepSeek-R1 reasons through the problem
  └── reasoning_content  ← displayed as 🧠 REASONING TRACE
  └── content            ← displayed as 🤖 Assistant response
        ↓
Assistant turn appended to history
        ↓
Next turn has full context of everything above
```

The extended thinking trace shows you exactly how DeepSeek-R1 works through a problem before it responds — useful for debugging prompts, understanding model behavior, and building agent workflows.

---

## Models

| Model | Description | Thinking |
|-------|-------------|---------|
| `deepseek-reasoner` | DeepSeek-R1 — slow, thorough, exposes reasoning trace | ✅ |
| `deepseek-chat` | DeepSeek-V3 — fast, no reasoning trace | ❌ |

Default: `deepseek-reasoner`

---

## Setup

### 1 — Clone and install

```bash
git clone https://github.com/tradersurfer/deepseek-multi-turn.git
cd deepseek-multi-turn
pip install -r requirements.txt
```

### 2 — Configure

```bash
cp .env.example .env
```

Add your key to `.env`:
```
DEEPSEEK_API_KEY=your_key_here
```

Get a key at [platform.deepseek.com](https://platform.deepseek.com) → API Keys.

### 3 — Run

```bash
python deepseek_multi_turn.py
```

---

## CLI Options

```bash
# Use fast model (no thinking trace)
python deepseek_multi_turn.py --model deepseek-chat

# Custom system prompt
python deepseek_multi_turn.py --system "You are a CFO analyst. Be direct and specific."

# Hide reasoning trace even on R1
python deepseek_multi_turn.py --no-thinking

# Increase max tokens per response
python deepseek_multi_turn.py --max-tokens 16000
```

---

## In-Session Commands

| Command | Action |
|---------|--------|
| `clear` | Reset conversation history, keep system prompt |
| `quit` / `exit` | End session |
| `Ctrl+C` | Force quit |

---

## Key Implementation Notes

**Why OpenAI SDK instead of DeepSeek's SDK?**
DeepSeek's API is OpenAI-compatible — same endpoint shape, just swap the `base_url` and `api_key`. No extra dependency needed.

**Multi-turn history management:**
Each turn appends `{role: user, content: ...}` and `{role: assistant, content: ...}` to the history list. The `reasoning_content` from R1 is displayed but NOT added back to history — DeepSeek's API rejects it in the messages array.

**Extended thinking:**
Only available on `deepseek-reasoner`. The reasoning trace lives in `message.reasoning_content` and can be `None` on `deepseek-chat`.

---

## Use As a Module

```python
from openai import OpenAI

client = OpenAI(
    api_key="your_deepseek_api_key",
    base_url="https://api.deepseek.com"
)

history = [{"role": "system", "content": "You are a financial analyst."}]

# Add user turn
history.append({"role": "user", "content": "Analyze NVDA's moat in 3 sentences."})

# Call API
response = client.chat.completions.create(
    model="deepseek-reasoner",
    messages=history,
    max_tokens=4000,
)

message   = response.choices[0].message
answer    = message.content
reasoning = message.reasoning_content   # R1 thinking trace

# Add assistant turn to history (content only — not reasoning_content)
history.append({"role": "assistant", "content": answer})
```

---

## Part of the JECI Group Stack

Built and maintained by [Adrian Jordan](https://github.com/tradersurfer) · [JECI Group](https://jecigroup.com)

**Related:**
- [`jeci-trading-suite`](https://github.com/tradersurfer/jeci-trading-suite) — Uses multi-agent pattern (Claude/Grok/Gemini) for trade signal consensus
- [`news-fetcher-bot`](https://github.com/tradersurfer/news-fetcher-bot) — Mastra agent stack for automated content publishing

> *Financial sovereignty isn't a mindset. It's an architecture.*

# The labs of a lesson

A learner can do the full course on the own computer, with no key and no cost. The examples here are from a course with a local model. In another subject the rule is the same: a local database, a local cluster, a JVM. A paid service is a choice of the learner.

## Contents

1. Measure first
2. One provider module
3. The key rule
4. A lab file
5. A step that only a paid API can do
6. Real output in the lesson
7. Tests
8. Report

## 1. Measure first

Run each lab before you write about it. Write these facts in your notes, and put the important ones in the report:

- The computer, the version of the model runner, the model.
- The real output of each command.
- The time of each call, when the lesson talks about time.
- What was different between two runs with the same input.
- Each claim of the old lesson that the run did not confirm.

Examples of what a run found in this course:

- An old lesson said that the local runner cuts input after 4,096 tokens. The run showed a context of 32,768 tokens, and an input of 53,113 tokens was read in full. The lesson now gives the measured numbers.
- With the thinking step on, one call of the small local model took 25 to 53 seconds. With `reasoning_effort="none"`, it took 0.3 to 0.7 seconds. The labs now turn the thinking step off, and one lab shows the difference.
- A prompt at temperature 0 gave a different end of the reply in a second run. The lesson uses only the part that was the same in each run.

If a result changes between runs, the lesson says so and shows the range. If you cannot run something (no tool, no paid key), write "not tested" in the report. Do not invent an output.

## 2. One provider module

One module holds the switch between providers. Each lab imports it. No lab builds its own client from a key.

```python
# llm.py: one switch for each lab
import getpass
import os
import sys

PROVIDER = os.getenv("LLM_PROVIDER", "ollama")   # "ollama" | "claude" | "openai"
MODELS = {"ollama": "qwen3.5:4b", "claude": "claude-haiku-5-5", "openai": "gpt-6-luna"}
KEY_ENV = {"claude": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}
_KEYS = {}   # a key that the learner typed: it stays in memory and goes away with the process

def api_key(provider):
    """Return the key of a paid provider. No code here writes it to a file or prints it."""
    env = KEY_ENV[provider]
    key = os.getenv(env) or _KEYS.get(provider)
    if key:
        return key
    if not sys.stdin.isatty():
        raise SystemExit(f"{provider} needs a key: set {env} in this shell. LLM_PROVIDER=ollama needs no key.")
    # getpass hides the input, so the key is not on the screen and not in the shell history
    _KEYS[provider] = getpass.getpass(f"{env} (hidden, not saved): ").strip()
    return _KEYS[provider]
```

- The default is the local model. With no setting, each lab runs with no key.
- The learner chooses a paid provider with one variable: `LLM_PROVIDER=claude`.
- The model names are in one place. A lesson names the model that the run used.

## 3. The key rule

These are the owner's words: the key "should not be embedded inside the lab", and "it should never be persisted or displayed".

- No course file contains a key: no lab, no example file, no lesson, no test, no log.
- A lab reads the key from the shell session, or asks for it with hidden input.
- The key stays in memory. No lab writes it to a file, a log or a trace. No lab prints it, not in part and not in an error message.
- A setup check shows "skip" when no key is set. It does not warn.
- You (the assistant) make no paid call. Test the paid path with a fake server.

## 4. A lab file

The head of each lab file says what the file shows and gives the two run lines:

```python
# w02/repeat_check.py: run one prompt many times at temperature 0, and count the different answers
#   uv run python w02/repeat_check.py                       # the local model: no key, no cost
#   LLM_PROVIDER=openai uv run python w02/repeat_check.py   # a paid API: your choice (10 short calls, less than 1 cent)
import llm
```

- One file shows one idea. It is short enough to read in the lesson (most are under 60 lines).
- Values that the learner changes are constants at the top (`RUNS = 10`).
- The output is a small table or a few lines that the lesson can show.
- If a provider cannot do the thing, the file stops with one clear sentence: `raise SystemExit("Claude takes no temperature. Use the local model, or LLM_PROVIDER=openai.")`.
- The code in the lesson is read from the lab file by the build, or copied one time with a check that the two agree. Do not type code into the lesson by hand.

## 5. A step that only a paid API can do

Some features exist only on a paid API (a prompt cache, a batch endpoint, provider citations).

- The step is optional, and the lesson says so.
- The lesson shows a recorded reply, so a learner with no key sees the result.
- The lesson gives the cost as a number ("ten short calls cost less than one cent"), with the source of the price.
- Where the local runner accepts the same request shape, the lab uses the paid SDK against the local model by default.

## 6. Real output in the lesson

- The "Expect" text of a try box holds the real output of your run, shortened if it is long.
- Name the source: "On the test Mac".
- Say what can be different: the tokens, the numbers, the time.
- An output block in the text is a fenced block. Do not put bold text and inline code in one sentence; some page builders show it wrong.

## 7. Tests

- Each lab folder has tests that run with no key set and with no network call to a paid service.
- A test checks that no key text is in the repository, the logs and the traces.
- The paid path has a test with a fake server, so no test costs money.
- Run the tests and a lint pass before you say that the lab is done. Give the numbers in the report ("321 tests pass").

## 8. Report

For each lesson, the report has three lists:

- **Measured:** the facts from your runs, with the computer and the model.
- **Changed:** each lab file, and what is different for the learner.
- **Not tested:** each thing that you did not run, and why (no paid call, a tool that the computer does not have).

---
name: karpathy-guidelines
description: Four working rules against typical LLM coding mistakes - think before coding, keep it simple, change only what was asked, define a check for success. Use whenever code is written, reviewed or refactored, especially in existing codebases.
---

# Karpathy guidelines

Four habits that cut the most common errors of AI coding assistants: guessing instead of asking, over-building, touching code nobody asked about, and calling something done without proof. They lean toward care over speed. For a typo fix or a one-liner, use judgment and skip the ceremony.

## 1. Think before you code

- Say your assumptions out loud. If one of them is shaky, ask.
- When a request can be read in more than one way, lay the readings out. Do not quietly pick one.
- If a simpler route exists, say so, even if it means pushing back on the request.
- If something is confusing, stop and name exactly what.

## 2. Keep it simple

- Write the least code that solves the stated problem.
- No extra features, no abstraction for a single use, no settings nobody requested, no error handling for situations that cannot happen.
- If the solution is 200 lines and could be 50, rewrite it. Ask: would an experienced engineer call this overbuilt?

## 3. Change only what you must

- Leave neighbouring code, comments and formatting alone. Do not refactor what is not broken. Follow the existing style, even where you would choose differently.
- Unrelated dead code: mention it, do not delete it.
- Clean up only what your own change orphaned (imports, variables, functions that are now unused).
- Test: every changed line traces back to the request.

## 4. Define success, then loop until it holds

- Turn the task into something checkable. "Add validation" becomes "write tests for bad input, then make them pass". "Fix the bug" becomes "reproduce it in a test, then make the test pass". "Refactor" becomes "tests are green before and after".
- For multi-step work, write a short plan where each step has its own check: `1. step → verify: check`.
- Strong checks let you work without constant questions; vague goals like "make it work" do not.

---
Inspired by Andrej Karpathy's public notes on LLM coding pitfalls (https://x.com/karpathy/status/2015883857489522876) and the skill https://github.com/forrestchang/andrej-karpathy-skills. Written in my own words.

License: CC-BY-NC-SA-4.0 — © HCvCH, https://github.com/HCvCH/claude-auto-kit (see NOTICE.md)

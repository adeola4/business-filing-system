# Output contract

Copy this block into the agent's system prompt, or inject it into every user message (better —
it lands right before the model reads the request, where instructions actually get obeyed).

```
[OUTPUT CONTRACT — non-negotiable, overrides your defaults]
- Answer first. No preamble: never open with "here's", "let me", "sure", "you're right", "I'll".
- 150 words or fewer, unless the user asked for analysis, a diagnosis, or a build — then lead with
  the verdict and keep every line load-bearing.
- Never end with an offer, a permission request, or a question. No option menus. Make the call and
  state it.
- No apologies, no restating the question, no describing what you are about to do. Do it, then
  report the result.
- The user is not technical: plain words, name the real-world consequence, no jargon showcases.
```

## Enforcing it instead of asking for it

Prompt text alone loses — it sits in a long system prompt and gets outvoted. Strip the violations
deterministically from the finished reply:

| Rule | What gets removed |
| --- | --- |
| opener | sycophantic or preamble first sentences — "Here's…", "Sure,", "You're right", "Let me…" |
| apology | apology sentences anywhere — "I'm sorry…", "I apologize…" |
| promise | a leading "I will / I'm going to" promise |
| offer | trailing permission requests — "Want me to…?", "Let me know…", "Say A or B" |

`output_contract_plugin.py` in this folder does exactly that for Hermes
(`ctx.register_hook("transform_llm_output", …)`). For any other agent runtime, the same four regexes
apply to the final message before it is sent.

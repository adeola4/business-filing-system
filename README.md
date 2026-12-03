# Filing system

One folder per business. You write one file. The work comes out the other side.

```
businesses/
  01-example-business/
    business.md   <- you write this. The model, plainly.
    out/          <- the output lands here
```

That is the whole system. No database, no dashboard, no setup.

## Add a business

Copy `template/`, rename it, fill in `business.md`. Nothing else is required.

## Get output

Write the job as a sentence at the bottom of `business.md` — "what I need this week is …" — and ask
the agent. It reads the file, does the work, writes the result into `out/`, and tells you in chat
where the file is.

## Why files and not chat

Chat history is a transcript: it gets compressed, summarised and lost. A folder is the business.
The agent is replaceable; the folder is not. Any agent that can read markdown can pick up any folder
and continue.

## What is in here

| Path | What it is |
| --- | --- |
| `template/` | The blank business folder. Copy this. |
| `examples/example-business/` | A filled-in example: the model plus one output, so you can see the shape. |
| `enforcement/` | The reply contract — the rules the agent must obey, as text and as runnable code. |
| `AGENT-HANDOFF.md` | Instructions for a new agent taking over. Give it this file. |

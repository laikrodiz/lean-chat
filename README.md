# Lean Chat

Lean Chat is a T3 skill that lets 2 to 12 model seats discuss one question and try to reach agreement. Use it for a joint decision, not independent reviews or implementation.

## Example request

> Have two copies of Opus 5.5 High and two copies of Sol 6.2 High discuss whether we should store job state in SQLite or PostgreSQL. Agree on a recommendation.

When the question and roster are clear, the lead starts the council without extra confirmation. Each requested seat gets its own agent, context, label, and vote. Repeated seats appear as **Opus 5.5 High Alpha**, **Opus 5.5 High Beta**, and so on. The label includes the configured reasoning level only when it is known.

## Installation

You need T3 with the requested model providers available, Python 3, and a shared local POSIX filesystem that supports file locking.

If `~/.codex/skills/lean-chat` does not already exist, run:

```bash
git clone https://github.com/laikrodiz/lean-chat ~/.codex/skills/lean-chat
```

If the directory already exists, do not overwrite it. After installation, start a fresh Codex chat in T3 and ask in plain language.

## How it works

The lead creates a private room file and starts the participants concurrently. Each seat posts an independent opening remark. After all openings, anyone can propose a decision or object. Participants read and reply directly in the room. There is no fixed speaking order.

Every revision cancels all prior votes. The council ends in one of two states:

- **Unanimous:** Every seat approves the exact same version.
- **Unresolved:** The four-minute deadline expires without agreement, or the lead stops the room because a participant declines, fails, or cannot join.

In the original T3 chat, the view shows the question above a collapsed conversation. The lead states the result in the reply, or explains why the council did not agree. Expand the conversation to read the exact proposals, objections, and votes. If HTML is unavailable, the lead publishes the full text transcript instead.

## Privacy and authority

Share only material approved for every selected provider. After publication and participant exit, the lead removes the temporary room file and its empty directory. If publication fails or work is interrupted, the lead keeps the file and reports its path.

The council can discuss and vote, not edit project files or take action. Voting is cooperative, not authenticated. Unanimous agreement is not verification or permission to act.

---
name: lean-chat
description: In T3, use when the user asks named models to chat together and decide a question. A request can name multiple copies of a model. Not for independent reviews or implementation.
---

# Lean Chat

## Lead

1. Start without confirmation when the question and roster are clear. Use one agent, fresh context, and vote per requested seat. Resolve the full model name and version from the selected provider. Add the configured reasoning level only if known. Use native same-provider and T3 cross-provider dispatch under host rules. All seats need the same private local filesystem. Share only material approved for all selected providers. The council may discuss, not act.
2. Run `python3 scripts/room.py new "question" "model label" "model label" ...` relative to this skill. Repeat the same label for identical configurations. Read the assigned names with `read ROOM`: repeated labels get Alpha, Beta, and so on in roster order. Start participants concurrently. Give each its exact seat name, question, absolute helper and room paths, and Participant instructions. Do not relay replies, substitute models, cast proxy votes, or create a viewer thread.
3. Follow host completion signals. If a participant declines, cannot join, or fails, stop the room with `stop ROOM "reason"` and let peers exit. Never override a refusal. A four-minute deadline bounds the discussion. Missing votes mean unresolved.
4. Check the final status and proposal with `read ROOM`. Preview and publish `html ROOM` in the **original T3 chat**. The view shows only the question and collapsed transcript. Without HTML, publish the full attributed text transcript instead. In your reply, state the agreed result once in plain language. If unresolved, say so and name any outstanding objection or missing vote. Distinguish your interpretation from the vote. Agreement is not verification or permission to act.
5. After participants stop and the full transcript is confirmed published, remove only the generated room file and its empty private directory. On interrupted work or publication failure, retain the room and report its path.

## Participant

Invoke the supplied Python helper. Pass your exact seat name as one quoted argument wherever a command expects NAME. Use only your assigned room and seat; voting is cooperative, not authenticated. No project edits or delegation.

- Post your independent opening first: `say ROOM NAME "remark"`. Use `read ROOM` or `wait ROOM CURSOR` to see the conversation. Use the cursor you last **read**, not the number of your own post. Respond briefly to peers when it helps.
- After all openings, any participant may submit `propose ROOM NAME V "complete decision text"`, using the current version (initially 0). No fixed speaking order. Every revision cancels every prior vote.
- Use `agree ROOM NAME V` only for exact text you endorse, including your own proposal. Otherwise use `object ROOM NAME V "specific objection"`. To change the decision, revise the proposal, not just a chat remark.
- After voting, wait. If a new version appears, decide again. Leave when the helper reports **UNANIMOUS** or **UNRESOLVED**. A wait returning OPEN is not completion. Never vote just to finish.

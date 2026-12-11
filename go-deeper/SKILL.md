---
name: go-deeper
description: >-
  Turn a task into the deeper version of itself before any work starts. Use
  when the user says "go deeper on this", "give me the deeper version", "go deeper",
  "what would a pro do here", or types /go-deeper. It is for work where the
  thinking matters: research, strategy, a framework, a page that has to teach,
  a model or study. Never use it for a quick job. It answers four questions
  about the task, names the files it would read, rewrites the request in full,
  and waits for the user's go before doing anything.
---

# Go Deeper

The user wants a deeper version of the task in front of them: what a top professional would do, starting from raw material, checked by something outside the conversation. A bigger version means more sections, more options, more length. This skill aims for depth, and it stops before any work starts so the user can cut what they don't want.

## The prompt

From Felix Rieseberg's essay, word for word:

> "I want a deeper version of this task, not a bigger one. Before rewriting it: (1) say what a top professional in this field would do here that I'm not asking for; (2) name the rawest material they would start from instead of what has already been digested for me; (3) name the specific methods and tools they would use; (4) say what, other than you or me, would show the result is right. Then rewrite my prompt to ask for exactly that."

## When it runs

The task is whatever the user asked for right before invoking this, or what they name alongside it. If there is no task in the conversation, ask for it in one line and stop.

1. **Answer the four questions for this task**, in plain sentences, one short paragraph each:
   1. What a top professional in this field would do here that the user isn't asking for.
   2. The rawest material they would start from, in place of what has already been digested for them: the transcript over the summary, the export over the dashboard, the primary source over the article about it.
   3. The specific methods and tools they would use, by name.
   4. What, other than the agent or the user, would show the result is right: a test, a number checked against its source, a real user, a backtest, an expert, a prediction that can fail.
2. **Name the files in this folder it would want to read**, as a list of paths with one line each on why. Do not open them yet. Use the folder's map (AGENTS.md, README, or a directory listing) to find them; listing names is fine, reading contents waits for the go.
3. **Write the rewritten request in full**, as the prompt the user would send: the task, the raw material to start from, the methods, the check that proves it, and what done looks like. It has to stand on its own, so a fresh session could run it without this conversation.
4. **Ask what to take out**, in one line, and wait. Start nothing until the user says go: no file reads, no searches, no edits, no subagents.

When the user replies, apply their cuts to the rewritten request, show the final version only if they changed it, and then do the work it describes.

## Rules

- Plain sentences. Follow the `anti-ai-slop` rules (no em dashes, no "X, not Y" constructions of your own, no filler). The quoted prompt above stays exactly as written.
- Be specific to this task. "Use primary sources" is the empty version of question 2; "read the 2025 10-K itself" is the real one.
- Depth over size. If the rewritten request is longer than the original mainly because it asks for more pieces, cut it back to the pieces that make the result more right.
- Never start the work before the go, even when the next step looks obvious.

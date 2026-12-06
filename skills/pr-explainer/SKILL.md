---
name: pr-explainer
description: Contract for a PR explainer, a self-contained comprehension aid authored for a finished change or pull request awaiting review. Use at PR review handoff to decide whether a change has conceptual content worth explaining and to write the explainer when it does - two-tier background, intuition before code, a literate diff ordered as an argument, a five-question read-only quiz answerable from the code, and explain-it-back topics. Load explainer-core alongside this skill. For a plan or proposal awaiting a decision before work starts, use plan-explainer instead.
---

# pr-explainer

A PR explainer is a comprehension aid authored for a finished change and delivered beside the pull request.
Automated tests, CI, and risk checks answer "is this right?", while the explainer answers "what did we just become?"
It supplements the PR handoff (PR link, concise summary, risk); it never replaces or delays it.

**Load `explainer-core` before writing anything.**
`explainer-core` owns honesty boundaries, two-tier background, self-contained HTML and escaping rules, figures, explain-it-back behavior, and mechanical checks.
This skill owns the PR triage gate, diff handling, page order, quiz contract, topic selection, and completion bar.

## Triage: most changes get no explainer

**Gate on conceptual content, not line count.**
The quiz is the whole gate: if you cannot write five real, non-gotcha questions with genuine distractors about the change, it carries no conceptual idea worth an explainer — skip it entirely and hand off normally.
A large mechanical diff (bulk renames, test scaffolding, routine migration) fails this bar, while a small diff changing a core decision rule passes it; roughly two in five changes clear the gate.
When the gate fails, skip quietly without narrating the triage decision.

## Inputs

Inspect the authoritative diff for the current PR head against its target branch, **and read the surrounding code**, not just the patch.
Background and intuition describe the system the change lands in, which cannot be inferred reliably from diff hunks alone.

## The page

Write one long top-to-bottom page with a table of contents — not tabs — in this order:

1. **Background** — in the two tiers `explainer-core` defines.
2. **Intuition — the essence before any code** — explain the idea with concrete examples and toy data. When the change alters a decision, walk a small worked case showing the input, what the old rule did, and what the new rule does, using prose and diagrams.
3. **The literate diff — the change as an argument** — attack the real review problem directly: most of a diff is test scaffolding and alphabetical file order makes no argument.
   - Group and order changes so they make the case, never in alphabetical repository order.
   - Lead with the code carrying the core idea; place test churn at the end with a one-line summary of what the tests pin down rather than walking every test line.
   - Put the file path, language, and reason to look immediately before each quoted file or diff block.
   - Keep each claim right beside the code that proves it.
4. **The quiz** — following the contract below.
5. **Explain it back** — the topics below, rendered per `explainer-core`.

The `explainer-core` redundancy pass must preserve all five structural sections above.

## The quiz contract

Keep the quiz alongside explain-it-back because a targeted prediction question can surface a misunderstanding that open conversation misses.

- **Five medium-difficulty, non-gotcha questions** with genuine distractors — plausible wrong answers someone could hold, never three obvious throwaways around one right option.
- **Every question is answerable from the code, not the prose.** Prefer prediction questions ("this input reaches the changed code — what comes out?") anchored to a real `file:line` that the reader can check, and cite that anchor again in the answer explanation. Recall questions over the explainer's prose merely certify the explainer's own misreadings.
- **Distribute the correct option positions and check the key before delivery.** Never leave a constant key (all `B`) or an obvious cycle (`A, B, C, D, A`); vary placements across the five questions (for example `C, A, D, B, C`) so the reader weighs every option on its merits.
- **Keep the question and all four options visible; hide only the answer.** Place the correct answer and per-option explanations (explaining why each wrong option is wrong, not only why the right one is right) inside a collapsed `<details>`/`<summary>`. Never hide the options inside the toggle.
- **Read-only reveals; nothing travels back.** Wire no submit button, no scoring, and no callback. The agent generates the quiz and the reader self-administers it. Never score, grade, nag, or gate a merge on the quiz.

## Topics to offer

Draw each explain-it-back topic from the why and how-it-fits (leaving "what does this input return?" to the quiz):

- the core idea of the change, told in the reader's own words on the worked case from Section 2;
- old behavior enforced by a deleted or replaced line, and where the new code re-establishes or intentionally drops it (include only when behavior was removed or replaced);
- how the changed piece meets its neighbors — what calls it, and what behaves differently downstream.

## Completion criterion

Before delivering the page:

1. Confirm the change cleared the five-question quiz gate.
2. Pass the `explainer-core` mechanical checks (HTML escaping, zero external subresources, no authoring comments, never committed to the branch).
3. Walk the finished page **claim by claim** and trace every claim about system behavior — across both background tiers, the intuition example, callouts, quiz answer explanations, and topics — back to code read directly on this run (not inferred plausibly from diff context alone). Cut any claim you cannot land on a `file:line`, or rewrite it as an open question.
4. Never let authoring or delivering the explainer delay the PR review handoff.

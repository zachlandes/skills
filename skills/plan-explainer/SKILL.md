---
name: plan-explainer
description: Contract for a plan explainer, a self-contained comprehension aid authored when a plan, design, or build proposal awaits a decision before work starts. Use when presenting a plan to approve or choose between, to decide whether it has an idea worth explaining and to write the explainer when it does - RFC-shaped (two-tier background, proposal taught as if already shipped through worked examples, reference pass back over the same examples, drawbacks, rationale and alternatives including doing nothing, unresolved questions, and explain-it-back topics) with existing-system claims traced to code and proposed-system claims marked as predictions. Load explainer-core alongside this skill. For a finished change or PR, use pr-explainer instead.
---

# plan-explainer

A plan explainer is a comprehension aid written when a plan awaits a decision and read before any implementation exists.
Where a PR explainer asks "what did we just become?", a plan explainer asks "should we become that, and is it the right shape?" — making it the cheapest moment to change course.

**Load `explainer-core` before writing anything.**
`explainer-core` owns honesty boundaries, two-tier background, self-contained HTML and escaping rules, figures, explain-it-back behavior, and mechanical checks.
This skill owns the plan triage gate, RFC page structure, two-ledger standard, topic selection, and completion bar.

## What this is not

- **A teacher, not an auditor.** A plan review that audits accuracy against the codebase is a separate artifact; this page teaches the proposal clearly enough that the reader can judge it directly.
- **Not the decision record.** Raise the decision through the normal decision channel with options and a recommendation first, and deliver the explainer beside it; never delay asking the decision to finish an explainer.

## Triage: most plans get no explainer

**Gate on whether there is an idea to teach and a real decision to inform.**
Before drafting, test the two hardest parts in your head:

1. Can you write one concrete guide-level worked example where the proposal changes what the system does?
2. Can you name at least one real drawback and one non-strawman alternative the reader would genuinely weigh?

If either fails, skip the explainer and raise the decision normally.
A small, cheap-to-reverse choice fails this gate regardless of phrasing, whereas a short plan that reshapes subsystem behavior can pass it.
When the gate fails, skip quietly without narrating the triage decision.

## Inputs

Read both the proposal and the **current code** it would land in.
The proposal is a claim about the codebase, not evidence for it: the background, the "today" half of every worked example, and the existing-system ledger must all come from files read directly on this run.

## The page

Write one long top-to-bottom page with a table of contents — not tabs — following the Rust RFC shape:

1. **Background** — in the two tiers `explainer-core` defines. Every claim here describes the existing system and belongs to the existing-system ledger.
2. **What is proposed, taught as if it already shipped** — the guide-level center of gravity. Introduce new named concepts, show how to think about the system, and teach through concrete examples on toy data showing what comes in, what the system does today, and what it does under the proposal. When figures help, draw the current and proposed systems as a matching pair in the same visual language so the difference jumps out.
3. **How it works — back over the same examples** — the reference-level pass. Return to the exact examples from Section 2 (not new ones) to show how the detailed design produces each outcome, and dissect corner cases on those same cases.
4. **Drawbacks — why not to do this** — the real costs stated plainly, including those that argue against your own recommendation.
5. **Rationale and alternatives** — why this design wins over serious alternatives, why those alternatives lost, and **what happens if we do nothing** (doing nothing is always an option and often needs explicit costing).
6. **Unresolved questions** — what must be settled before starting, what can be settled during implementation, and what is deliberately out of scope. Any question requiring the reader's decision is still raised through the normal decision flow.
7. **Explain it back** — the topics below, rendered per `explainer-core`.

The `explainer-core` redundancy pass must preserve all seven structural sections above.

## Two ledgers

A plan explainer describes two systems — the existing one and the proposed one — held to separate, explicit standards:

- **Existing system: traced to code.** Every claim about current behavior lands on a `file:line` read on this run, with real anchors on quoted code. Cut any existing-system claim you cannot land, or rewrite it as an open question.
- **Proposed system: marked as a prediction with its basis named.** Mark every claim about proposed behavior with one consistent visual marker across the page, and name what it rests on — a measurement, prior incident, external source, or explicit inference. An unmarked prediction is a defect because it looks indistinguishable from a traced fact.

Keep the two ledgers visually apart: split any sentence that mixes a traced existing fact with a prediction so the reader always knows which ledger they are reading.

## No quiz by default

A plan explainer carries no quiz unless the reader specifically asks for one over existing behavior.
A PR quiz earns its keep because every question is anchored to real code (`file:line`) rather than testing recall of the author's own prose; a proposed system has no code to anchor against.
The explain-it-back section fills the comprehension role here without needing an answer key.

## Topics to offer

Draw each explain-it-back topic from the decision rather than mechanics alone:

- what the proposal changes, told on the guide-level example in the reader's own words;
- why this design beats the strongest alternative, and what doing nothing would cost;
- which drawback matters most, and what would have to change to flip the decision.

When the reader explains a prediction back, treat the conversation as testing whether the prediction is well founded rather than whether they memorized it.

## Completion criterion

Before delivering the page, pass the `explainer-core` mechanical checks and walk both ledgers **claim by claim** (not a read-through for plausibility):

1. Every claim about the existing system — across both background tiers, the "today" half of worked examples, callouts, alternatives, and topics — traces to code read on this run.
2. Every claim about the proposed system is visibly marked as a prediction with its basis named.
3. Drawbacks are real costs, rejected alternatives are positions someone could seriously hold, and doing nothing is explicitly costed.

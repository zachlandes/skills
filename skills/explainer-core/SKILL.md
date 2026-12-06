---
name: explainer-core
description: Shared contract for comprehension explainers - why an explainer is never a correctness verdict, two-tier background, self-contained HTML and escaping rules, inline SVG figures and predict-then-reveal, standalone concept explainers, ungraded explain-it-back topics, and final mechanical checks. Load standalone for general concept or architecture explainers, or alongside plan-explainer or pr-explainer.
---

# explainer-core

An explainer is a comprehension aid authored as a self-contained page or visual brief and delivered next to the artifact the reader needs to understand.
Use it directly for a general concept, architecture, or subsystem explainer, or pair it with a specialized contract:

- `plan-explainer` explains a proposal awaiting a decision before work starts, answering "should we become that, and is it the right shape?"
- `pr-explainer` explains a finished change at review time, answering "what did we just become?"

This skill owns the rules shared across all explainers: honesty boundaries, two-tier background, self-contained markup and escaping, figures, standalone concept structure, the explain-it-back step, and final checks.
When paired with `plan-explainer` or `pr-explainer`, read both skills together; the specialized skill owns its triage gate, page order, question set, and completion bar.

## What this is not

An explainer is **not a correctness artifact**, and it must never be framed as a second opinion on whether code or a plan is right.
Tests, CI, and code review own correctness, and the reader owns the decision on a plan.
The sharpest risk is a confident misunderstanding rendered as fluent prose, which looks more convincing than the raw diff or plan.
Reading the code fresh avoids the author blind spot, yet a fresh reader can still be confidently wrong.
Two guardrails keep the page honest, and both are load-bearing:

- Quote **real code with real `file:line` anchors** verified on this run so the reader can always drop to ground truth.
- Place the explainer **next to** the diff or plan and never treat it as a replacement.

Write with the clarity and flow of Martin Kleppmann, and never let smooth prose paper over a claim you have not verified against the code.

## Background - two tiers

Every explainer opens on background in two tiers (following Geoffrey Litt's approach):

- **Narrow tier (always):** the specific corner of the existing system the work touches and what the rest of the explainer needs from it.
- **Deep tier (when context is not fresh):** the wider system the narrow tier sits in, why it works that way, and the history that shaped it. Mark it as skippable (for example, inside a collapsed `<details>` or clearly labeled optional section) so a familiar reader passes it in one glance while a rusty reader keeps the whole page.

Do not talk down, and do not pre-trim on the assumption that the reader owns the repository.
Owning a codebase is not the same as holding every subsystem in working memory on the day an explainer lands; when in doubt, write the deep tier and mark it skippable.
Read the surrounding code, not only the diff or proposal, because background describes the system the work lands in.

## Standalone concept or architecture explainers

When explaining an existing subsystem, design pattern, or cross-system comparison with neither a PR diff nor a formal build proposal, use one top-to-bottom page with a table of contents in this order:

1. **Background** in the two tiers above.
2. **Mental model through one concrete example** — trace one realistic scenario end to end, using matching diagrams to show how data or control moves.
3. **How it connects in code** — ground each mechanism in real `file:line` anchors read on this run; if you include future implications or projections, mark every speculative claim visibly as a prediction with its basis named.
4. **Tradeoffs, limits, or edge cases** — where the design bends, fails, or carries real cost.
5. **Explain it back** — the topics section below.

## Self-contained markup and escaping

Author every explainer as self-contained inline HTML so it renders cleanly inside sandboxed cards, mobile browsers, or offline files with **zero external subresources**: no CDN scripts, no external stylesheets, no web fonts, no remote images, and no `fetch` or `XHR`.

- **No CDN diff or diagram libraries.** Do not import libraries such as `@pierre/diffs` or CDN-loaded Mermaid. Render quoted code and diffs as inline-styled selectable text with `file:line` anchors (never screenshots of code), and render every diagram as **inline SVG**.
- **Survive mobile Safari.** Set `-webkit-text-size-adjust: 100%` and `text-size-adjust: 100%` on `body` (or the root wrapper) so iOS Safari does not auto-inflate multi-line `<pre>` or diff blocks well past surrounding prose.
- **HTML-escape every literal everywhere.** Escape `&` to `&amp;`, `<` to `&lt;`, and `>` to `&gt;` in every region that quotes code, paths, identifiers, or commands — prose, callouts, file-path headings, figure captions, inline SVG text nodes, quiz options and explanations, topics, and every diff line. Skipping this silently strips angle-bracket placeholders such as `state/<id>.json` or breaks shell redirects like `2>&1`.
- **Wrap quoted literals in `<code>`.** Outside diff blocks, wrap inline paths, identifiers, tags, and commands in `<code>`. Inside diff blocks, keep every code line inside its dedicated code element with zero unescaped nested tags.
- **Leave no authoring comments behind.** Strip all HTML comments (`<!-- ... -->`) and CSS comments (`/* ... */`) carrying internal drafting notes before delivery.

## Figures

Static inline SVG figures are the default: most explanations work best with clear diagrams beside prose.
Reuse a **small number of diagram families** across the document rather than inventing a new visual language for each point, skip ASCII diagrams, and use callouts for key concepts.

**Interactive figures are allowed when tasteful.**
Hold both halves of Litt's caution: interactivity can be a decorative crutch, yet used tastefully it teaches behavior that static drawings cannot convey.
Only add interactivity when driving the figure is how the reader feels the idea.
Two rules govern every interactive figure:

- **Self-contained.** Inline all JavaScript; never import a CDN charting or simulation library.
- **Nothing travels back.** The figure sends no telemetry, selections, or state back to the agent.

**Predict-then-reveal is available before a key figure, never mandatory.**
Ask the reader to commit a prediction in their head — what a chart will show or what the system will output on a case — and put the figure behind a collapsed `<details>` they open afterward.
Controlled evidence (Kim, Reinecke, and Hullman, CHI 2017) found the recall gain lived with visualizations rather than plain prose, so reserve it for a central figure rather than every diagram or text block.

### When behavior turns on event sequence and timing

When the work changes a state machine, queue, coalescer, retry loop, or classifier whose behavior depends on **event sequence and timing**, prose rarely conveys what happens inside a timing window.
A small, self-contained scrubbable timeline showing synthetic events arriving on a track and thresholds tripping is where interactivity earns its keep.
Keep cost honest: build a timeline only when behavior truly turns on sequence and timing; when close to the line, state what a timeline would show and offer to build it instead of overbuilding unasked.

## Explain it back

Every explainer ends on an explain-it-back section: a short list of topics the reader might try explaining back in their own words.
Fluency creates an illusion of knowing (Glenberg, Wilkinson, and Epstein), while attempting an explanation surfaces gaps (Rozenblit and Keil) and gives any misreading on the page a second chance to be caught against the code.

- **Offer topics, not questions.** Name an idea and leave the shape of the explanation open — for example, "why a timed-out worker no longer retriggers the queue" rather than "what does the classifier return on timeout?" Keep the list short (a handful at most), each the size of one load-bearing idea, with no answer key, model explanation, or reveal attached.
- **Never grade or gate.** When the reader explains a topic back, answer as a conversation partner: say what is right, point plainly to the `file:line` or section where their account parts from the code or plan, and follow the thread wherever it goes. Never score, rank, nag, ask whether they tried a topic, or hold any merge or decision waiting on an explanation. If their account disagrees with the page and the code agrees with them, state first that the page was wrong.
- **Render as a plain list at the end.** Follow the list with one line inviting the reader to talk through any topic whenever they like. Include no text box, no form, and no submit control.

## Before finishing

Run three checks before delivering any explainer:

1. **Redundancy pass:** ask whether each section genuinely teaches or repeats a mechanical heading-explanation-evidence-punchline template, and whether any closing merely restates the opening thesis. Trim redundant prose without dropping the required teaching structure or useful signposting, and never manufacture artificial irregularity.
2. **Mechanical check:** verify every quoted literal is HTML-escaped, zero external URLs or CDN imports appear, no HTML or CSS authoring comments remain, and mobile text-size-adjust is set on multi-line code views.
3. **Code-truth check:** verify every claim about existing system behavior traces to real `file:line` code read on this run.

Do **not** commit an explainer into a project branch.
An explainer is a point-in-time comprehension aid rather than durable validation evidence, and it rots once the code moves on.
Never let authoring an explainer delay or gate a decision or PR review handoff.

---
target: lbeebe.com /implementation/ (preview, PR 48)
p3_count: 8
url: "https://fifth-service-tool-setup-still-pond-1583.lbeebe.workers.dev/implementation/"
pr: 48
title: "AI implementation"
total_score: 20
max_score: 32
na_heuristics: 7,10
p0_count: 0
p1_count: 4
p2_count: 12
heuristics: [{"n":1,"score":2},{"n":2,"score":2},{"n":3,"score":3},{"n":4,"score":2},{"n":5,"score":2},{"n":6,"score":3},{"n":8,"score":3},{"n":9,"score":3}]
target_identity: "file:/home/claude/lbeebe/implementation/index.html"
target_fingerprint: "sha256:d21463c36518527d9390cb970558c083ff6aefb57add848c1c95f6a8ecca2c0e"
target_path: /home/claude/lbeebe/implementation/index.html
timestamp: 2026-12-03T23-21-44Z
slug: implementation-index-html
---
Method: dual-agent (A: implementation page design reviewer · B: detector reviewer), run from the Impeccable skills repo playbook (pbakaus/impeccable, commit 6b1eed9). Run notes: no local Chrome, so no detector URL scan, no `shot` capture and no in-page overlay; the static source scan ran.

# lbeebe.com /implementation/ critique: 20/32 (62.5%, Acceptable)

Context: preview build of PR 48 (branch fifth-service-tool-setup, commit 400de43). Readers are leaders of small and mid-sized companies and nonprofits who bought, or are weighing, Copilot, ChatGPT or Claude seats; success is a booked free 30-minute call. Built as the plain page Ligaya can send to technical and implementation buyers.

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 2 | No current-page state; CTAs open Calendly in a new tab with no cue. F21, F19 -> 3 |
| 2 | Match system / real world | 2 | Sells "testing workspaces" to a reader who already owns unused seats; IT jargon; nothing for the IT gatekeeper. F1, F4, F7, F8 -> 3 |
| 3 | User control and freedom | 3 | Phone nav hides Services; "See all five ways" lands on the homepage hero. F11, F12 -> 4 |
| 4 | Consistency and standards | 2 | Names, count and chrome drift from the homepage. F9, F10 -> 3 |
| 5 | Error prevention | 2 | No proof, no next-step or cost shape, thin booking reassurance. F2, F3, F15 -> 3 |
| 6 | Recognition rather than recall | 3 | Start path and fit line live only on the homepage. F3 -> 4 |
| 7 | Flexibility and efficiency | n/a | One-task Persuade page |
| 8 | Aesthetic and minimalist design | 3 | Uneven rows; the scope limit styled as a fourth service; empty hero half. F5, F6, F13 -> 4 |
| 9 | Error recovery | 3 | Calendly is the only route. F16 -> 4 |
| 10 | Help and documentation | n/a | No product to document; objections scored under 2 and 5 |
| **Total** | | **20/32** | **Acceptable (62.5%)** |

## Design specificity

**LLM assessment:** the words are hers; the look could be anyone's. The page keeps the shared tokens (sun band, display caps, pink button) but drops every signature that makes the homepage authored: no doodles, no graph paper, no Gochi Hand (not loaded), square bullets instead of hand-drawn ticks, no portrait, no proof. At 1440 the hero's right half is empty. Calmer was the brief; generic was not. The obvious fix is one hand-drawn diagram in that empty column: your systems, the test workspace, your team, with IT's guardrail drawn around it.

**Deterministic scan:** 0 findings on implementation/index.html, with or without config. An empty static result, not a clean bill: the detector does not judge layout or rendering.

**Visual overlays:** not available; the browser here cannot inject scripts and no local Chrome exists.

## Overall impression

The copy is honest and IT-aware, and the CTA path is clean. But the page aimed at the most cautious reader is the only one on the site with no person, no proof and no sketch, and it frames the work for someone who hasn't bought seats yet. Biggest opportunity: lead with the reader who already pays for seats nobody uses, and give their IT person something to read.

## What's working

- **An honest scope line:** "I don't build production software" builds trust and screens out wrong-fit buyers.
- **IT-aware framing:** "within your IT team's guidelines", "admin settings configured to match your policies" and "what IT can support today" speak to the real gatekeeper.
- **A clean conversion path:** the same CTA at top and bottom, above the fold on a phone, in her voice with no filler.

## Priority issues

- **[F1 · P1] It talks to the wrong buyer first.** The lead and row 1 sell "testing workspaces" so people can "try AI". The core reader already pays for seats nobody uses, and the homepage's best hook ("If you bought licenses and can't tell whether anyone uses them, that's exactly where I start") is missing here. Fix: name that reader in the lead and say what happens first: check who uses the seats, fix the setup, train on real work. Command: /impeccable clarify
- **[F2 · P1] No proof at all.** No client, quote, number or example. Fix: one proof block before the CTA band, reusing the Axxess quote and RFP time, or the nonprofit writing-agent check. Command: /impeccable layout
- **[F4 · P1] Nothing for the IT person.** No word on what admin access she needs, data and retention settings, documentation and handoff, or working alongside an existing IT contractor. Fix: a short "For your IT team" row with three or four concrete bullets. Command: /impeccable clarify
- **[F3 · P1] The page stops at the call.** The homepage's call, then $700 Session, then program path is absent, so cost and commitment are unknown and the two pages may disagree. Fix: mirror the homepage's three steps or say plainly whether implementation starts with the Session. Command: /impeccable clarify
- **[F9 · P2] Names drift between card, strip and page.** Card "Set up the tools" becomes "Set up and run the tools"; the strip has three steps, the page four rows; "Training included" becomes "Ongoing administration"; "See all five ways" while implementation isn't one of the five. Fix: decide whether implementation is an umbrella over cards 4 and 5 plus training, then use one set of names, count and order. Command: /impeccable clarify

## Persona red flags

**Jordan (first-timer):** stalls on "named-user access", "seats", "admin settings", "lightweight agents and workflows" (F7) with no example of what an agent does (F5); a new Calendly tab opens unannounced (F19).

**Riley (stress tester):** lists the card, strip and page contradictions (F9); notices the $700 Session is missing (F3); "See all five ways" dumps them at the homepage top (F12); asks what "a separate workspace kept apart from your main systems" means for Copilot, which lives in the company's own tenant (F8); finds no claim to verify (F2).

**Casey (phone, 500px):** mostly well served; CTA in the first screen. But "Book a call" in the bar is plain text, not the pink pill (F10), and the only way back to services is the wordmark (F11).

**Dana (ops director, nonprofit, unused Copilot seats, cautious IT contractor):** arrives from the homepage hooked by the unused-licenses line, which is gone here (F1). Her actual need, training, is one sentence in row 3 (F5). She forwards the page to her IT contractor, who asks what admin rights are needed and what gets documented; no answer (F4, F8). No price shape (F3), no proof (F2), no face (F14). "What IT can support today" is her best line. Likely waits for the contractor instead of booking.

## Minor observations

The eyebrow repeats the brand (F17); label H1 (F18); credentials in small grey text after the last CTA, PMP unexpanded (F20); title tag in title case (F23); CSS copied from the homepage with unused rules, the source of the chrome drift (F24); GitHub and "For AI agents" in a buyer's footer (F22).

## Questions to consider

- If the buyer you most want has Copilot seats sitting unused, why does the page lead with setting up testing workspaces?
- Is AI implementation a sixth service, an umbrella over cards 4 and 5, or another name for card 5?
- What would one hand-drawn "your systems, test workspace, your team" diagram do for Dana's IT contractor?

## Since last run

First run for this target.

## All findings

| ID | P | H | Where | What | Fix |
|---|---|---|---|---|---|
| F1 | P1 | 2 | Hero lead l.166, row 1 l.176 | Sells testing workspaces to a reader who already owns unused seats | Name that reader; say what happens first |
| F2 | P1 | 5 | Whole page | No proof of any kind | One proof block before the CTA band |
| F3 | P1 | 5/6 | How it starts l.206-212 | Stops at the call; no Session or program shape | Mirror the homepage's three steps |
| F4 | P1 | 2 | Missing section | Nothing for the IT gatekeeper | "For your IT team" row, 3-4 bullets |
| F5 | P2 | 8 | Rows 2-3 l.186-197 | Build and Train get one sentence each | 2-3 bullets or one example each |
| F6 | P2 | 8/2 | Row 4 l.198-203 | Scope limit styled as a fourth service, last before CTA | Fold into Build as a short positive note |
| F7 | P2 | 2 | Row 1 bullets, rows 2 and 4 | Unexplained jargon | Plain gloss or example per term |
| F8 | P2 | 2/5 | Row 1 bullet 3 l.180 | "Separate workspace" vague for Copilot | Say what separate means per tool (owner to confirm) |
| F9 | P2 | 4 | Card 05, strip, page | Names, count and order drift | One umbrella decision, one set of names |
| F10 | P2 | 4 | Nav l.152-160, footer l.217-226, bullets l.132 | Chrome differs from the homepage | Reuse homepage nav, footer and ticks |
| F11 | P2 | 3 | Mobile nav l.145 | Phone nav hides Services | Keep Services visible on phones |
| F12 | P2 | 3/6 | l.214, footer l.220 | "See all five ways" and "For teams" go to the hero | Link to /#services; rename "All services" |
| F13 | P2 | 8 | Hero at 1440 | No brand signatures; empty right half | Hand-drawn diagram on graph paper |
| F14 | P2 | 5 | Whole page | No face or personal line | Small portrait and one line near the CTA |
| F15 | P2 | 5 | CTA band l.209 | Thin booking reassurance | "No pitch deck" plus what to bring |
| F16 | P2 | 9 | All CTAs | Calendly is the only route | Add LinkedIn or email |
| F17 | P3 | 8 | Eyebrow l.164 | Repeats the brand | Audience or breadcrumb eyebrow |
| F18 | P3 | 2 | H1 l.165 | Category label H1 | Outcome H1, label as eyebrow (owner's call) |
| F19 | P3 | 1 | l.158, 168, 211 | New tab with no cue | sr-only note or icon |
| F20 | P3 | 2 | Credentials l.214 | Small, after the CTA, PMP unexpanded | Move above the CTA band, spell out |
| F21 | P3 | 1 | Nav | No current-page state | aria-current or Services breadcrumb |
| F22 | P3 | 8 | Footer | GitHub and llms.txt links for a buyer | Optional: lower on buyer pages |
| F23 | P3 | 4 | title l.6, l.15 | Title case | Sentence case |
| F24 | P3 | 4 | style l.35, 90-91 | Copied CSS with unused rules | Shared stylesheet |

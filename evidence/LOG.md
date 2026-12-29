# Codex build journal

## 2026-12-29 · Understand and plan

The builder requested a harness that transfers corrections between Codex and
Gemini. Codex Desktop assisted with the research and implementation. The exact
model identifier and effort selector were unavailable in this session. Record
future settings from the clients when exposed. No live benchmark result is
implied by development work.

Reproduction chosen for the design, not claimed as a personal incident:
a renderer expects longitude first. Swapping a projected export fixes one
provider but moves the same pin when its replacement already emits longitude
first. A developer who always repeats the latest correction can reintroduce the
bug at every switch. A frozen, general repair would be preferable. If the
same evidence without the learned rule performs equally well at equal or
lower cost, the experiment has not demonstrated an advantage.

The 32-run design compares four conditions in eight matched groups. The first
build decision is to separate proposal, verification and scoring. The approved
blueprint is archived in docs. Public results must distinguish practice,
assisted checks and actual model sessions.

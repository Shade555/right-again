# Right Again demonstrations

[Download the two-minute MP4](https://github.com/Shade555/right-again/releases/download/v0.2.0/right-again-demo.mp4) or open the [offline delivery desk](../evidence/delivery.html). Switch from **Old settings** to **Inspect evidence**, then **Verified package**. The first section replays the recorded developer walkthrough. The next two sections show the 12 scored sessions and the two separately assisted model sessions. Follow [the CLI guide](guard.md) to reproduce the automated path on the sample.

## New checkout demo

Open [field-study.html](../evidence/field-study.html) locally in a modern browser.

**0–20 seconds** · Pick Original. A single date could be either July 3 or March 7. Day 21 in the second row settles the date order. The existing import settings match.

**20–40 seconds** · Switch deliveries. The day moves to the second position, amounts use a point and timestamps now have 13 digits. All three changes are required. These decisions come from a local practice replay.

**40–55 seconds** · Select Ambiguous. Both dates can now be read two ways. The verifier refuses to guess. A developer can run `right-again imports --check` to stop the delivery.

**55–75 seconds** · Scroll to the live study. Expand submitted configurations. The low-effort equipped settlement session retained the old settings. No tool call was recorded. Making a verifier available does not ensure anyone uses it.

**75–90 seconds** · Show the effort comparison. Both high-effort repair arms passed all three cases. The separate deployment check gives teams an option when correctness must be checked every time. It was added outside the experiment.

## Original transfer demo

Open the downloaded right-again-results.html in a modern browser. The data comes from the recorded pilot. No account or network is required.

**0–15 seconds** · Start with the pin. A previous exporter returned the latitude first. A blanket swap worked until the exporter changed. Now the same correction is the bug.

**15–35 seconds** · Read the map matrix. Neither candidate works in both columns. Select Switched. Codex chose a reference at 37 degrees east and 12 degrees south. Gemini observed the reverse pair in a new session. The harness recommended a swap.

**35–55 seconds** · Select Initial. The correct map action becomes keep. Select Unsupported to show abstention. Explain that exact project scope and verified observations determine reuse.

**55–70 seconds** · Select Switched again. Gemini proposed an EXIF 6 check. Codex used the corner pattern to recognize a photo that still needed rotation. The reporting control needs no diagnostic because the explicit grouping choice passes under both pandas versions.

**70–90 seconds** · Scroll to the benchmark and expand a patch. Across the six primary comparisons the learned mapping rescued four raw-evidence failures. It tied the no-memory baseline overall. Two photo tasks still failed with the mapping. The next experiment should test whether the recommendation gets applied correctly in a larger, independently sampled codebase.

For a live local backup, run the practice demo in the README and show the decision matrix. Clearly identify practice output separately from live pilot results.

# artwright

![A painted artist's studio at golden hour: two near-identical mountain landscapes on twin easels set side by side for comparison, a paint palette, a brass loupe and colour wheels on the bench, a celadon vase, a monitor showing a pixel-art dragon, and charcoal figure sketches pinned to the wall](https://raw.githubusercontent.com/m4bwav/artwright/main/.github/images/banner.jpg)

Four self-maintaining ("evergreen") skills and a command-line tool that give an AI agent an artist's eye. It
critiques and analyses art of every kind, from drawing and ceramics to pixel art and 3D renders. It compares and
ranks generated images the way the evidence says works: two at a time, in both orders, blind to file names. It
names styles and movements with the traits that prove them, explains art theory, and answers art-market and
art-history questions to a historian's standard. Written in October 2026 for Claude Code, GitHub Copilot, Cursor
and Codex, from an eight-part research pass whose dated reports are in
[ai-docs/research](ai-docs/research/2026-10-21-creation-pass.md).

## Why

AI judges of beauty are weak and easily swayed. On a 2026 aesthetics benchmark, the best model picked a set's best
and worst image consistently in about a quarter of tasks, where experts managed two thirds. Swapping the order
of two images flips up to 61% of verdicts. Learned aesthetic scores reward photo polish and prefer images with
defects over clean ones more often than not. Style labels are right about half the time, often for the wrong
reasons, and worse for non-Western art. The open web garbles art facts: the "most expensive vase" on a record
list is Qing, not Ming, and the oldest dated cave art changed in January 2026. Each of these is a rule in the
skills, with its source in [RESEARCH.md](RESEARCH.md).

## The skills

| Skill | Use it for |
|---|---|
| `artwright` | critique of a single work, style and movement ("is this cubist?"), art theory, art facts (oldest, most expensive), ceramics; the router |
| `artwright-judge` | "which is better", ranking a batch, fit to a brief, the next prompt and settings per model; writes `artwright/verdict.json` for the plugin that called it |
| `artwright-pixel` | pixel art and 2D game art: is it real pixel art, grid, palette, orphans, jaggies, tiles, animation frames |
| `artwright-curate` | the knowledge files (sourced, dated, `verified` flags) and the user's private taste record and calibration labels |

artwright judges, explains and directs. It does not generate images (comfyui-gen), model meshes (polywright),
judge video takes (cinewright-qc), score brand fidelity (brandwright) or fix pixel grids (Pixel Snapper,
proper-pixel-art, unfake; it points to them).

## What a run looks like

> Which of these eight fox renders is best for the brief "red fox in snow at dusk, side view, no text"?

The judge dedupes the batch, reads one contact sheet to strike broken renders, then judges the rest in pairs. Each
pair is shown twice, as `1 | 2` and `2 | 1`, in fresh calls, with no file names. A split between the two orders
is a tie and goes to the user. `aw.py rank` fits a Bradley–Terry model, marks the places where the order is not
established, and writes the ranking, the brief checks and the next prompt into `artwright/verdict.json`.

## aw.py

`skills/artwright/scripts/aw.py` is one standard-library Python file (3.9 or later, [how to install](https://github.com/m4bwav/artwright/wiki/Install-Python)). Pillow is used when present
and never required; without it, PNG is decoded in pure Python and JPEG or WebP through ffmpeg ([how to install](https://github.com/m4bwav/artwright/wiki/Install-Ffmpeg)). Every command prints
one JSON object (a failure is `{"ok": false, "error": ...}` with exit 1); a usage mistake prints argparse's usage
text and exits 2, and `--version` prints plain text.

```
python aw.py info photo.jpg                 # size, alpha, SHA-256, token cost before any Read
python aw.py sheet renders/ -o sheet.png    # one labelled contact sheet instead of many reads
python aw.py stats painting.jpg --notan n/  # value, contrast, colourfulness, symmetry; no beauty score
python aw.py pixel sprite.png --budget 16 --palette pico-8
python aw.py geomgate render/ painted.png   # did the painting keep the 3D render's shapes
python aw.py sprite new.png --refs sprites/ # a painted sprite's style against the set it joins
python aw.py setfit new.png --refs a.jpg,b.jpg,c.jpg   # an illustration against the series it joins
python aw.py comp new.png --text-band 0,0,1,0.15       # is the title band calm enough for text
python aw.py diversity takes/               # are these seeds varied, or one picture eight times
python aw.py sheet takes/ -o s.png --order similar     # look-alikes side by side
python aw.py yardstick round2/ targets/ --against round1.json   # is this look round closer to the target
python aw.py palette ui.png --lock          # does the screen keep to its two accent colours
python aw.py hatch ink.png                  # which way do the strokes run
python aw.py compare prepare a.png b.png    # the pair in both orders, labelled 1 and 2
python aw.py rank --write                   # Bradley-Terry with ties into artwright/verdict.json
```

All commands: [skills/artwright/references/cli.md](skills/artwright/references/cli.md).

## Works with

Each of these plugins works on its own. Together:

- **[brandwright](https://github.com/m4bwav/brandwright)**: brandwright ranks its mock-ups by brand distance first, then hands the folder to artwright-judge for light, composition and brief fit. Brand fidelity stays brandwright's job and taste stays artwright's, so a mock-up has to pass both.
- **[polywright](https://github.com/m4bwav/polywright)**: polywright renders turnarounds and concept views of a model, and artwright-judge reads them against the brief before any mesh work goes further.
- **[pixelwright](https://github.com/m4bwav/pixelwright)**: artwright counts stair-step corner pixels and other pixel-art faults; pixelwright's `clean.corners` and its other fixing steps remove them.
- **[cinewright](https://github.com/m4bwav/cinewright)**: cinewright-qc judges video takes. artwright judges the stills and reference frames that feed them, so each picture is judged by the plugin built for it.
- **[historywright](https://github.com/m4bwav/historywright)**: Facts about an artwork (date, maker, price, provenance) go through historywright, which comes back with sources and a confidence line. artwright keeps the visual reading.
- **[askwright](https://github.com/m4bwav/askwright)**: When the final pick is a person's, artwright's ranked shortlist goes on an askwright page, with images side by side and one case at a time.
- **[grindwright](https://github.com/m4bwav/grindwright)**: grindwright's art lane uses artwright to check card and placeholder graphics before a person picks.
- **[fractalwright](https://github.com/m4bwav/fractalwright)**: artwright judges and critiques fractalwright's renders (light, composition, colour) before a pick.

More on each pairing, with an example flow: [Works with](https://github.com/m4bwav/artwright/wiki/Works-with) on the wiki.

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/artwright/wiki/Getting-Started).

Claude Code: add this repository as a plugin marketplace and install `artwright`:

```
/plugin marketplace add m4bwav/artwright
/plugin install artwright@artwright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/artwright`.

Other agents: link or copy each folder under `skills/` into your agent's skills folder (`~/.claude/skills`,
`~/.agents/skills`, `~/.copilot/skills` or `.cursor/skills`). The skills share `artwright/scripts`, so install all
four together. Optional: `pip install pillow` for speed and every image format ([how to install](https://github.com/m4bwav/artwright/wiki/Install-Python#optional-pillow)).

## Privacy

The skills store the images they judge only where you point them. The private taste record (your verdicts, your
picks, calibration labels) lives in `~/.artwright` (or `ARTWRIGHT_HOME`) on your machine and is never sent
anywhere. `aw.py` makes network requests only to fetch a Lospec palette you name or for `doctor --probe`.

## Maintenance

The skills keep themselves current with the [evergreen protocol](https://github.com/m4bwav/evergreen-protocol):
research refresh every 60 days or so ([evergreen.json](evergreen.json)), findings in [RESEARCH.md](RESEARCH.md),
reasoned changes in [CHANGELOG.md](CHANGELOG.md), lessons in [LEARNINGS.md](LEARNINGS.md), test runs in
[TESTS.md](TESTS.md), maintenance steps in [MAINTENANCE.md](MAINTENANCE.md). Agent rules: [AGENTS.md](AGENTS.md).
Security: [SECURITY.md](SECURITY.md).

## Licence

MIT. See [LICENSE](LICENSE). The banner was made with Z-Image Turbo in ComfyUI and picked from four seeds by
artwright-judge itself; the workflow, prompt, seeds, contact sheet and the judge's `verdict.json` are in
`.github/images/`.

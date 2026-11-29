# aw.py commands

`python <plugin>/skills/artwright/scripts/aw.py <command> ...`. Python 3.9+, standard library; Pillow (11 or
later) when present for speed and every format; otherwise PNG is read in pure Python and JPEG or WebP through
ffmpeg. Each command prints one JSON object; failures print `{"ok": false, "error": ...}` and exit 1. Usage mistakes (a missing or unknown option) print argparse's usage text and exit 2; `--version` prints plain text.

Back to [SKILL.md](../SKILL.md).

| Command | Does |
|---|---|
| `doctor [--probe]` | Python, Pillow, ffmpeg, `ARTWRIGHT_HOME`; `--probe` makes one request to Cleveland's API and Lospec |
| `info IMG...` | format, bytes, size, SHA-256, alpha (`none`, `binary`, `partial`), unique colours, token cost per tier |
| `fit IMG -o OUT [--long N] [--tokens N] [--crop x,y,w,h] [--cell RxC:i] [--pixel]` | downscale (area average) to a long edge (default 1024) or a token budget; crop a box or a grid cell (row-major from 0); `--pixel` uses nearest neighbour and integer upscales |
| `sheet IMG|DIR... -o OUT [--cols N] [--cell 384] [--pixel] [--no-labels] [--bg R,G,B]` | contact sheet, cells labelled A, B, C with a built-in bitmap font, at most 2000 px a side; `map` gives letter to file; cells sit on neutral grey (119, L* 50) by default, since white makes colours read darker and duller; `--bg 255,255,255` for white |
| `stats IMG [--edge 256] [--notan DIR]` | value mean (lightness, L*/100: luma on encoded sRGB read pure blue as 0.07 against 0.32; `luma_mean` kept beside it), key (low under 0.38, high over 0.68) and histogram, value groups, RMS contrast (SD of L*), colourfulness (Hasler–Süsstrunk), saturation, warm share, edge density, mirror symmetry, centre of mass and imbalance, focal cell, thirds distance (description only), box-counting fractal dimension; middle-value share, bimodality (the two-family valley), black and white clipping, highlight tint, chroma per cell (`chroma_cells`: spread, and the peak against the focal cell), b* mean and spread; `noise` (grain SD in L* units from the flattest tenth of a 16x16 grid, Immerkaer's estimator: `clean` under 1, `fine grain` under 3, else `noisy`; a frame filled edge to edge with fine texture such as carpet or foliage reads as noise); `--notan` writes grey, two- and three-value thumbnails in L*, cut where the values divide (Otsu for two, k-means for three, never the median), with `light_share`, `shares_three` and the cuts; `alpha` gives the transparent share, and value and colour statistics read the opaque pixels only (alpha 128 and up) while edges, symmetry, balance and the notan read the image on white |
| `light IMG [--box x,y,w,h]` | light and shadow families (Otsu on L*, top and bottom 1% dropped): value gap in steps of ten, temperature shift (b* of lights minus shadows), tint shift (a*), shadow-to-light chroma ratio, `separation` (Otsu's between-class share of the variance, 0 to 1; under 0.5 a reading says the picture is one value family more than two and the light and shadow numbers are weak); `--box` (fractions) measures one surface; `report_only` (never flags, not validated): `chalky_lights` with `lit_chroma_upper`/`lower`, `shadow_ratio`, `hue_sectors_top10`/`mid`/`bottom10` |
| `gamut IMG [--overlay OUT]` | chroma mass in twelve 30-degree hue sectors, a shape (`mono`, `analogous`, `complementary`, `triad`, `mood+accent`, `multi`, `full`, `neutral`), hull area as a share of sRGB's a*b* footprint, colour cast; `--overlay` draws the a*b* plane with the hull |
| `accents IMG` | high-chroma regions more than 90 degrees from the dominant hue: share, hue, centre, distance from the focal cell |
| `hatch IMG [--block N] [--max PX]` | stroke direction from a Scharr structure tensor summed per block (default 16 px; images over `--max`, default 2048, are box-reduced first): blocks above the 40th energy percentile with coherence over 0.35 vote their stroke angle; `dominant_angle` (degrees counter-clockwise from the x axis, y up), `peak_bin` (nearest 10), `share_pm10` (votes within 10 degrees; uniform is 0.117), `coherent_share`, `second` when another direction holds over 15%. Strokes that cross inside one block cancel, so cross-hatching reads as few coherent blocks. Recovers synthetic line angles within about 3 degrees. Idea from kevintngo/procedural-rpg (MIT) |
| `depth IMG [--depth MAP] [--far-bright]` | contrast, darkest darks, chroma and b* in near, middle and far bands; bands come from a depth map (bright = near, as Depth Anything writes; `--far-bright` for a Mist pass) or, weakly, from the bottom, middle and top thirds |
| `comp IMG [--subject x,y,w,h] [--out DIR] [--text-band x,y,w,h]...` | value masses (k-means on L* at 64 px, k = 3 and 4; `--out` writes `masses3.png` and `masses4.png`), the focal peak and its margin over the strongest cell elsewhere, border and corner pull, contours kissing the frame, horizon, bottom barrier, sharpness hierarchy (with grain's floor taken off each cell first: `noise_sigma`, `noise_floor`), hot spots, figure and ground against `--subject`; a light mat or backdrop round a photographed work is trimmed first (`margin_trimmed`); `--text-band` (repeatable, on the untrimmed frame) gives each band's `edge_pull` (mean Sobel on L* over the frame's) and `contrast_pull` (SD of L* over the frame's) |
| `palette IMG [-k 8] [--against PAL]` | dominant colours by median cut with shares; `--against` gives nearest palette colour and delta-E 2000 |
| `pixel IMG... [--budget N] [--palette PAL] [--scale S] [--tile] [--frames] [--preview OUT] [--zoom 4] [--tol 24] [--bg R,G,B]...` | pixel-art checks (`--tol`: neighbours whose summed RGBA difference is at most this count as one colour); reported, never failed: `banding` and `corner_doubles` (counts and coordinates), and on a sprite with transparency `jaggies_interior`, `pillow` (`edge_corr`, `light_corr`; pillow at 0.6 and under 0.4) and, per `--bg`, `edge_lost_on_bg` (silhouette share within 10 L* of that ground; lost over 0.3); `--tile` adds `gradient_lr`, `gradient_tb`, `detail_spread`, `flat_border_sides` and `repetition_suspected`; see artwright-pixel |
| `hash IMG...` | 64-bit aHash and dHash, SHA-256 |
| `dedupe IMG|DIR... [--threshold 6]` | groups by dHash Hamming distance; `keep` lists one file per group |
| `diversity IMG|DIR... [--flag 0.1] [--samey 0.3]` | how varied a batch of takes is (idea after ReDiverse, arXiv:2611.18550: mean pairwise distance across seeds of one prompt). Pair distance 0 to about 1 is the mean of three CPU terms: structure (1 minus the correlation of z-scored 16x16 luma, halved), colour layout (mean delta-E76 over a 4x4 CIELAB grid, over 50) and dHash Hamming over 64. Returns `distance` (mean, min, median, max), the mean of each term, `near_identical` (pairs below `--flag`), `nearest` (each take's closest other take, closest first) and `verdict`: `samey` when the mean is under `--samey` or flagged pairs touch over half the takes, else `varied`; `line` is the one-line summary. Defaults set on Z-Image Turbo: 8 seeds of one prompt read 0.25 (one pose and framing), seeds of sprite prompts 0.35 to 0.43, 13 different prompts 0.52, a resized copy 0.02. A description of spread, never a grade; `--json` is accepted, output is always JSON |
| `yardstick RENDERS TARGETS [--grid 8] [--against PREV.json] [--worse-all 0.2] [--worse-view 1.0] [--out F]` | one number per look round: each render (a file or a folder) is paired with the target still of the same file name; per view the mean CIEDE2000 over a grid of mean CIELAB cells (`de`, `de_max_cell`), `lightness_shift` and `chroma_shift` (render minus target), `contrast` and `target_contrast` (L* 5th to 95th percentile); `all` is the mean of the views. `--against` reads the last round's `--out` and adds `change_all`, `change_views`, `views_over` and `pass` (keep when all views lose at most `--worse-all` and no view loses more than `--worse-view`). Thumbnails cut from a review sheet read coarser than the full stills; score the same capture size every round |
| `compare prepare A B [--work DIR] [--cell 768]` | writes the pair in both orders, labelled 1 and 2; returns the pair id |
| `compare record PAIR ORDER PICK [--work DIR] [--confidence C] [--criteria ...] [--judge M]` | records one judged order (`PICK` is 1, 2 or tie) and returns the resolved result |
| `rank [--work DIR] [--next N] [--write]` | Bradley–Terry with ties; `close_to_next` flags; `cycles`, `cycle_count` and `top_in_cycle` list loops among decided pairs (members are marked close); `--next` suggests Swiss pairs; `--write` updates `verdict.json` |
| `cache get|put IMG [--model M] [--rubric R] [--rubric-version V] [--prompt-version P] [--temperature T] [--seed N] [--verdict JSON]` | verdict store in `ARTWRIGHT_HOME/verdicts.jsonl`; rubric version defaults to 3; temperature and seed join the key only when given |
| `cache stats` · `cache label A B a|b|tie [--shown-first a|b] [--note]` · `cache agreement [WORK...]` · `cache agreement W --vs W2` | store counts; a human calibration label with the side shown first; agreement metrics, with `labels_first_shown_share`; `--vs`: `cross_model_agreement`, `ceiling`, `rater_gap` across two judge models |
| `verdict init DIR [IMG...] [--kind K] [--brief B]` · `verdict validate DIR` | the `artwright/verdict.json` contract |
| `geomgate RENDER_DIR PAINTED [--part P] [--spokes N] [--contact A:B] [--game-px 96] [--no-edges] [--out F]` | a painting kept its 3D render's shapes: ring rim (ellipse), spokes, a new object inside a part (regions), parts that must touch (contact); reads `beauty.png`, `id.png` and `sprite.json` ([sprite-json.md](sprite-json.md)); a failing gate exits 0 with `pass: false` |
| `sprite CAND... --refs DIR|IMG... [--pad 0.15] [--min-coverage 0.9] [--out F]` | a painted game sprite's style against reference sprites, at native size on opaque pixels: value mean and spread (L*), chroma, unique colours, soft-edge share, texture, outline value; each must sit inside the references' range widened by `--pad`; coverage (opaque share of the canvas) has a floor only, `--min-coverage` times the references' median, so a building drawn too small for its canvas fails; never posterizes (see artwright-pixel) |
| `setfit CAND... --refs A,B,C|DIR [--treat "CMD {in} {out}"] [--treated-out DIR] [--widen 0.3] [--width 960] [--out F]` | one illustration against the series it joins: value mean, RMS contrast, saturation, colourfulness (as `stats`, 256 px) and edge density and fine grain (Gaussian then Sobel over 0.25; RMS of the luma minus a 1.5 px blur; at `--width` px); with `--treat`, each image also goes through the external command (no shell; `{in}` and `{out}` filled in) and its `treated_mean` luma is gated; each measure passes inside the references' range widened by `--widen` times the range on each side; `position` 0 to 1 is inside the range; a failing measure exits 0 with `pass: false` |
| `degrade IMG -o OUT --kind K [--seed N] [--amount A]` | deterministic degradations for test pairs: saturate, crush, crop, jpeg, orphans, mixels, blur, noise (Gaussian grain, SD `--amount`, default 8), band (L* posterised to `--amount` levels, default 16: false contours), alias (nearest shrink by 2.7 and back), banding (a ring in the second-darkest colour two pixels inside the silhouette), pillow (colours reassigned by distance from the silhouette, dark rim to light middle); for the measures below: warm-shadows (shadows take the lights' colour), glow-shadows (shadow chroma tripled), uniform-sat (every pixel at the median chroma), midgrey (L* pressed toward 50), haze-off (far third at least 1.3 times crisper and more saturated), hotspot (a white patch near a border), tangent (a line kissing a border) |

`PAL` is `pico-8` (built in), a Lospec slug (fetched once and cached), a `.hex`, `.txt` or `.gpl` file, or
comma-separated hex colours. `--work` defaults to `./artwright`.

Token cost: images are read at `ceil(w/28) x ceil(h/28)` visual tokens after fitting to the tier: 1568 px and
1568 tokens on the standard tier, 2576 px and 4784 tokens on the high-resolution tier (Claude 4.7 and later).
Speed without Pillow: about 0.1–0.3 s per megapixel to decode a PNG; `stats` measures at 256 px. The measuring copy
averages every source pixel (Pillow's BOX filter; without Pillow, 2x2 halving, a few seconds more on a large image),
so fine detail is not read as false texture. On a JPEG, `pixel` does not take the 8 px block edges for a 2 or 4 px
grid (`grid.note`), and asks for a look at a found scale of 8 or 16. The JPEG block guard checks both colour and
luma steps because ffmpeg's chroma upsampling can add a 2 px colour lattice. An explicit `--scale` bypasses it.
`stats` noise describes the measuring copy, whose long edge is at most `--edge` (default 256 px), rather than
the source image's grain. Shrinking a large grainy image can make it read `clean`. Pillow's BOX filter and
the fallback halving filter can give slightly different measures, including flags near a threshold.

## Light, colour and composition flags

`light`, `gamut`, `accents`, `depth` and `comp` live in `aw_measure.py` beside aw.py and run through it (`geomgate`, `sprite` and `setfit` live in `aw_geom.py`). On an image with transparency, `light`, `gamut` and `depth` measure the opaque pixels only, `accents` reads transparent pixels as neutral and `comp` reads the frame on white; each says so in `alpha`. Each
returns numbers, `readings` in words and `flags`. A flag says where to look. It is never a grade and never a
reason on its own: open the region, confirm it, then write the finding with the region named. Ideas after
Gurney (*Color and Light*), Mateu-Mestre (*Framed Ink*) and Roberts (*Mastering Composition*).

Thresholds were set on 2026-10-22 from how often each flag fired on 7 museum works and 48 AI stills. A flag
that fires on most images says nothing. No owner labels were used, so treat the thresholds as uncalibrated. The
share of the AI set each one flagged is in brackets.

| Flag | Fires when | Means |
|---|---|---|
| `warm_shadows` (light) | lights' b* above 5 and shadows within 1 of them (6%) | no cool fill from the sky; right under artificial or alien light |
| `glowing_shadows` (light) | shadow chroma over 1.15 times the lights' (13%) | the glowing-shadow look |
| `low_value_gap` (light) | light and shadow medians under 2 steps apart (21%) | overcast or over-filled; wrong only when the brief says sun |
| `fruit_salad` (gamut) | seven or more hue sectors and median chroma over 30 (0%) | no colour family leads |
| `vibrating_edge` (gamut) | over 25% of colour boundaries (dE 8 or more, at least 20 pairs) join two chromatic hues over 90 degrees apart within 5 L* (new, untuned) | the edges flicker; right only for Op Art or a deliberate shout (Albers p. 61). `edges` also counts vanishing pairs (hue within 30, L* within 3), a reading only |
| `competing_accent` (accents) | an accent of 0.2% or more, 0.35 from the focal cell, accents under 5% in all (4%) | an off-hue spot pulls the eye off the subject |
| `mixed_hatch` (hatch) | `share_pm10` under 0.35 (uncalibrated: the five day screenshots of a single-slant hatched game read 0.21 to 0.29 and all fire; the held-out night shot reads 0.21 with the wrong peak) | no single stroke direction; a pointer only on an image the caller says is hatched |
| `no_recession` (depth) | far band's contrast and chroma both at least 95% of the middle band's (15%) | the distance does not recede (the band proxy is weak) |
| `warm_distance` (depth) | far band's b* 3 above the middle's (4%) | right only toward a low sun |
| `mid_dominant` (comp) | the middle of three value masses covers over 60% (0%) | middle-value mumbling |
| `fragmented` (comp) | over 12 masses above 1%, or the largest three under half the area (13%) | a busy design with no big shapes |
| `competing_focal` (comp) | the focal peak beats the strongest cell outside its neighbours by under 3% (23%) | two places claim the eye |
| `focal_off_subject` (comp) | the peak falls outside `--subject` | the eye lands off the subject |
| `edge_pull` (comp) | edges or chroma in a 5% border band or 12% corner over twice the image mean (6%) | the border pulls the eye out |
| `frame_tangent` (comp) | a contour runs parallel to a side, within 2% of it, for over 20% of its length (13%) | a contour kisses the frame |
| `horizon_split` (comp) | a horizontal edge crossing 60% of the width sits between 45% and 55% of the height (6%) | the frame is cut in half |
| `horizon_through_head` (comp) | that line crosses the top quarter of `--subject` | the horizon runs through the head |
| `blocked_entrance` (comp) | one horizontal edge crosses over 85% of the width in the bottom 12% (4%) | a bar across the way in |
| `uniform_sharpness` (comp) | the sharpest cell's Laplacian variance under 3 times the median cell's, after grain's floor (20 times the noise variance) comes off every cell (6%; 3 of 60 AI stills before and after the floor) | everything equally in focus; grain alone no longer fires it |
| `hot_spot_near_border` (comp) | a region of 0.05% to 1%, at least 12 L* and 2.5 local SD above its surroundings, within 10% of a border and outside `--subject` (17%) | a bright spot at the edge pulls the eye out |
| `busy_text_band` (comp) | a `--text-band` has `edge_pull` or `contrast_pull` of 1.0 or more: as busy as the frame or busier (3 of 10 top and bottom 15% bands on one five-screen game series; 0.8 fired on 9) | the text will fight the picture there |
| `weak_figure_ground` (comp) | under 10 L* between `--subject` and a ring around it | the subject does not separate |

Known blind spots. A photographed sheet with a wide paper margin keeps it, because the trim needs every side's
band under an eighth of the side; its edges then read as tangents. Designs built on lines to the edge (Mondrian)
flag `edge_pull` and `frame_tangent` by intent. The `depth` band proxy assumes distance rises up the frame. Not
measured: armature lines, intervals, interior tangents. Ask a vision model and check its answer against `comp`.

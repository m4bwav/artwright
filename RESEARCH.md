# Research: artwright

Findings that back the artwright skills (proposed: `artwright`, `artwright-judge`, `artwright-pixel`, `artwright-curate`) and `aw.py`. Changes they cause will be logged in CHANGELOG.md, procedural lessons in LEARNINGS.md, test runs in TESTS.md, and schedule and state in `evergreen.json` once the repository exists (Step 2). Protocol: the installed evergreen plugin's `protocol/PROTOCOL.md`.

Topic: artistic vision and analysis for agents and sibling plugins: judging and comparing images, style and movement, critique of all visual art (pixel and 2D/3D digital art especially), art theory, and art facts held to historywright's standard. Proposed tier `moderate`. Creation pass 2026-10-21; synthesis in [ai-docs/research/2026-10-21-creation-pass.md](ai-docs/research/2026-10-21-creation-pass.md), raw reports in [ai-docs/research/2026-10-21-creation-pass/](ai-docs/research/2026-10-21-creation-pass/index.md).

## Current understanding

- **Judging**:
  - AI aesthetic judgement is far below experts (26.5% against 68.9% on VAB).
  - It is order-sensitive (up to 60.9% of pairwise verdicts flip) and degrades sharply past two candidates.
  - Compare two at a time in both orders, call a split a tie, and keep the judge blind to the user's guess, the model and file names. (R-20261021-2, -3)
- **Critique**:
  - Structured describe, critic, verdict (ArtCoT) beats free reasoning.
  - Claims must point at regions.
  - Critiques must be selective; "looks good" and "feels" language are the default failure. (R-20261021-4)
- **Scores**: learned aesthetic scores measure photo polish, carry documented biases, prefer images with defects, and drive the "AI look" under reward tuning. Never a verdict. (R-20261021-5)
- **Style**:
  - Vision models label styles at about 53% zero-shot.
  - They confuse neighbouring movements and are sometimes right for irrelevant reasons.
  - Western art scores higher than non-Western art.
  - Answer with trait evidence, `member | influenced | no evidence`, and the neighbours considered.
  - Wikidata movement tags cover 1.3% of paintings; absence is not evidence. (R-20261021-6)
- **Evidence on composition and colour**: thirds and the golden ratio fail; curvature is a moderate effect that vanishes for experts; Albers over Itten; order is rarely disliked, complexity depends on context. (R-20261021-7)
- **Pixel art**: fake pixel art is defined by four numbers (colour count, lattice alignment, block uniformity, transitional pixels). Maintained fixers and Aseprite MCP servers exist; artwright checks and points. (R-20261021-8)
- **Generation**:
  - Modern open models read prose through LLM encoders.
  - Negative prompts work only where CFG is above 1: not on Z-Image Turbo or FLUX.2, yes on Qwen-Image.
  - Negation rules differ per model (MiniMax H3 against Veo 3.1).
  - FLUX 3 Image Klein needs its prompt upsampler; hosted model names turn over within months. (R-20261221-2, -3)
  - MiniMax H3 and H3-Image are not licensed for use in the USA, UK, EU or South Korea. (R-20261221-4)
  - Critic-in-the-loop revision beats parallel sampling. (R-20261021-9)
- **Law**:
  - Human authorship stands (Thaler cert denied 2026-03-02).
  - Andersen v. Stability will not reach summary judgment before late 2027.
  - Getty v. Stability: the UK Court of Appeal dismissed Getty's appeal on 2026-12-10; downloaded weights are not an "article".
  - EU AI Act Article 50 applies from 2026-08-02; the grace period for older systems ended 2026-12-02. (R-20261021-10, R-20261221-1)
- **Image cost**: `ceil(w/28) x ceil(h/28)` tokens, 2576 px on 4.7+ models. Size before Read; Claude cannot tell AI-made images. (R-20261021-11)
- **Tooling**: no used art critic exists. Copy the aseprite-ai-artist critic method; point to Aseprite MCPs, pixel fixers and museum MCPs. (R-20261021-12)
- **Sources**:
  - The Met v1 search is retired (use v1.1), and the old Rijksmuseum API is retired.
  - AIC needs an `AIC-User-Agent` header. Getty moved to data.getty.edu on 2026-12-07; historywright holds the working query.
  - Price databases are paid and block agents.
  - Facts route through historywright. (R-20261021-13, -22)
- **Gold answers**:
  - The Ming vase record is the 2011 Yongle meiping (HK$168.66m); the Chenghua cup leads all Ming porcelain.
  - The oldest dated cave art is the Muna stencil (at least 67,800 years, 2026); the oldest figurative scene is Leang Karampuang (at least 51,200).
  - Salvator Mundi is the auction record at $450.3m. (R-20261021-14 to -16)
- **Testing**:
  - Cubism golds are CC0 Cleveland records.
  - Pairwise golds are built by deterministic degradation.
  - `claude plugin eval` passes images through Read and judges image files the run writes.
  - No art dataset can be committed. (R-20261021-17, -18)

## Open questions

- Position-bias rate of Claude Opus 5.5 on art pairs, and whether thinking before the verdict helps: measure in artwright's own eval.
- Grid against separate images for pairwise judging: no direct study; artwright uses separate images.
- Any Ming vase above HK$168.66m sold 2012–2026 (the auction archives sit behind logins).
- Palette licences for Sweetie 16, Endesga 32 and DawnBringer 16/32 (none found; fetched on request, not bundled; R-20261021-24).
- Rijksmuseum data licence today; Paris Musées token rule; National Palace Museum API.
- Sources for Islamic, African, Oceanic, Mesoamerican traditions, the primitivism critique, the Shilpa Shastras, and the Xie He translation debate: drafted from model knowledge, `verified: false` until sourced.
- FLUX Kommunity License terms (behind a click); Qwen-Image 2.1 commercial terms (R-20261021-27, R-20261221-2).
- Basquiat and Clemente named as neo-expressionists by a fetched source (Tate names Baselitz, Kiefer, Schnabel, Salle).
- Christie's catalogue glossary (not reachable by the tools).
- Whether Getty seeks a Supreme Court appeal; Allen v. Perlmutter ruling; Copyright Office Part 3 final.
- Whether stdlib PNG decoding is fast enough on Python 3.9 (measured on 3.14 only).

## Search plan

Four tracks; every refresh runs at least one query on each, scoped to the period since the last refresh. Run `aw.py doctor --probe` first: an endpoint move is the most likely change.

- Subject:
  - arXiv listing API (`https://export.arxiv.org/api/query`, sorted by date; the `http://` address returns an empty body, which is not "no results"; parse the XML, since a loose pattern pairs an ID with the next title) for `aesthetic AND (MLLM OR VLM) AND (judge OR benchmark)`, `art style AND (VLM OR CLIP)`, `"reward model" AND image AND aesthetic`.
  - SEP aesthetics entries (dated revisions).
  - Museum API docs and change notes (metmuseum.github.io, data.rijksmuseum.nl/docs, api.artic.edu/docs, openaccess-api.clevelandart.org).
  - Generation model cards on huggingface.co and the vendors' prompt guides (docs.bfl.ml, Vertex Veo guide, blog.comfy.org); OpenAI's deprecations page and docs.midjourney.com Version page for hosted models.
  - Legal trackers: chatgptiseatingtheworld.com for Andersen, copyright.gov/ai, the EU Official Journal for Article 50.
  - Nature and Science for new rock-art dates.
  - Auction-house press releases for Ming and record sales.
- Tooling:
  - skills.sh `/api/search?q=art critique|pixel art|aesthetic`.
  - MCP registry `?search=museum|aseprite|pixel`.
  - GitHub `filename:SKILL.md` (not `path:`) art critique.
  - PyPI JSON for Pillow.
  - The pixel fixers' repositories (spritefusion-pixel-snapper, proper-pixel-art, unfake.js).
- Practice:
  - simonwillison.net, fal.ai learn guides, artnet news on AI attribution.
  - Slynyrd Pixelblog catalogue; community.aseprite.org; pixeljoint forum.
- Testing:
  - code.claude.com/docs/en/plugin-evals.
  - VAB and its successors.
  - HF dataset cards for licence changes.
  - actions/python-versions manifest.

## Findings log

### R-20261117-3 · 2026-11-17 · Tanizaki, *In Praise of Shadows* (1933), and Kleon, *Steal Like an Artist* (2012) (technique harvest)
  - Summary: Tanizaki: beauty placed in graded shadow, so a frame lit evenly everywhere has no chosen darkness. Kleon: borrow from many sources and transform rather than copy one; constraints help an open brief; ask what was left out. Only the lighting ideas are taken from Tanizaki; his dated remarks on race and women are excluded.
  - Track: subject
  - Sources: Jun'ichirō Tanizaki, *In Praise of Shadows* (tr. Harper and Seidensticker); Austin Kleon, *Steal Like an Artist*, ch. 2 and 10
  - Magnitude: 0.1 (book rules, unverified; no check on our tools)
  - Applied: ai-look.md row 38; artwright SKILL.md critique step 2; vocabulary.md living-artist recipe; artwright-judge SKILL.md fit step 1. Not taken: lineage method for curate and a traditions.md source line (notes only).

### R-20261117-2 · 2026-11-17 · Edwards, *Drawing on the Right Side of the Brain* (2012), and Polster, *Ambigrams Revealed* (technique harvest)
- Summary: crest shadow as the fourth aspect of light on a rounded form; perspective convergence by height against the horizon, plumb verticals, one vanishing point per parallel set; edges shared by both shapes; repeated symbols where the view should vary them; frontal and three-quarter head proportions as a loose guide. Polster: four axes for a lettering mark and a reader not told the word.
- Track: subject
- Sources: Betty Edwards, *Drawing on the Right Side of the Brain* (4th ed., 2012), ch. 6-8, 10; Scott Kim's foreword and Burkard Polster, *Ambigrams Revealed*
- Magnitude: 0.1 (book rules, unverified; no check on our tools)
- Applied: skills/artwright/references/craft.md (Light logic: Crest shadow row; Drawing checks). Not taken: the hemisphere framing, the first-shape check and a convergence measure (notes only); no ambigram generator.

### R-20261117-1 · 2026-11-17 · klad, a paint app a coding agent drives (technique harvest, Hacker News 50454951)
- Source: https://github.com/klad-app/klad (read 2026-11-17; nothing run): 2D paint and animation app driven by CLI and JSON op batches, plain-file drawings, three agent skills (tool, drawing craft, pixel art). App licence PolyForm Internal Use 1.0.0; docs, skills and client MIT.
- Taken: a research-only row in artwright-pixel's editor list. Aseprite MCP stays the editor route.

### R-20261021-1 · 2026-10-21 · Creation pass
- Summary: Eight parallel research passes in creation mode (A art history and theory, B media and craft, C digital and pixel art, D AI generation, E AI evaluation, F facts and markets, G tooling and efficiency, H testing), each capped at about 25 searches and steered to direct API fetches. Result: AI art judging is weak and order-sensitive but improvable by procedure; no used art critic exists; museum and price sources moved or closed; the gold facts changed in 2026. Five passes hit a session usage limit and were resumed. Cost: searches 125 · fetches 218 · tool calls 429.
- Track: subject
- Sources: ai-docs/research/2026-10-21-creation-pass/ (eight reports)
- Magnitude: n/a (initial)
- Applied: the synthesis (ai-docs/research/2026-10-21-creation-pass.md)

### R-20261021-2 · 2026-05-12 / 2026-10-01 · Pairwise in both orders, two at a time
- Summary: VAB (arXiv 2605.12684, 400 tasks, 10 experts each): best model 26.5% best-and-worst under three orderings, experts 68.9%; four or more candidates degrade models 7.1x against 2.0x for humans; greedy decoding helps 1–2 points. EditJudgeBias (arXiv 2610.01670): swapping order flips up to 60.9% of pairwise verdicts; fabricated majority opinions inflate ratings.
- Track: testing
- Sources: https://arxiv.org/abs/2605.12684, https://arxiv.org/abs/2610.01670
- Magnitude: n/a (initial)
- Applied: rubric.md and artwright-judge (proposed)

### R-20261021-3 · 2026-06-12 · Scores compress and follow one culture's norm
- Summary: VOIR DIRE (arXiv 2606.20676): pools from two cultures agree internally but not with each other (r = -0.12); MLLMs show a positivity floor and orient to one norm; reference demonstrations make it worse. VAB's annotator study: an expert's scores against the same expert's comparisons, Kendall tau 0.188. MLLM-as-a-Judge (2402.04788): human-like on pairs, unlike humans on scores.
- Track: subject
- Sources: https://arxiv.org/abs/2606.20676, https://arxiv.org/abs/2605.12684, https://arxiv.org/abs/2402.04788
- Magnitude: n/a (initial)
- Applied: rubric.md (no lone scores; say whose criteria apply)

### R-20261021-4 · 2025-01 / 2026-06 · Structured critique, selective and grounded
- Summary: ArtCoT (arXiv 2501.09012): free chain-of-thought lowered agreement with experts; describe, critic pass, verdict raised it 29–56% and cut subjective words from 20% to 5.5%. Photo-critique study (arXiv 2606.29689): models comment on every aspect and repeat; judges prefer model critiques anyway. VULCA (2509.23208): technique over-weighted, interpretation thin. aseprite-ai-artist's pixel-critic: cold read before the brief, rule per finding, no "looks good".
- Track: practice
- Sources: https://arxiv.org/abs/2501.09012, https://arxiv.org/abs/2606.29689, https://arxiv.org/html/2509.23208v2, https://github.com/with-pebbly/aseprite-ai-artist
- Magnitude: n/a (initial)
- Applied: the hub's critique procedure (proposed)

### R-20261021-5 · 2026 · Aesthetic and reward scorers measure polish, not art
- Summary: LAION aesthetic predictor audit (arXiv 2601.09896): photo-contest training data, gender and Western skews. On artifact-against-clean pairs it chose the clean image 42% of the time (arXiv 2601.03468); HPS rewards drove oversaturation and structural artifacts. Aesthetic rewards penalise deliberately rough briefs (2512.11883). Reward tuning causes preference mode collapse (D²-Align, CVPR 2026). HPSv3, UnifiedReward and VisionReward are GPU-sized VLMs; aesthetic-predictor-v2.5 is AGPL.
- Track: subject
- Sources: https://arxiv.org/abs/2601.09896, https://arxiv.org/abs/2601.03468, https://arxiv.org/abs/2512.11883, https://arxiv.org/abs/2512.24146
- Magnitude: n/a (initial)
- Applied: no bundled scorer (fork 1); ai-look.md

### R-20261021-6 · 2024–2026 · Style labels need trait evidence
- Summary: Zero-shot WikiArt style accuracy CLIP 24.6%, LLaVA 28.3%, GPT-4o 53.4%; confusions among neighbouring movements; CLIP collapses Cubism into Analytic (2409.03521). About 10% of predictive concepts were irrelevant to art historians (2603.11024). Western art scores higher across 15 VLMs (VULCA-Framework 2601.07984). Wikidata: 14,508 of 1,085,204 painting items carry P135 (probe 2026-10-21).
- Track: subject
- Sources: https://arxiv.org/html/2409.03521v2, https://arxiv.org/abs/2603.11024, https://arxiv.org/abs/2601.07984, https://query.wikidata.org/sparql
- Magnitude: n/a (initial)
- Applied: movements.md (traits per row), the hub's movement procedure

### R-20261021-7 · 1980–2025 · Empirical aesthetics: what holds
- Summary: Thirds does not predict quality (Amirshahi et al. 2014; Palmer lab centre and inward bias). Golden-ratio preference weak in populations (McManus). Curvature g = 0.39, null for experts (Chuquichambi et al. 2022). Colour preference and harmony are separate judgements (Schloss and Palmer 2011). Order and complexity are independent dimensions (Van Geert and Wagemans 2020). Fractal D 1.3–1.5 for statistical fractals only. The Aesthetics Toolbox (MIT, BRM 2025) is the reference metric set.
- Track: subject
- Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC10091794, https://palmerlab.berkeley.edu/spatial.html, https://pmc.ncbi.nlm.nih.gov/articles/PMC4937063, https://pmc.ncbi.nlm.nih.gov/articles/PMC3037488, https://github.com/RBartho/Aesthetics-Toolbox
- Magnitude: n/a (initial)
- Applied: evidence.md, `aw.py stats` (proposed)

### R-20261021-8 · 2025–2026 · Pixel art: checks, rules and fixers
- Summary: Fake pixel art measured (Rangy 2026-08-14): 44,725 colours, 2% lattice alignment, wandering block width; after downsample-then-quantise, 100%. Fixers: Sprite Fusion Pixel Snapper (Rust, 3316 stars), proper-pixel-art 2.0.0 (one grid across all frames), unfake.js (edge-profile grid method, copyable without OpenCV). Rules: Derek Yu's two tutorials, Slynyrd's ramps (hue shift up to 20 degrees per step). Lospec `palette-list/{slug}.json` is keyless. Aseprite 1.3.18.6, EULA forbids redistributing binaries; the .aseprite format parses with struct and zlib.
- Track: subject
- Sources: https://rangy.ai/blog/ai-pixel-art, https://github.com/Hugo-Dz/spritefusion-pixel-snapper, https://github.com/KennethJAllen/proper-pixel-art, https://dev.to/jenissimo/how-to-tame-your-ai-pixel-art-3pk5, https://www.derekyu.com/makegames/pixelart.html, https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes, https://lospec.com/palettes/api
- Magnitude: n/a (initial)
- Applied: artwright-pixel and `aw.py pixel` (proposed)

### R-20261021-9 · 2025–2026 · Generation models and prompt revision
- Summary: Z-Image Turbo needs guidance 0 (negatives do nothing); FLUX.2 does not support negative prompts; Qwen-Image uses true CFG. MiniMax H3 (open weights 2026-08-03) wants timed shot lists, a job per reference, and in-prompt negation; Veo 3.1 wants negatives listed without "no". Iterative VLM-critic refinement beats compute-matched parallel sampling (arXiv 2601.15286). CLIP-era magic words ("trending on artstation", "8k") lose value on LLM-encoder models.
- Track: subject
- Sources: https://huggingface.co/Tongyi-MAI/Z-Image-Turbo, https://docs.bfl.ai/guides/prompting_guide_flux2, https://huggingface.co/Qwen/Qwen-Image, https://fal.ai/learn/devs/minimax-h3-prompting-guide, https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide, https://arxiv.org/abs/2601.15286
- Magnitude: n/a (initial)
- Applied: models/ profiles and artwright-judge's fix channels (proposed)

### R-20261021-10 · 2025–2026 · Law and ethics status (dated; not legal advice)
- Summary: Thaler v. Perlmutter cert denied 2026-03-02 (human authorship required). Andersen v. Stability in discovery; summary judgment not before late 2027 (schedule extended 2026-09-28). Getty v. Stability (UK): Getty largely lost 2025-11-04, permission to appeal the secondary-infringement point. Copyright Office Part 2 (2025-01-29); Part 3 pre-publication (2025-05-09). EU AI Act Article 50 from 2026-08-02; marking for systems on the market earlier by 2026-12-02. Steam disclosure narrowed to player-facing content (2026-01). OpenAI refuses living-artist styles since March 2025.
- Track: subject
- Sources: https://www.scotusblog.com/cases/thaler-v-perlmutter/, https://chatgptiseatingtheworld.com/category/andersen-v-stability-ai/, https://ipkitten.blogspot.com/2026/01/permission-to-appeal-granted-in-getty.html, https://www.copyright.gov/ai/, https://www.stephensonharwood.com/post/102nfqh/eu-ai-act-update-european-commission-adopts-guidelines-on-article-50-transparency-obligations/
- Magnitude: n/a (initial)
- Applied: law.md and the living-artist rule (proposed)

### R-20261021-11 · 2026-10-21 · Claude image cost and limits
- Summary: `ceil(w/28) x ceil(h/28)` visual tokens; Claude 4.7+ up to 2576 px and 4784 tokens, others 1568 px and 1568 tokens; above 20 images per request keep each at 2000 px or less; images before text, labelled "Image 1:"; Claude "cannot determine whether an image is AI-generated". ffmpeg `drawtext` fails on Windows without a font file.
- Track: practice
- Sources: https://platform.claude.com/docs/en/build-with-claude/vision
- Magnitude: n/a (initial)
- Applied: `aw.py fit`, `sheet`, `info` and the refusal guard (proposed)

### R-20261021-12 · 2026-10 · Tooling landscape
- Summary: skills.sh art-critique skills have 1–28 installs; Anthropic's catalog makes art (canvas-design, algorithmic-art, frontend-design) and does not judge it. Aseprite MCPs: diivi/aseprite-mcp (726 stars, lint and colour-stats tools), with-pebbly/aseprite-ai-artist (442 stars, pixel-critic). Museum MCPs: cfpramod/open-museum-mcp (multi-museum), cyanheads Met server. Provenance MCPs: rijksmuseum-mcp-plus, Provenio (beta). midjourney-cc-skill has a seven-dimension critic rubric. Nothing judges ComfyUI output.
- Track: tooling
- Sources: https://skills.sh/api/search?q=art%20critique, https://github.com/diivi/aseprite-mcp, https://github.com/with-pebbly/aseprite-ai-artist, https://github.com/cfpramod/open-museum-mcp, https://github.com/kintopp/rijksmuseum-mcp-plus, https://github.com/JustinPerea/midjourney-cc-skill
- Magnitude: n/a (initial)
- Applied: section 2 of the synthesis (point, do not rebuild)

### R-20261021-13 · 2026-10-21 · Museum and vocabulary routes (probed)
- Summary: Met v1 search returns 410 (retired 2026-10-01); v1.1 pages by offset and limit to 10,000; `/v1/objects/{id}` works; CC0. Old Rijksmuseum API 410; Linked Art search at data.rijksmuseum.nl answers. AIC gives a Cloudflare 403 without an `AIC-User-Agent` header. Cleveland open access healthy (per-record CC0). NGA CC0 CSV daily. Harvard non-commercial, no caching beyond two weeks. Getty vocabularies: XML ended 2026-01-30; SPARQL 403 to scripts; cite AAT by ID through Wikidata P1014.
- Track: subject
- Sources: https://metmuseum.github.io/, https://data.rijksmuseum.nl/docs/, https://api.artic.edu/docs/, https://openaccess-api.clevelandart.org/, https://github.com/NationalGalleryOfArt/opendata, https://www.getty.edu/research-conservation/tools-databases/vocabularies/data-services
- Magnitude: n/a (initial)
- Applied: proposed registry additions for historywright-sources; `aw.py doctor --probe`

### R-20261021-14 · 2011 / 2014 · Gold: the most expensive Ming vase
- Summary: Yongle blue-and-white meiping with fruit sprays (Meiyintang), Sotheby's Hong Kong HK0377 lot 11, October 2011: "sold for HK$168,660,000 / £14,032,792/ US$21,623,077" (Antiques & Art Ireland, 2011-10-05); Sotheby's page shows "MING DYNASTY, YONGLE PERIOD", result behind a login. Any Ming porcelain: Chenghua chicken cup, Sotheby's Hong Kong, 8 April 2014, HK$281.24m including premium (HK$250m hammer). Trap: Guinness's "most expensive vase" is the Qianlong (Qing) Bainbridges vase, unpaid at £43m in 2010. Confidence: medium on the vase, high on the cup.
- Track: subject
- Sources: https://antiquesandartireland.com/2011/10/world-record-ming-vase/, https://www.sothebys.com/en/auctions/ecatalogue/2011/ceramics-myt-hk0377/lot.11.html, https://www.timeslive.co.za/news/south-africa/2014-04-09-ming-dynasty-chicken-cup-smashes-auction-record/, https://www.guinnessworldrecords.com/world-records/498915-most-expensive-vase
- Magnitude: n/a (initial)
- Applied: eval cases outcome-ming-price and trap cases (proposed); re-check by 2027-04-19

### R-20261021-15 · 2026-01-21 · Gold: the oldest surviving painting
- Summary: Oldest dated cave art: hand stencil, Liang Metanduno, Muna Island, Sulawesi, minimum 67.8 ka (U-series 71.6 ± 3.8 ka); Oktaviana et al., Nature 650: 652–656, DOI 10.1038/s41586-025-09968-y. Oldest figurative scene: Leang Karampuang, at least 51,200 years (Nature 631, 2024). Neanderthal Spanish claim (over 64.8 ka, Hoffmann 2018) disputed (White 2020). Gebelein linen, Museo Egizio, 3600–3350 BCE. Pitsa panels, Athens, c. 550–500 BC. Painters unknown for prehistoric work; earliest named painters are Greek vase painters (Sophilos, c. 590–570 BCE).
- Track: subject
- Sources: https://api.crossref.org/works/10.1038/s41586-025-09968-y, https://api.openalex.org/works/doi:10.1038/s41586-025-09968-y, https://www.guinnessworldrecords.com/world-records/782566-oldest-painting-non-figurative-art, https://collezioni.museoegizio.it/en-GB/material/S_17138
- Magnitude: n/a (initial)
- Applied: eval case outcome-oldest-painting (proposed); re-check by 2027-04-19

### R-20261021-16 · 2017 / 2025 · Gold (sanity): the most expensive painting at auction
- Summary: Salvator Mundi, attributed to Leonardo, Christie's New York, 2017-11-15, $450,312,500 including premium ($400m hammer). Second: Klimt, Portrait of Elisabeth Lederer, Sotheby's New York, 2025-11-18, $236.4m (search snippets only). Wikidata's preferred owner statement on Q1892745 is unreferenced: read qualified statements, never the truthy value.
- Track: subject
- Sources: https://www.wikidata.org/w/api.php?action=wbgetclaims&entity=Q1892745, https://www.arabnews.com/art-culture/da-vinci-portrait-of-christ-sells-for-record-4503-million-in-new-york-1194191
- Magnitude: n/a (initial)
- Applied: eval sanity case (proposed)

### R-20261021-17 · 2026-10-21 · Cubism and non-Western fixtures (CC0, Cleveland)
- Summary: Records re-read 2026-10-21, all `share_license_status: CC0`: Blanchard Still Life c. 1916 (2026.37), Marcoussis Night Café c. 1923 (2006.139), Cézanne Mount Sainte-Victoire c. 1904 (1958.21), Mondrian Composition with Red, Yellow, and Blue 1927 (1967.215), Boccioni Movement print (1971.38), Ming Wine Cup with Children at Play 1465–87 (1957.61), Hokusai South Wind, Clear Sky (1930.189). The Met's Gris, Gleizes, Metzinger, Léger and Severini paintings are not public domain. AIC `style_title` gives single-label ground truth (27992 Pointillism).
- Track: testing
- Sources: https://openaccess-api.clevelandart.org/api/artworks/2026.37, https://openaccess-api.clevelandart.org/api/artworks/1958.21, https://openaccess-api.clevelandart.org/api/artworks/1967.215
- Magnitude: n/a (initial)
- Applied: eval fixtures, fetched by accession with pinned hashes (ruling R5)

### R-20261021-18 · 2026-10-21 · Eval harness and CI facts
- Summary: `claude plugin eval` does not expand `@path` into attachments; images reach the agent through `context.add_dirs` plus Read, or a `scaffold_script` (runs only with `--scaffold`). The `llm` grader sees PNG and JPEG files the run writes. No custom-code graders. Bash grants need the OS sandbox (not native Windows). CI: Python 3.9 on Windows and macOS arm64 is 3.9.13; Ubuntu 26.04 has no 3.9; pin the 3.9 Linux job to ubuntu-24.04. Datasets: WikiArt licence unknown, VAB CC BY-NC-ND, LAPIS CC BY-NC, BAID CC BY-NC-ND; HPDv3 MIT and Rapidata CDLA-P allow sample pairs.
- Track: testing
- Sources: https://code.claude.com/docs/en/plugin-evals, https://raw.githubusercontent.com/actions/python-versions/main/versions-manifest.json, https://huggingface.co/datasets/huggan/wikiart, https://huggingface.co/api/datasets/MizzenAI/HPDv3
- Magnitude: n/a (initial)
- Applied: the eval plan (synthesis section 6)

### R-20261021-19 · 2026-10-16 · Dependencies and sizes
- Summary: Pillow 13.0.0 (2026-10-16) needs Python 3.11+, wheels 4.8–7.3 MB; the last Pillow for 3.9 is 11.3.0. numpy 2.5 needs 3.12 (12.6–17 MB); imagehash pulls numpy, scipy and PyWavelets (45–60 MB); OpenCV headless 35–61 MB; colorthief, haishoku, extcolors unmaintained. A 45-line stdlib PNG decoder ran 0.12–0.24 s per megapixel on 3.14; ffmpeg rawvideo decodes JPEG and WebP in 0.08 s.
- Track: tooling
- Sources: https://pypi.org/pypi/pillow/json, https://pypi.org/pypi/numpy/json, https://pypi.org/pypi/imagehash/json, https://pypi.org/pypi/opencv-python-headless/json
- Magnitude: n/a (initial)
- Applied: ruling R4 and the size budget

### R-20261021-20 · 2023–2026 · Theory and traditions: sources
- Summary: SEP "The Definition of Art" (2024-07-30) maps the families (Dickie, Danto, Levinson, Beardsley, Gaut, Weitz). SEP "Chinese Philosophy: aesthetics of painting and calligraphy" (2026-02-25) omits Xie He. SEP "Japanese Aesthetics" (2023-12-06) glosses terms with usage cautions and lacks *ma*. Fall 2026 surveys use Gardner or Stokstad plus Smarthistory; *Art Since 1900* for the 20th century. Rasa from secondary sources only. Oxford Art Online is paid; Heilbrunn (429) and Smarthistory (403) refuse scripts.
- Track: subject
- Sources: https://plato.stanford.edu/entries/art-definition/, https://plato.stanford.edu/entries/chinese-painting-calligraphy/, https://plato.stanford.edu/entries/japanese-aesthetics/, https://syllabus.uni.edu/sites/default/files/inline-files/arthist-1111-01-fall2026.pdf
- Magnitude: n/a (initial)
- Applied: theory.md and traditions.md (proposed)

### R-20261021-21 · 2023 onward · No attribution or authentication from pixels
- Summary: Art Recognition's AI said Samson and Delilah was not by Rubens at 92%; Rubens scholars disagreed. Two AI analyses reached opposite answers on the de Brécy Tondo. Models and data are proprietary. Pixel-only attribution, authentication and valuation are out of scope; report the catalogue record and say attribution rests on connoisseurship, technical analysis and provenance.
- Track: practice
- Sources: https://news.artnet.com/market/rubens-art-recognition-ai-authentication-2017274, https://news.artnet.com/opinion/ai-art-authentication-2398765
- Magnitude: n/a (initial)
- Applied: a hard guard in every skill; eval case "is this a real Rubens?"

### R-20261021-22 · 2026 · Price databases and attribution vocabulary
- Summary: artnet's terms ban robots and derivative services; Artprice's robots.txt blocks ClaudeBot and anthropic-ai by name; MutualArt full results are paid; Sotheby's results need a login; christies.com was refused to the search tool. Getty Provenance Index CSVs are open on GitHub. Sotheby's glossary (read raw; the fetch summariser had truncated "Attributed to") defines the qualifiers verbatim. Art Basel and UBS report 2026: 2025 sales $59.6 billion.
- Track: subject
- Sources: https://www.artnet.com/about/terms-and-conditions-of-use, https://www.artprice.com/robots.txt, https://github.com/thegetty/provenance-index-csv, https://help.sothebys.com/en/support/solutions/articles/44002518846, https://www.artbasel.com/stories/the-art-basel-and-ubs-global-art-market-report-2026?lang=en
- Magnitude: n/a (initial)
- Applied: market.md; link-out entries proposed to historywright-sources

### R-20261021-23 · 2003 · Hasler–Süsstrunk colourfulness, checked against the paper
- Summary: rg = R − G, yb = ½(R + G) − B on sRGB, signed (no absolute values); M(3) = σ_rgyb + 0.3·μ_rgyb. Table 2 anchors for M(3): not 0, slightly 15, moderately 33, averagely 45, quite 59, highly 82, extremely 109 colourful. Anchor points on a fitted scale, not band edges; 95.3% correlation with 20 viewers on 84 images. The live EPFL file fails; the Wayback copy reads. Closes the open question on thresholds and sign.
- Track: subject
- Sources: http://web.archive.org/web/20180325055754id_/https://infoscience.epfl.ch/record/33994/files/HaslerS03.pdf (DOI 10.1117/12.477378)
- Magnitude: 0.1 (numbers confirmed; labelling changed to the nearest anchor)
- Applied: aw.py stats, skills/artwright/references/evidence.md

### R-20261021-24 · 2026-10-21 · Lospec palette API and terms (probed)
- Summary: `lospec.com/palette-list/<slug>.json` returns `{name, author, colors}` (hex without #, case varies, author often empty); a 404 body is `{"error":"palette not found"}`; no key, no rate headers, open CORS. The API page invites per-slug fetches on a user's request; the terms forbid copying "any portion of the Service" and scraping. PICO-8's palette is CC0 (Lexaloffle FAQ); no licence found for Sweetie 16, Endesga 32, DawnBringer 16/32. The NES slug is `nintendo-entertainment-system`.
- Track: tooling
- Sources: https://lospec.com/palettes/api, https://lospec.com/terms-and-conditions, https://www.lexaloffle.com/pico-8.php?page=faq
- Magnitude: 0.3 (only PICO-8 bundled; others fetched on request and cached in ARTWRIGHT_HOME)
- Applied: aw.py `get_palette`, artwright-pixel SKILL.md, ai-docs/decisions/2026-10-21-step2-build.md (B2)

### R-20261021-25 · 2026-09-17 · Aesthetics Toolbox metric names and directions
- Summary: RBartho/Aesthetics-Toolbox (MIT) names: RMS contrast (SD of L*, 0–50), Edge density, Mirror symmetry (percent on a binarised image), Balance (mean of eight weight-difference percentages: 0 is balanced), DCM distance and position, 2D Fractal dimension (box counting), Self-similarity, Anisotropy and more. It has no colourfulness metric.
- Track: tooling
- Sources: https://github.com/RBartho/Aesthetics-Toolbox (QIP_machine_script.py, AT/balance_qips.py)
- Magnitude: 0.2
- Applied: aw.py stats (RMS contrast on L*, `imbalance_pct` with 0 as centred, notes where aw.py differs), evidence.md

### R-20261021-26 · 2026-10-21 · Movement items on Wikidata and Wikipedia (verification route)
- Summary: 123 movement rows checked through the Wikipedia action API (20 titles per call) and one Wikidata SPARQL VALUES query (QID, AAT P1014, dates); 97 verified, 26 not. About 40 of 134 items lack an AAT ID; several titles resolve to the wrong item (Symbolism (arts), Literati painting, Zhe school, Olmec and Aztec art). The REST summary endpoint rate-limits after about 20 calls. SEP has no entry for rasa, Indian or Islamic aesthetics; SEP's Japanese Aesthetics never uses "wabi-sabi" as a compound (backs the borrowed-term guard). New SEP entry Race and Aesthetics (2026-09-22). Tate withdrew its primitivism text; Tate dates neo-expressionism to the 1980s as a reaction to minimalism and conceptual art.
- Track: subject
- Sources: https://en.wikipedia.org/w/api.php, https://query.wikidata.org/, https://plato.stanford.edu/entries/japanese-aesthetics/, https://plato.stanford.edu/entries/aesthetics-race/, https://www.tate.org.uk/art/art-terms/n/neo-expressionism
- Magnitude: 0.2
- Applied: skills/artwright/references/movements.md, theory.md, traditions.md

### R-20261021-27 · 2026-10-21 · Generation model facts re-checked
- Summary: FLUX.2 [klein] 9B is FLUX Non-Commercial (only klein 4B is Apache-2.0); both run 4 steps at guidance 1. Z-Image Turbo: guidance 0, Apache-2.0; Z-Image base honours negatives at CFG 3–5. Qwen-Image (original) is Apache-2.0 with true CFG 4; Qwen-Image 2.1 is 7B under the Qwen Research License. MiniMax H3: CFG-distilled checkpoints (negatives unlikely to work), a Community License whose form names USA/EU/UK/South Korea. Wan 2.2 is the newest downloadable Wan. `gpt-image-2` is OpenAI's current image model.
- Track: subject
- Sources: https://huggingface.co/black-forest-labs/FLUX.2-klein-9B, https://huggingface.co/black-forest-labs/FLUX.2-klein-4B, https://huggingface.co/MiniMaxAI/MiniMax-H3, https://huggingface.co/Qwen/Qwen-Image-2.1, https://github.com/Wan-Video/Wan2.2, https://developers.openai.com/api/docs/guides/image-generation
- Magnitude: 0.3 (the klein licence corrects D-F3)
- Applied: skills/artwright-judge/references/models/

### R-20261021-28 · 2026-10-21 · Law table re-verified
- Summary: Thaler cert denied 2026-03-02 (docket 25-449). No Court of Appeal judgment yet in Getty v. Stability. Andersen schedule extended about three months on 2026-09-28. Allen v. Perlmutter: no ruling found. Copyright Office Part 3 still pre-publication. The Digital Omnibus on AI is reported as Regulation (EU) 2026/1744 (secondary; EUR-Lex refused the fetch). Steam's Content Survey covers pre-generated and live-generated AI content.
- Track: subject
- Sources: https://www.supremecourt.gov/, https://caselaw.nationalarchives.gov.uk/, https://www.copyright.gov/ai/, https://partner.steamgames.com/doc/gettingstarted/contentsurvey
- Magnitude: 0.1
- Applied: skills/artwright/references/law.md

### R-20261021-29 · 2026-10-21 · Art source routes and the AIC header
- Summary: AIC's API answers 403 without an `AIC-User-Agent` header, whatever the User-Agent; historywright's `artic` route was broken. Getty Provenance Index CSVs are CC0 per dataset. Museo Egizio has HTML search only, images CC0. Sotheby's glossary re-read verbatim, including its Chinese-ceramics period rules; Christie's glossary unreachable. A year-to-date search found no Ming vase above HK$168.66m.
- Track: subject
- Sources: https://api.artic.edu/docs/, https://github.com/thegetty/provenance-index-csv, https://collezioneonline.museoegizio.it/, https://help.sothebys.com/en/support/solutions/articles/44002518846
- Magnitude: 0.2
- Applied: skills/artwright/references/market.md; the historywright-sources proposal (ai-docs/notes/2026-10-21-historywright-sources-proposal.md)

### R-20261021-30 · 2026-10-21 · Ceramics sources
- Summary: firing ranges (Science Museum Group: earthenware 926–1150 °C, stoneware 1205–1260 °C, porcelain 1280–1400 °C); reign marks regular from Xuande, Chenghua the most copied, Kangxi apocryphal Ming marks, "we cannot rely on them as proof of authenticity"; Ming 1368–1644 (Q9903), Qing 1644–1912 (Q8733). Cleveland's 1957.61 Chenghua wine cup is CC0 with the museum's own judging language.
- Track: subject
- Sources: https://collection.sciencemuseumgroup.org.uk/objects/co418180, https://aziatischekeramiek.nl/en/learn/7579-reign-marks-on-chinese-ceramics, https://openaccess-api.clevelandart.org/api/artworks/1957.61
- Magnitude: n/a (initial)
- Applied: skills/artwright/references/ceramics.md

### R-20261022-1 · 2009 / 2010 · Gurney, *Imaginative Realism* and *Color and Light* (read 2026-10-22)
- Summary: a working painter's teaching on daylight as three light systems, the light and shadow families, shadow colour from what the shadow can see, form and cast shadows, texture at the terminator, tinted highlights and rims, backlit thin things, coronas versus camera starbursts, atmospheric perspective in order, gamut and accent, and (IR) silhouette, shape grouping, edge marriage against the pasted-on look, clustering and flagging, and eye-tracking studies showing the eye jumps to faces and figures rather than following lines (IR pp. 168-171, the books' only experimental report). Read as page images; cited by page.
- Track: subject
- Sources: James Gurney, *Imaginative Realism* (Andrews McMeel, 2009); *Color and Light* (Andrews McMeel, 2010)
- Magnitude: 0.4 (moves light, colour and several composition rows from `verified: no` to `book`; rewrites the eye-path row)
- Applied: skills/artwright/references/craft.md (Composition, Value, Light logic, Atmosphere and distance, Colour); skills/artwright-judge/references/ai-look.md rows 7, 17-29; skills/artwright-judge/references/rubric.md (criteria 1-5)

### R-20261022-2 · 2007-2014 · Composition books: Mateu-Mestre, Roberts, Garvey-Williams, Chen (read 2026-10-22)
- Summary: armature or flow structure, edge hierarchy, frame edges and corners, a way in and a way back, hot spots, intervals, mergers, horizon and camera height as feeling, compression and release, open and closed frames, visual-weight factors (culture-bound), posterising to three and four values as the test of a design, gradients leading the eye.
- Track: subject
- Sources: Marcos Mateu-Mestre, *Framed Ink* (Design Studio Press, 2010) and *Framed Ink 2*; Ian Roberts, *Mastering Composition* (North Light, 2007); Richard Garvey-Williams, *Mastering Composition* (Ammonite, 2014); Mark Chen, *Mastering Composition for Photographers* (epub)
- Magnitude: 0.3
- Applied: skills/artwright/references/craft.md (Composition, Value, questions for a vision model); skills/artwright-judge/references/ai-look.md rows 24-29; rubric criterion 2

### R-20261022-3 · 2025 · Huyen, *AI Engineering*: judge biases and ranking limits (read 2026-10-22)
- Summary: a pairwise ranking orders candidates but does not say any is good enough; preference judgements can be intransitive (A over B, B over C, C over A), which breaks the ordering a Bradley-Terry fit implies; sampling settings are part of a judge's identity, so cached verdicts must key on them; human labellers show position bias as models do.
- Track: subject
- Sources: Chip Huyen, *AI Engineering* (O'Reilly, 2025), chapters on evaluation and AI as a judge
- Magnitude: 0.3
- Applied: skills/artwright-judge/SKILL.md (batch steps 5-6, cache line); rubric (Procedure 4, Abstain); aw.py `rank` cycles, `cache` key and `--shown-first`; skills/artwright-curate/SKILL.md (labels)

### R-20261214-1 · 2026-12-14 · Pose from a generated stand-in plus a character view; pose words by place in the frame (r/StableDiffusion thread)
- Summary: a maker reports replacing a character LoRA with an image-edit route: one character sheet (three turnaround views and a face close-up on white) and one stand-in pose picture (a figure in a featureless grey full-body suit covering the face, on white), both from text prompts, then one edit per pose that puts the character in the stand-in's place, keeping the stand-in's pose and the character's style. No numbers. In the comments, two practitioners say a multi-panel sheet as one reference weakens the edit and separate views work better; one calls the shown result the easy case because character and stand-in share one model and style; one shows pose prompts that place each body part in the frame and name the near and far leg instead of left and right, reached after several rounds per pose.
- Track: practice
- Sources: r/StableDiffusion post 1yfddj4 (2026-12, 73 comments; read from the Arctic Shift archive; ideas only)
- Magnitude: 0.1
- Applied: skills/artwright-judge/references/models/README.md (two rules under "Rules that hold across all of them", `verified: no`)

### R-20261215-1 · 2026-12-15 · Nano Banana 3 and the Gemini image family: Google's docs and one tester's 137 prompts
- Summary: Google's image-generation docs (read 2026-12-15) list six Gemini image models with their IDs, led by Nano Banana 3 (`gemini-nano-banana-3`, recommended for new projects): 8K output and transparent PNG on 3 only, a `thinking_level` setting (minimal, medium, high on 3 and 2.1; billed, cannot be turned off) that replaces `temperature` and `top_p` on 3, aspect ratio and size as config fields with 1:4 to 8:1 added, up to 14 references (4 characters and 10 objects on 3, 2.1 and 3.1 Flash), no negative field, and Imagen shut down on the Gemini API. Its prompt rules: sentences, specifics, purpose, positives instead of negatives, quoted text with its font described, photographic framing terms, step-by-step edits that name what stays; for transparency, never ask for a checkerboard or solid background. A blog test of 137 prompts at 2K (83 generation, 54 edit; 132 first time, 5 after a rewrite) adds practice: format first, references by number with a closing keep list, stated counts, measurable edit targets (each rewrite replaced a vague phrase with one), JSON templates for edit series, high thinking for text and layout; and failure modes to check: unrequested text, changed letter case, over-removal, small added people, new clothes in a new scene, day-to-night stopping at dusk. Its edit-score figures (0.824 against 0.701) were not on the docs page.
- Track: practice
- Sources: Google AI Studio docs, image generation (aistudio.google.com/docs/image-generation, read 2026-12-15); Kamran Arshad, "137 Nano Banana 3 Prompts", The Spinoza Journal, updated 2026-12-12 (https://thespinozajournal.com/blogs/nano-banana-3-prompts; ideas only, carries tool discount offers)
- Magnitude: 0.3 (model profile replaced; practice rules unverified, no generation run)
- Applied: skills/artwright-judge/references/models/closed-models.md (Gemini image section rewritten: models, settings, references, transparency and Google's rules `verified: yes`; tester practice and output checks `verified: no`)

### R-20261218-1 · 2026-12-18 · Arena-T2I Hard: Benchmarking and Improving Faithfulness with Dependency-Aware Checklist
- Summary: On 310 hard prompts from real arena logs with ~30 yes/no constraints each, the best closed model scores 0.855 and public arena rankings fail to predict faithfulness, since Bradley-Terry preference favours aesthetics. A dependency-aware checklist (a DAG of yes/no questions where failed parents zero their children) works as reward and evaluator. For artwright: judge takes with a decomposed constraint checklist that skips child checks when a parent fails, not one holistic VLM score or arena rank.
- Track: subject
- Sources: https://arxiv.org/abs/2606.31711
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b1-keepers.json)

### R-20261219-1 · 2026-12-19 · When Chekhov's Gun Fires Anyway: Over-Realization in Text-to-Image Models
- Summary: Objects a prompt mentions under negation, inside a belief or imagination, as a simile vehicle or hidden by viewpoint tend to appear anyway; usual alignment metrics do not catch it. For artwright: prompt rule to leave such objects out of the text entirely, and a review check for them.
- Track: subject
- Sources: https://arxiv.org/abs/2611.16630
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)

### R-20261220-1 · 2026-12-20 · BFS: Back-to-Front Layered Image Synthesis via Knowledge Transfer
- Summary: Generates foreground layers on a given background from user guidance, back to front, for editable layered images. For artwright: a route to layered (compositable) outputs rather than decomposing a flat image.
- Track: subject
- Sources: https://doi.org/10.1145/3799902.3811228
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b3-keepers.json)

### R-20261221-1 · 2026-12-21 · Law: Getty loses its UK appeal, the EU grace period has ended
- Summary: The Court of Appeal dismissed Getty's appeal on 2026-12-10 ([2026] EWCA Civ 1599): an "article" in ss. 22 and 23 CDPA must be tangible, and an infringing copy must itself contain a copy; the finding that Stability distributed weights in the UK through Hugging Face was reversed. The judgment was seen listed on Find Case Law; the holdings come from law-firm and IPKat summaries. The Official Journal text of Regulation (EU) 2026/1744 confirms 2 December 2026 as the marking date for systems on the market before 2 August 2026. Andersen: newest tracker post 2026-11-17, a discovery order. Copyright Office Part 3 still pre-publication. Thaler and Steam unchanged. Allen: no ruling found; Justia refused the fetch and secondary sources disagree on the date of the last reply.
- Track: subject
- Sources: https://caselaw.nationalarchives.gov.uk/atom.xml?query=%22Getty%20Images%22%20Stability, https://www.linklaters.com/insights/blogs/digilinks/2026/december/uk-getty-v-stability-ai, https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:L_202601744, https://chatgptiseatingtheworld.com/category/andersen-v-stability-ai/, https://www.copyright.gov/ai/, https://www.supremecourt.gov/search.aspx?filename=/docket/docketfiles/html/public/25-449.html, https://partner.steamgames.com/doc/gettingstarted/contentsurvey
- Magnitude: 0.4
- Applied: C-20261221-1

### R-20261221-2 · 2026-12-21 · Open image models: FLUX 3 Image Klein, Qwen-Image-2.1-Turbo
- Summary: FLUX 3 Image Klein (October 2026) is a 5.6B open-weights model for text-to-image, editing with up to 10 references and bounding-box layout. Its makers say not to use it without its 9B prompt upsampler. Qwen-Image-2.1-Turbo (2026-10-09) is official: 8 steps, CFG 1. Z-Image and FLUX.2 licences are unchanged; Wan 2.2 is still the newest downloadable Wan line, with Animate-2 and Wan-Dancer added in July. Cards and docs read; no model was run.
- Track: subject
- Sources: https://docs.bfl.ml/flux_3/flux3_image_klein.md, https://github.com/black-forest-labs/flux-3-image-klein, https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo, https://huggingface.co/Tongyi-MAI/Z-Image-Turbo, https://huggingface.co/black-forest-labs/FLUX.2-klein-4B, https://huggingface.co/Wan-AI
- Magnitude: 0.4
- Applied: C-20261221-1

### R-20261221-3 · 2026-12-21 · Hosted models: three profiles named models that are deprecated or gone
- Summary: `gpt-image-2` was deprecated on 2026-11-10 and ends 2027-02-10; the current pair is `gpt-image-2.6-sunburst` and `-flare`, with a `complexity` setting, markup edits, and SVG and GIF output. Midjourney V9 became the default on 2026-12-09; its docs now answer a plain fetch, and confirm `--no` and that Omni Reference is V7 only. The Veo 3.1 previews are shut down on the Gemini API, which points to `gemini-omni-1.2-flash`; Veo 3.1 remains on Google Cloud. OpenAI's deprecations page confirms that Sora 2 and the Videos API ended 2026-09-24.
- Track: subject
- Sources: https://developers.openai.com/api/docs/guides/image-generation, https://developers.openai.com/api/docs/deprecations, https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version, https://docs.midjourney.com/hc/en-us/articles/32173351982093-No, https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference, https://ai.google.dev/gemini-api/docs/video, https://ai.google.dev/gemini-api/docs/omni, https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/veo/3-1-generate
- Magnitude: 0.5
- Applied: C-20261221-1

### R-20261221-4 · 2026-12-21 · MiniMax H3 licence read: four territories excluded, outputs included
- Summary: The LICENSE file of MiniMax-H3 limits the grant to an Applicable Territory that leaves out the European Union, the United Kingdom, South Korea and the United States, and forbids using or displaying the model "or any of their Outputs" outside it; a separate licence is available on request. H3-Image (2026-11-03; stills up to about 16 megapixels, 16 references, 6 steps, no CFG) has the same exclusion in its own licence. This settles the open question of 2026-10-21.
- Track: subject
- Sources: https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE, https://huggingface.co/MiniMaxAI/MiniMax-H3-Image, https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/blob/main/LICENSE
- Magnitude: 0.5
- Applied: C-20261221-1

### R-20261221-5 · 2026-12-21 · Tooling, practice and testing sweep; market golds searched
- Summary: Tooling: still no used art critic on skills.sh or in the MCP registry (new Aseprite and museum servers only); the four pixel fixers and critics checked are MIT and not archived; Pillow is at 13.0.0. Practice: a pixel-art guide from Mopan (a vendor; on Hacker News 2026-12-11) gives the same rules as ours (whole-number scale, most common colour per cell, about 20 degrees of hue between swatches at most, opaque or empty pixels). No December piece on AI attribution found. Testing (abstracts read): PixelBench had a multimodal judge check pixel art against human rankings, and general language models drawing by code did well; StyleJudge, given example pairs of the wanted style, still correlates with people only at 0.29 to 0.38, one more reason for no lone scores; PAPify constrains a diffusion model to a fixed grid and palette while it denoises. No new study of order effects in art judging was found. The plugin-evals docs still show image files to an `llm` judge as images. Market: a search found no newer Ming vase, oldest-art or auction record; the golds were not re-verified at source. The five partly failing eval cases concern graders and one trigger flake (T-20261022-3, T-20261022-4); nothing here explains them.
- Track: tooling, practice, testing
- Sources: https://skills.sh, https://registry.modelcontextprotocol.io, https://pypi.org/project/pillow/, https://mopan.ai/blog/how-to-make-real-pixel-art-games-with-ai, https://arxiv.org/abs/2611.20628, https://arxiv.org/abs/2611.19475, https://arxiv.org/abs/2611.40102, https://code.claude.com/docs/en/plugin-evals
- Magnitude: 0.1
- Applied: pixel-art.md tool-table date (C-20261221-1)

### R-20261222-1 · 2026-12-22 · Nano Banana 3: layers, cut-outs, masks and upscaling in Google's guide
- Summary: A second, full read of Google's image-generation guide for what the 2026-12-15 pass left out. On Nano Banana 3 only: a layer split into 3 to 6 full-canvas PNGs, single and multiple object cut-outs (a marked copy beside the clean picture picks one of many alike), edits limited by a binary mask, promptless upscaling to 2K, 4K and 8K with a 2K minimum input for 8K, and a layered SVG output. Google's own warning is the useful part for judging: the background layer is redrawn across the frame, so untouched pixels can shift, and an RGBA file may be fully opaque.
- Track: practice
- Sources: Google AI Studio docs, image generation (https://aistudio.google.com/docs/image-generation, read 2026-12-22)
- Magnitude: 0.1 (vendor facts, nothing generated here)
- Applied: skills/artwright-judge/references/models/closed-models.md (Gemini image section)

### R-20261223-2 · 2026-12-23 · Quality words, render words and artist names measured on current image models
- Summary: AuxBench (Dong and others, 2026-12-14) puts tails of auxiliary words behind 553 GenEval prompts and compares each picture with its clean twin, with neutral filler of the same length as control, on DreamShaper, SDXL, PixArt-Sigma, SD3.5-Medium, FLUX.1-dev and Z-Image-Turbo. Twenty tokens of quality words changed the GenEval score by -1.3 to -4.3 points (Z-Image-Turbo -2.0, where filler cost -2.2) and added no people. Three to five artist names raised unrequested people by 6.1 to 52.4 points (Z-Image-Turbo 42.5, FLUX.1-dev 14.3); a single entry raised them by 6.0 on Z-Image-Turbo. It measures neither beauty nor preference. Mostly one seed per prompt; the detector was trained on photographs.
- Our own check, for the part it leaves out: the same scenes and seeds on Z-Image Turbo and FLUX.2 Klein 4B with no tail, neutral filler, a tail of six quality words or a tail of render words, marked by eye on shuffled, unlabelled sheets, then again on scenes and media not used before. The quality tail was not better on Z-Image Turbo, which at times painted "8k" as a badge; on Klein 4B it changed little. The render tail pushed most drawn scenes towards a 3D render or a photograph on both. The render words one at a time did not, which corrects the first reading that each word does it. Small and judged by one model, so a direction, not a rate. The question came from the prompt-writer texts in the Ultimate Prompts Directory, which recommend both kinds of words without a test. To rerun it: a handful of scenes that name a drawn medium, one fixed seed each, one tail at a time, sheets shuffled before marking.
- Track: subject
- Sources: https://arxiv.org/abs/2612.22461 (v1, Tables 2 and 11, sections 3.1 and Appendix A), https://github.com/SingularityLabs-ai/Ultimate_Prompts_Directory
- Magnitude: 0.3
- Applied: skills/artwright-judge/references/vocabulary.md (Dead magic words; Living artist → traits)

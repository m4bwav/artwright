# Learnings archive: artwright

Retired entries of [LEARNINGS.md](LEARNINGS.md), each with its reason. IDs are never reused.

### L-018 · 2026-10-25 · A JPEG's 8 px block edges also sit on the 2 and 4 px lattices
- Trigger: `aw.py pixel` read a smooth render saved as a quality 55 JPEG as scale 2 pixel art at 99.7% lattice alignment. The proposed fix (confirm the lattice on luma alone, blaming chroma subsampling) did not work: the luma showed the same steps.
- Hypothesis: the steps are the DCT block edges, which are in luma too; every multiple of 8 is even, so a lattice test at 2 or 4 finds them all.
- Rule: before trusting a small grid scale on a JPEG, measure the share of colour steps on the 8 px lattice; near all of them means blocks (real scale 2 art has about a quarter there). A scale of 8 or 16 on a JPEG cannot be told from blocks this way; say so and look.
- Evidence: Books12.test_jpeg_block_lattice_is_not_a_pixel_grid (2 without the guard, 1 with); 97% of the fixture's steps on the 8 px lattice, a scale 2 palette JPEG 15%; decisions/2026-10-25-books-track12.md H7
- Scope: repo:artwright
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-25
- Retired 2026-12-22: fixed in code, held by test_jpeg_block_lattice_is_not_a_pixel_grid

### L-010 · 2026-10-23 · Leave transparent pixels out of value and colour statistics
- Trigger: `aw.py stats` on a 96x96 painted building sprite (Sawmill.png, a private game project) reported `clip_white` 0.478. That was the transparent share of the canvas: every measure composited the sprite on white first.
- Hypothesis: flattening on a background is right for a photograph or a painting and wrong for a sprite or cut-out, whose canvas is not part of the picture; a white composite turns the background into clipped highlights, a high value key and a grey colour cast.
- Rule: per-pixel statistics read pixels with alpha 128 and up; spatial measures (edges, symmetry, balance, composition) keep the full frame on white; every output says which in `alpha` with the transparent share.
- Evidence: Assets/Art/Buildings/Sawmill.png in a private game project (clip_white 0.4784 before the fix, 2026-10-23); tests Alpha.test_stats_skips_transparent_pixels and test_measures_skip_transparent_pixels
- Scope: repo:artwright
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23
- Retired 2026-12-22: fixed in code, held by test_stats_skips_transparent_pixels and test_measures_skip_transparent_pixels

### L-006 · 2026-10-22 · Trim a museum photograph's mat before any border measure
- Trigger: `comp` flagged tangents, border pull and a blocked entrance on four of seven Cleveland images; every one was the paper, mat or grey backdrop round the work, not the art.
- Hypothesis: collection photographs frame the object with a uniform margin; a border measure reads that margin's edge as a contour on the frame. AI stills have dark vignettes and plain skies that look the same to a loose test.
- Rule: trim only when all four sides have a uniform band that ends before an eighth of the side and three of them are light; report what was trimmed (`margin_trimmed`).
- Evidence: ai-docs/decisions/2026-10-22-books-track5.md E3
- Scope: repo:artwright
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-22
- Retired 2026-12-22: fixed in code, held by test_comp_trims_a_mat

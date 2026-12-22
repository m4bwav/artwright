# Closed models (verify first)

Thin profiles for hosted image and video models. Most facts here come from secondary sources, so check the vendor's current docs before relying on any of them.

Checked 2026-12-21 · Back to [README.md](README.md)

Shared rules for all hosted models:

- Prompt in natural sentences.
- When editing, say what changes and what stays.
- Never use a living artist's name; most vendors refuse it anyway.

## GPT Image (OpenAI)

- **Models:** `gpt-image-2.6-sunburst` (detailed work, precise edits) and `gpt-image-2.6-flare` (fast iteration), through the Image API or as a tool in the Responses API. The 2.5 pair of the same names still works. `gpt-image-2` is deprecated and ends 2027-02-10; `gpt-image-1`, `-1-mini`, `-1.5` and `chatgpt-image-latest` are past their end dates. May need organisation verification. `verified: yes` (developers.openai.com image-generation guide and deprecations page)
- **Settings that change the picture:** `complexity` (low, medium, high; high when left out) sets how much the model plans before drawing, apart from `quality`. High helps dense text and layouts but can add changes nobody asked for, so drop it for a small edit. `verified: yes`
- **Fix channels:** a mask steers an edit but is "entirely prompt-based", so check outside it for changes. A markup layer (circles and sketches on a transparent PNG of the same size) shows where to edit. SVG and animated GIF output exist. `verified: yes`
- **Known weak spots, by OpenAI's own list:** exact text placement, the same character or brand mark across images, precise layout. `verified: yes`
- **Negatives:** no negative field. State positives. `verified: no`
- **Style policy:** refuses "the style of a living artist" (since March 2025) and allows studio styles. Describe traits instead. `verified: no` (press)

## Gemini image (Nano Banana family)

Checked 2026-12-15 against Google's image-generation docs (aistudio.google.com/docs/image-generation; the ai.google.dev page redirects there). R-20261215-1.

- **Models:** Nano Banana 3 `gemini-nano-banana-3` (latest; Google says to use it for new projects), Nano Banana 2.1 `gemini-nano-banana-2.1`, Nano Banana 2 `gemini-3.1-flash-image`, Nano Banana 2 Lite `gemini-3.1-flash-lite-image` (fastest and cheapest, weak with many references and multi-turn edits), Nano Banana Pro `gemini-3-pro-image`, legacy Nano Banana `gemini-2.5-flash-image`. `verified: yes`
- **Settings, not prompt words:** aspect ratio and size are config fields. 1K, 2K and 4K on all; 8K on Nano Banana 3 only; 512 px on 3.1 Flash Image only. Nano Banana 3, 2.1 and 3.1 Flash add 1:4, 4:1, 1:8 and 8:1. `thinking_level` is minimal, medium or high on 3 and 2.1 (default medium), minimal or high on the 3.1 Flash models (default minimal); it cannot be turned off and its tokens are billed. On Nano Banana 3, `temperature` and `top_p` are deprecated in favour of `thinking_level`. `verified: yes`
- **References:** up to 14 images per prompt. Nano Banana 3, 2.1 and 3.1 Flash keep up to 4 characters and 10 objects; Pro keeps 5 at high fidelity; 2.5 Flash takes 3. `verified: yes`
- **Transparency:** Nano Banana 3 only, PNG only (JPEG with transparency is an error). Never write "checkerboard", or a white, black or solid background, into the prompt; say the subject is isolated on a transparent background. Treat alpha under 16 as empty when cropping. `verified: yes`
- **Layers, cut-outs, masks and upscaling** (Nano Banana 3 only, `v1beta` API; read 2026-12-22, R-20261222-1). `verified: yes`
  - Split a picture into 3 to 6 full-canvas PNG layers: name every layer and its content, say that nothing may be re-centred, enlarged or cropped, pass the source's own aspect ratio, and use high thinking for tight layouts. Leave the transparency setting on auto here, or the background layer comes back transparent too. Text layers are pixels, not editable type.
  - The background layer is redrawn everywhere, so pixels nobody touched move. Keep the original and blend the new background in only under the lifted subjects.
  - Pick one object among many alike: send the clean picture and a copy with a red box round it, and ask for the boxed object from the clean one.
  - A black and white mask limits an edit to its white part. Upscaling to 2K, 4K or 8K takes no prompt and no aspect ratio (either is an error); 8K needs a 2K input, so go up in two steps.
  - For glass, smoke or a soft shadow, name the see-through part as well as the material. Read the alpha range of the result: a PNG with an alpha channel can still be opaque all over.
- **Google's prompt rules:** describe the scene in sentences and be specific; say what the image is for; describe what should appear, not what should not (there is no negative field, and Imagen is shut down on the Gemini API); put exact text in quotes and describe its font; use photographic terms for framing; split a complex scene into steps and refine with small follow-up edits; in an edit, describe the features that must stay. `verified: yes`
- **Practice from one tester's 137 prompts at 2K** (The Spinoza Journal, 2026-12-12: 132 worked first time, 5 after a rewrite). `verified: no` (secondary, one tester, results not checked here)
  - Order: output format first (thumbnail, brand board), then subject, setting, camera and light; end with a keep list (face, hair, clothes, background).
  - Name references by number ("the woman in image 1"). Two invented people stayed recognisable across 31 images with one portrait each and a keep-the-face line.
  - Count things and state the total. Use high thinking for text, counts, layouts and JSON; medium for photos.
  - Give every edit a measurable target: a position with height and a body landmark, a size, a hex code, each lighting change listed. All five rewrites swapped a vague phrase for such a target ("left chest" put a logo near the hem; "make it evening" barely changed).
  - A JSON prompt is a template for edit series: keep the fields, change one value. It kept a title's capitals where plain text changed them.
- **Check in the output** (same tester, `verified: no`): text nobody asked for (headlines, taglines, icon labels; end text work with "no other text"); changed letter case; a removal that also took a nearby object; added people too small unless their share of the frame was stated; people moved to a new scene in new clothes unless the clothes were named; a day-to-night edit that stops at dusk.
- **Not confirmed:** the tester quotes Google edit scores of 0.824 for Nano Banana 3 against 0.701 for 2.1 (both with thinking); the docs page read on 2026-12-15 does not show them. `verified: no`

## Midjourney

- **Version:** V9 is the default since 2026-12-09; V8.2 was from 2026-07-24. V9 follows prompts more closely, takes prompts up to four times longer than V8.2 and renders text more reliably. `--thinking` puts more planning into an image. `verified: yes` (docs.midjourney.com, Version)
- **Negatives:** `--no fruit, apple` at the end of the prompt, never "without" or "don't" in the sentence. Each word is read alone, so "--no modern clothing" also reads as "no clothing" and can trip moderation; name the clothing you want instead. `verified: yes` (docs, No)
- **References:** Omni Reference (`--oref`) is V7 only. On V8.x and V9 use the Edit Model, and edits of V9 images run on the V8.2 Edit Model. `verified: yes` (docs, Omni Reference and Version)
- **Character:** strong default aesthetic (colour and mood). Push against it with `--style raw` and low `--stylize` when the brief wants plain. `verified: no`

## Gemini Omni Flash (Google)

- **Model:** `gemini-omni-1.2-flash`, video with native audio, 3 to 15 seconds (10 when unset), 720p by default. It is what Google points to on the Gemini API now that the Veo 3.1 previews are shut down there. `verified: yes` (Gemini API docs, Omni and Video pages)
- **References:** up to 6 images; first and last frame together only up to 10 seconds. Describe the motion exactly ("make it move" gives poor results). `verified: yes`

## Veo 3.1 (Google)

- **Where:** Google Cloud only (`veo-3.1-generate-001`, `veo-3.1-fast-generate-001`); clips of 4, 6 or 8 seconds. The previews on the Gemini API are shut down. `verified: yes` (Google Cloud model page, Gemini API Video page)
- **Prompt elements:** subject, action, scene, camera angle, camera movement, lens and optics, style, temporal elements, audio, cinematic terms. Audio goes in separate sentences, with dialogue attributed to a described character. `verified: yes` (Vertex AI Veo prompt guide, updated 2026-10-21)
- **Negatives:** a negative prompt field exists. List the unwanted things ("wall, frame"), never "no" or "don't". `verified: yes` (same guide, read 2026-10-21)

## Sora 2 (OpenAI)

- **Status:** gone. The Videos API and every `sora-2` model ended on 2026-09-24, with no one-to-one replacement. `verified: yes` (OpenAI deprecations page)

## Others to profile when used

FLUX 3.1 Image and Video (hosted, Black Forest Labs), Seedream 5.0 Pro (ByteDance), Kling, Runway. Not checked this pass.

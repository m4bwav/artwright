# Closed models (verify first)

Thin profiles for hosted image and video models. Most facts here come from secondary sources, so check the vendor's current docs before relying on any of them.

Checked 2026-10-21 · Back to [README.md](README.md)

Shared rules for all hosted models:

- Prompt in natural sentences.
- When editing, say what changes and what stays.
- Never use a living artist's name; most vendors refuse it anyway.

## GPT Image (OpenAI)

- **Model:** `gpt-image-2` is the "latest" GPT Image model, through the Image API (generate and edit) or as a tool in the Responses API. It may need organisation verification. `verified: yes` (developers.openai.com image-generation guide). Reported release 2026-04-21: `verified: no`.
- **Negatives:** no negative field. State positives. `verified: no`
- **Style policy:** refuses "the style of a living artist" (since March 2025) and allows studio styles. Describe traits instead. `verified: no` (press)

## Gemini image (Nano Banana family)

Checked 2026-12-15 against Google's image-generation docs (aistudio.google.com/docs/image-generation; the ai.google.dev page redirects there). R-20261215-1.

- **Models:** Nano Banana 3 `gemini-nano-banana-3` (latest; Google says to use it for new projects), Nano Banana 2.1 `gemini-nano-banana-2.1`, Nano Banana 2 `gemini-3.1-flash-image`, Nano Banana 2 Lite `gemini-3.1-flash-lite-image` (fastest and cheapest, weak with many references and multi-turn edits), Nano Banana Pro `gemini-3-pro-image`, legacy Nano Banana `gemini-2.5-flash-image`. `verified: yes`
- **Settings, not prompt words:** aspect ratio and size are config fields. 1K, 2K and 4K on all; 8K on Nano Banana 3 only; 512 px on 3.1 Flash Image only. Nano Banana 3, 2.1 and 3.1 Flash add 1:4, 4:1, 1:8 and 8:1. `thinking_level` is minimal, medium or high on 3 and 2.1 (default medium), minimal or high on the 3.1 Flash models (default minimal); it cannot be turned off and its tokens are billed. On Nano Banana 3, `temperature` and `top_p` are deprecated in favour of `thinking_level`. `verified: yes`
- **References:** up to 14 images per prompt. Nano Banana 3, 2.1 and 3.1 Flash keep up to 4 characters and 10 objects; Pro keeps 5 at high fidelity; 2.5 Flash takes 3. `verified: yes`
- **Transparency:** Nano Banana 3 only, PNG only (JPEG with transparency is an error). Never write "checkerboard", or a white, black or solid background, into the prompt; say the subject is isolated on a transparent background. Treat alpha under 16 as empty when cropping. `verified: yes`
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

- **Version:** V8.x (V8.1 April 2026; V8.2 reported as the default from 2026-07-24). The official docs refused automated reads. `verified: no`
- **Parameters:** `--no` (negative) is kept in V8.1. `--sref`, moodboards, `--stylize`, `--chaos` and personalisation are reported. `--oref` (omni reference) is reported unsupported on V8.1; use V7 for it. `verified: no`
- **Character:** strong default aesthetic (colour and mood). Push against it with `--style raw` and low `--stylize` when the brief wants plain. `verified: no`

## Veo 3.1 (Google)

- **Prompt elements:** subject, action, scene, camera angle, camera movement, lens and optics, style, temporal elements, audio, cinematic terms. Audio goes in separate sentences, with dialogue attributed to a described character. `verified: yes` (Vertex AI Veo prompt guide, updated 2026-10-21)
- **Negatives:** a negative prompt field exists. List the unwanted things ("wall, frame"), never "no" or "don't". `verified: yes`

## Sora 2 (OpenAI)

- **Status:** the app was reported shut down on 2026-04-26 and the API on 2026-09-24. Do not target it without checking OpenAI's deprecations page. `verified: no`

## Others to profile when used

Seedream 5.0 Pro (ByteDance), Kling, Runway. Not checked this pass.

# Generation model profiles

One short profile per generation model, so the judge picks the fix channel and the prompt form that the target model actually honours.

Checked 2026-12-21 · Back to [SKILL.md](../../SKILL.md)

**Model facts are volatile.** Versions, licences, CFG defaults and reference limits change every few months. Recheck each profile every 60-90 days, and before any claim that decides money or licensing. Each claim group carries `verified: yes` (read on the maker's model card or docs on the date shown) or `verified: no` (secondary source or prior knowledge).

| Profile | Kind | Negatives honoured | Licence (check) |
| --- | --- | --- | --- |
| [z-image-turbo.md](z-image-turbo.md) | image, local (Turbo and base) | Turbo no (guidance 0); base yes | Apache-2.0 |
| [flux2.md](flux2.md) | image, local (dev, klein) | no | dev and klein 9B non-commercial; klein 4B Apache-2.0 |
| [flux3-klein.md](flux3-klein.md) | image, local (distilled, Base), editing | distilled no (CFG 1) | FLUX Kommunity License (terms not read) |
| [qwen-image.md](qwen-image.md) | image, local (original, 2.1, 2.1 Turbo) | original yes (true CFG); 2.1 Turbo no (CFG 1) | original Apache-2.0; 2.1 Qwen Research |
| [minimax-h3.md](minimax-h3.md) | video plus audio, local; H3-Image for stills | in-prompt negation only | MiniMax Community licences: not for use in the USA, UK, EU or South Korea |
| [wan.md](wan.md) | video, local (2.2) | yes (CFG > 1) | Apache-2.0 (2.2) |
| [closed-models.md](closed-models.md) | hosted: GPT Image, Gemini image, Midjourney, Gemini Omni, Veo | varies | terms of service |

Rules that hold across all of them:

- A negative prompt works only where real CFG is above 1. On guidance-distilled or CFG-1 models, rewrite each negative as a positive ("sharp focus throughout", not "no blur").
- Modern models read prose through LLM encoders. Write sentences, front-load the subject, and drop CLIP-era boosters (see the dead magic words in [vocabulary.md](../vocabulary.md)).
- When composition or pose is wrong, the fix is often a control image (depth, pose, canny) or a reference image, not more words.
- A pose picture needs no 3D tool or skeleton editor: generate a stand-in in the pose (one figure in a featureless light grey full-body suit that also covers the face, on plain white) and give an image-edit model the stand-in plus one view of the character, one pose per edit. Give the character as separate views, not a multi-panel sheet. A stand-in made in the character's own style is the easy case; test on a character in another style. `verified: no` (forum method, R-20261214-1)
- When words must carry a pose, place each body part in the frame ("her head in the top right corner, her right foot flat on the grass at bottom right") and say what it touches; name limbs near and far from the camera rather than left and right, which models confuse between the figure's side and the picture's. `verified: no` (one practitioner's iterations on Krea 2, R-20261214-1) <!-- harvestwright: 1yfddj4 https://www.reddit.com/r/StableDiffusion/comments/1yfddj4/use_character_sheet_pose_with_image_edit_models/ tier - 2026-12-14 -->

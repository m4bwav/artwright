# MiniMax H3 (video)

How to brief and fix MiniMax H3, the open-weights video-with-audio model.

Checked 2026-12-21 · Back to [README.md](README.md)

- **Model:**
  - Weights released 2026-08-03: a 33B dense single-stream Omni Transformer, BF16.
  - Output runs 4-15 s at 24 fps, with 32 kHz stereo audio generated in the same pass. The short side is 768 px by default; 2K needs H3-Regenerate-2K, which is not open-sourced.
  - `verified: yes` (HF card MiniMaxAI/MiniMax-H3)
- **Encoder:** H3-Encoder uses Qwen3-VL-32B, hidden states from layer 50. In bf16 it is large (about 51 GB in the Comfy repack; 4-bit and int8 variants exist). `verified: yes` for the encoder; the repack size is `verified: no`.
- **Modes:**
  - FL2VA: text-only, first frame, last frame, or first and last frames.
  - Ref2VA: up to 9 images, 3 video clips and 3 audio clips (each 2-15 s, 15 s in total), 12 files at most.
  - `verified: yes`
- **CFG and negatives:** the released checkpoints are "CFG-distilled", so a negative-prompt field is unlikely to do anything. In-prompt negation is "unusually effective" ("No soft dissolves or fluid morphs", "Do not introduce Chinese text, garbled characters, or misspellings"). `verified: yes` for CFG-distilled (card); the negation advice is `verified: no` (fal guide, 2026-07-31).
- **Prompt form:** up to about 7,000 characters. Write a timed shot list. Give every reference an explicit job ("Image 1: the woman's face and coat only"). Use first and last frames only when the image literally is that frame. Describe transitions as physical events, not effect names. Name what must stay fixed. Direct the sound in its own sentences. `verified: no` (fal guide); the official writing guides ship in the repo (VIDEO_PROMPT_WRITING_GUIDE_base_en.md, _ref_en.md) and should be read before relying on this.
- **Licence:** "MiniMax H3 Community License Agreement". It covers only the "Applicable Territory", worldwide except the European Union, the United Kingdom, the Republic of Korea and the United States of America. "You may not use, reproduce, modify, distribute, or display the MiniMax H3 Works or any of their Outputs or results outside the Applicable Territory." In the excluded places a separate licence from MiniMax is needed. Elsewhere, products above 20 million US dollars a year need written authorisation, and commercial products must display "MiniMax H3". Say this before recommending the model. `verified: yes` (LICENSE file read 2026-12-21; not legal advice)
- **H3-Image (2026-11-03), the still-image sibling:** text-to-image and editing with up to 16 references, about 16 megapixels at every aspect ratio (4096x4096 to 6272x2688), 6 steps with no classifier-free guidance, so no negatives. It uses the H3 text encoder; an optional prompt expander ships apart. Its own licence has the same excluded territories. Picture quality was not judged here. `verified: yes` (HF card and LICENSE of MiniMaxAI/MiniMax-H3-Image)
- **Defaults to steer against:** morphing transitions, drifting faces and sets between shots, garbled signage. Fix these with reference roles and in-prompt negation.

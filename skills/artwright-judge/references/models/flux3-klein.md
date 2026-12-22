# FLUX 3 Image Klein (distilled, Base)

What to prompt and which fix channels work on Black Forest Labs' FLUX 3 open image model.

Checked 2026-12-21 · Back to [README.md](README.md)

- **Models (October 2026):** 5.6B open weights, one model for text-to-image, editing and layout, up to 4K. Distilled: 16 steps, guidance 1. Base: 50 steps with real CFG, for LoRA training and research (the repository says CFG 4, the docs say 3.5). `verified: yes` (docs.bfl.ml FLUX 3 Image Klein; github.com/black-forest-labs/flux-3-image-klein)
- **Prompt upsampler, always:** the model is trained on the captions its 9B upsampler writes, and "a prompt sent as typed gives noticeably weaker results". The API, the reference CLI and the Diffusers pipeline run it for you. In any other workflow, check that it is there. To write the caption yourself, write a full scene caption of about 200 words and switch the upsampler off. `verified: yes` for the rule; the length is one example in the repository.
- **What this means for judging:** read the caption the upsampler wrote before blaming the prompt. A detail nobody asked for may come from the caption, and the fix is then the caption, not the seed. `verified: no` (inference from the above)
- **Negatives:** the distilled model runs at guidance 1, so do not count on a negative prompt. State the positive. `verified: yes` for the guidance, `no` for how Base treats negatives.
- **References:** up to 10 images per edit; the first one sets the output size. `verified: yes`
- **Layout:** bounding boxes place elements, so a wrong position is a box to move, not a sentence to rewrite. `verified: yes` that boxes are supported; how well they hold was not tested.
- **Size:** the fast model with its upsampler is a 52 GB download. The makers list int8 files in ComfyUI for an 8 GB card. `verified: yes` (repository)
- **Licence:** FLUX Kommunity License, behind a click on Hugging Face; the terms could not be read here. The upsampler is Apache-2.0. Read the licence before commercial use. `verified: yes` for the names, `no` for the terms.

---
name: retro-tokyo-illustration
description: Creates or transforms images into a specific bundled art style — retro Tokyo illustration (colored pencil, gouache, watercolor, risograph texture, warm muted palettes, nostalgic Japanese street/everyday-object subject matter) — via Google's Gemini 2.5 Flash Image model. Handles two cases — (1) drawing brand-new artwork from a text description in this style ("draw a dragon over a city in that illustrated style"), and (2) restyling an existing photo, or one specific object within it, into this style ("make my chair look like those illustrations"). Use this skill whenever the user wants art or an image generated/transformed to look like their saved reference style — even if they just say "draw this in my style" or "restyle this photo" without re-describing the style, since it's already bundled. Requires a GEMINI_API_KEY.
---

# Reference Style Art

Generate new artwork, or restyle an existing photo, into a specific bundled illustration style — via Gemini 2.5 Flash Image ("Nano Banana"), a model built for exactly this: taking reference image(s) plus a text instruction and producing a new image that follows it.

The style is fixed and bundled in `assets/` — the user picked these references once and does not need to re-supply them each time. See `assets/README.md` for what's in there and why.

## Setup (check this first)

The script needs a Gemini API key and two Python packages.

1. Check whether `GEMINI_API_KEY` is already set: `echo $GEMINI_API_KEY`
2. If not set: get a free key at https://aistudio.google.com/apikey, then `export GEMINI_API_KEY=your-key-here`
3. Make sure dependencies are installed: `pip install google-genai pillow`

If the key is missing, tell the user how to get one rather than guessing or fabricating a key — the script will also fail loudly with the same instructions if it's absent.

## Which mode?

The script (`scripts/generate_in_style.py`) picks the mode automatically based on whether `--source` is passed:

- **Generate mode** (no `--source`): the user wants brand-new content — "draw a...", "create an image of...", "make some art of..." — in the bundled style.
- **Restyle mode** (`--source` given): the user has an existing photo they want transformed, in whole or in part, into the bundled style.

If it's unclear which one the user means — e.g. no clear subject and no source photo — ask rather than guessing.

## Workflow

1. **Identify what's needed**, beyond the style (which is already bundled and doesn't need to be re-specified):
   - Generate mode: a clear description of what to draw.
   - Restyle mode: the source image path, and whether the whole image should change or just one object/region within it. If they only mention an object in passing ("make my chair look like this"), confirm which object before running.

2. **Write a clear instruction.** This is the most important part of getting a good result, since it's passed straight to the model — the style itself is already baked into the prompt by the script, so the instruction only needs to cover subject/scope:
   - Generate: `"a dragon flying over a neon-lit city at night"` — describe subject, composition, and mood.
   - Whole-image restyle: `"Restyle the entire image, keeping the same subject and composition."`
   - Object-only restyle: `"Restyle only the [object]. Keep everything else in the source image — background, lighting, other objects — exactly as it is."`

   Object-level restyles are the most failure-prone case, since the model has to both identify the object and leave the rest alone. If a first result changes too much (or too little), tighten the instruction — name the object more precisely, add "do not change the background" — rather than switching approaches.

3. **Run the script:**

   Generate mode:
   ```bash
   python scripts/generate_in_style.py \
     --instruction "a dragon flying over a neon-lit city at night" \
     --output /path/to/dragon.png
   ```

   Restyle mode:
   ```bash
   python scripts/generate_in_style.py \
     --source /path/to/photo.jpg \
     --instruction "Restyle only the armchair. Leave everything else unchanged." \
     --output /path/to/photo_styled.png
   ```

   `--output` is optional — it defaults to `<source>_styled.png` in restyle mode, or `./generated.png` in generate mode. `--references` is also optional — only pass it if the user explicitly wants a *different* style set for this one run instead of the bundled default.

4. **Show the result to the user.** Report the output path, and display the image inline if that's easy — don't just say "done."

5. **Iterate on feedback.** If it doesn't look right, the fix is almost always a sharper `--instruction` (more specific subject/scope details, or explicit "don't change X" constraints) rather than retrying blindly. Re-run with the revised instruction.

## Failure modes

- **Missing API key / missing packages**: the script exits with clear setup instructions — relay them to the user.
- **No image returned**: usually a safety-filter block or an ambiguous instruction. The script prints the model's text response — read it, then rephrase the instruction and try again.
- **Wrong object edited, or whole image changed when only one object should have** (restyle mode): tighten the instruction with explicit preserve/don't-change language.
- **Style feels unfocused or inconsistent**: the bundled set spans several different illustrators' takes on the same magazine-cover style, so results can vary run to run. If the user wants something narrower, they can point at a subset of `assets/` via `--references`.

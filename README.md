# retro-tokyo-illustration

A [Claude Skill](https://github.com/chloesyng/retro-tokyo-illustration/blob/main/retro-tokyo-illustration/SKILL.md) that generates new artwork, or restyles an existing photo (or one object in it), into a retro Tokyo illustration style — colored pencil, gouache, watercolor, and risograph textures, warm muted palettes, nostalgic Japanese street/everyday-object subject matter. Powered by Google's Gemini 2.5 Flash Image model.

## What's here

- [`retro-tokyo-illustration/SKILL.md`](retro-tokyo-illustration/SKILL.md) — the skill definition, for use with Claude
- [`retro-tokyo-illustration/scripts/generate_in_style.py`](retro-tokyo-illustration/scripts/generate_in_style.py) — the script that actually calls the Gemini API
- [`retro-tokyo-illustration/assets/`](retro-tokyo-illustration/assets/) — 9 bundled reference images that define the style

## Setup

This skill calls the Gemini API, which is billed separately from any Google/Gemini consumer subscription — you'll need your own API key and billing enabled, even if you already pay for something like Gemini Advanced.

1. **Get an API key** at https://aistudio.google.com/apikey
2. **Enable billing** on that Google account/project — the image-generation model has no free tier (text-only Gemini models do, but not this one). Cost is pay-as-you-go, roughly **$0.04 per generated image**, no subscription.
3. **Install dependencies**:
   ```bash
   pip install google-genai pillow
   ```
4. **Set your key** (add to your shell profile, e.g. `~/.zshrc`, so it's there every session):
   ```bash
   echo 'export GEMINI_API_KEY=your-key-here' >> ~/.zshrc
   source ~/.zshrc
   ```

   Never commit your key or paste it anywhere public — it's meant to stay only in your local shell environment.

## Usage

Generate new artwork from a text description:
```bash
python retro-tokyo-illustration/scripts/generate_in_style.py \
  --instruction "a dragon flying over a neon-lit city at night" \
  --output dragon.png
```

Restyle an existing photo:
```bash
python retro-tokyo-illustration/scripts/generate_in_style.py \
  --source photo.jpg \
  --instruction "Restyle the entire image to match the reference style." \
  --output photo_styled.png
```

See [`SKILL.md`](retro-tokyo-illustration/SKILL.md) for the full workflow, including how to restyle just one object in a photo.

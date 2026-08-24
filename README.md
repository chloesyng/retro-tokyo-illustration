# retro-tokyo-illustration

A Claude Skill that turns a photo (or just one object in a photo) into a retro Tokyo illustration style — colored pencil, gouache, watercolor, riso print textures. Or skip the photo entirely and just describe something to draw. Runs on Gemini 2.5 Flash Image.

## What's in here

- [`retro-tokyo-illustration/SKILL.md`](retro-tokyo-illustration/SKILL.md) — the skill itself
- [`retro-tokyo-illustration/scripts/generate_in_style.py`](retro-tokyo-illustration/scripts/generate_in_style.py) — calls the Gemini API
- [`retro-tokyo-illustration/assets/`](retro-tokyo-illustration/assets/) — the 9 reference images that define the style

## Setup

You'll need your own Gemini API key. Having a Gemini or ChatGPT subscription doesn't cover this — API usage is billed separately.

1. Grab a key at https://aistudio.google.com/apikey
2. Turn on billing for that account/project. Image generation isn't on the free tier (text-only Gemini models are, this one isn't). It's cheap though — about $0.04 per image, no subscription.
3. `pip install google-genai pillow`
4. Set your key somewhere it sticks around:
   ```bash
   echo 'export GEMINI_API_KEY=your-key-here' >> ~/.zshrc
   source ~/.zshrc
   ```
   Don't commit this key anywhere, obviously.

## Usage

Draw something new:
```bash
python retro-tokyo-illustration/scripts/generate_in_style.py \
  --instruction "a dragon flying over a neon-lit city at night" \
  --output dragon.png
```

Restyle a photo:
```bash
python retro-tokyo-illustration/scripts/generate_in_style.py \
  --source photo.jpg \
  --instruction "Restyle the entire image to match the reference style." \
  --output photo_styled.png
```

Restyling just one object, or other edge cases, are covered in [`SKILL.md`](retro-tokyo-illustration/SKILL.md).

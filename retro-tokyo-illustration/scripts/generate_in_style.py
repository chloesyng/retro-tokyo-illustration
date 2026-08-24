#!/usr/bin/env python3
"""Create or transform an image in the bundled reference style, via Gemini 2.5 Flash Image.

Two modes, chosen automatically by whether --source is given:
  - Generate mode (no --source): draw new content from a text description, in the bundled style.
  - Restyle mode (--source given): transform an existing photo (or one object in it) into that style.

By default, the style reference images are the ones bundled in ../assets/ (a curated set of
retro Tokyo illustration art). Pass --references to use a different set instead.
"""

import argparse
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ASSETS_DIR = SCRIPT_DIR.parent / "assets"
DEFAULT_REFERENCE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

STYLE_DESCRIPTION = (
    "retro Tokyo illustration style: mixed-media rendering (colored pencil, gouache, "
    "watercolor, or risograph-print texture), warm and slightly muted color palettes, visible hand-drawn "
    "line work and paper/grain texture, and a nostalgic, quietly charming mood typical of Japanese street "
    "and everyday-object illustration"
)


def default_references() -> list[Path]:
    return sorted(
        p for p in DEFAULT_ASSETS_DIR.iterdir() if p.suffix.lower() in DEFAULT_REFERENCE_EXTENSIONS
    )


def build_prompt(instruction: str, num_references: int, has_source: bool) -> str:
    ref_word = "reference image" if num_references == 1 else f"{num_references} reference images"

    if has_source:
        return (
            f"You will be given a SOURCE image followed by {ref_word}. The references share this style: "
            f"{STYLE_DESCRIPTION}. Apply that style to the source image. {instruction} "
            "Keep the output's resolution and framing close to the source unless told otherwise, "
            "and do not add borders, watermarks, or text unless asked."
        )

    return (
        f"You will be given {ref_word} showing a target visual style: {STYLE_DESCRIPTION}. "
        "Use ONLY their visual style, not their subject matter or composition. Using that style, "
        f"draw the following: {instruction} "
        "Do not add borders, watermarks, or text unless asked."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--references",
        nargs="+",
        help="Style reference image paths. Defaults to every image bundled in ../assets/.",
    )
    parser.add_argument(
        "--instruction",
        required=True,
        help=(
            "In generate mode: what to draw, e.g. 'a dragon flying over a city at sunset'. "
            "In restyle mode: what to change and preserve, e.g. 'Restyle only the armchair to match "
            "the reference style; leave everything else in the source image unchanged.'"
        ),
    )
    parser.add_argument(
        "--source", help="Path to an existing image to transform. Omit this to generate new artwork instead."
    )
    parser.add_argument(
        "--output",
        help=(
            "Output image path. Defaults to '<source stem>_styled.png' next to the source in restyle "
            "mode, or './generated.png' in generate mode."
        ),
    )
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(
            "GEMINI_API_KEY is not set.\n"
            "Get a key at https://aistudio.google.com/apikey then run:\n"
            "  export GEMINI_API_KEY=your-key-here",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        from google import genai
        from google.genai import types
        from PIL import Image
    except ImportError as e:
        print(
            f"Missing dependency: {e}\nInstall with: pip install google-genai pillow",
            file=sys.stderr,
        )
        sys.exit(1)

    reference_paths = [Path(p) for p in args.references] if args.references else default_references()
    if not reference_paths:
        print(f"No reference images found in {DEFAULT_ASSETS_DIR} and none passed via --references.", file=sys.stderr)
        sys.exit(1)
    for p in reference_paths:
        if not p.exists():
            print(f"Reference image not found: {p}", file=sys.stderr)
            sys.exit(1)

    source_path = Path(args.source) if args.source else None
    if source_path and not source_path.exists():
        print(f"Source image not found: {source_path}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        output_path = Path(args.output)
    elif source_path:
        output_path = source_path.with_name(f"{source_path.stem}_styled.png")
    else:
        output_path = Path("generated.png")

    reference_images = [Image.open(p) for p in reference_paths]
    prompt = build_prompt(args.instruction, len(reference_images), has_source=bool(source_path))

    if source_path:
        source_image = Image.open(source_path)
        contents = [prompt, source_image, *reference_images]
    else:
        contents = [prompt, *reference_images]

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=contents,
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
    )

    for part in response.parts:
        if part.inline_data:
            image = part.as_image()
            image.save(output_path)
            print(f"Saved: {output_path}")
            return

    # No image came back — surface whatever text/feedback the model gave instead.
    text = getattr(response, "text", None)
    print(
        "No image was returned by the model.\n"
        f"Response text: {text!r}\n"
        "This usually means the request was blocked by safety filters, or the instruction "
        "was ambiguous. Try rephrasing --instruction to be more specific.",
        file=sys.stderr,
    )
    sys.exit(1)


if __name__ == "__main__":
    main()

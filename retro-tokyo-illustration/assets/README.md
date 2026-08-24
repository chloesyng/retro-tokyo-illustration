# Style references

Nine hand-illustrated retro Tokyo illustration images (colored pencil, gouache, watercolor, and
risograph-print textures, mostly depicting Japanese vending machines and street scenes). These are
loaded by default in `scripts/generate_in_style.py` as the target style for both generation and
restyling — no need to pass `--references` unless you want to override them for a single run.

Two originally-supplied references were left out of this set: a real photograph from a vending-machine
photo book, and a clean vector/digital-painting grid of vending machines. Both are a different medium
from the rest (photography and clean-vector, vs. hand-illustrated) and diluted the style signal.

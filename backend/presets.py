"""
Style presets for GenArt — Phase 2.
Each preset modifies the prompt and optionally adjusts generation settings.
Cyberpunk/neon direction for the first batch.
"""
from dataclasses import dataclass, field


@dataclass
class StylePreset:
    """A reusable style preset."""
    id: str
    name: str
    description: str
    prompt_suffix: str          # appended to user prompt
    negative_suffix: str = ""   # appended to user negative prompt
    steps_override: int | None = None
    cfg_override: float | None = None
    tags: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Preset definitions (cyberpunk/neon phase)
# ---------------------------------------------------------------------------

PRESETS: dict[str, StylePreset] = {}


def _register(preset: StylePreset):
    PRESETS[preset.id] = preset


_register(StylePreset(
    id="cyberpunk_neon",
    name="Cyberpunk Neon",
    description="High-contrast neon lighting, futuristic city vibes, sci-fi mood.",
    prompt_suffix=(
        "cyberpunk cityscape, neon lights, rain-slicked streets, "
        "high contrast, futuristic, sci-fi atmosphere, "
        "vivid neon colors, dark shadows, cinematic lighting"
    ),
    negative_suffix="blurry, low quality, watermark, text, logo",
    steps_override=30,
    cfg_override=8.0,
    tags=["cyberpunk", "neon", "sci-fi", "city"],
))

_register(StylePreset(
    id="synthwave",
    name="Synthwave",
    description="80s retro-futurism, magenta/cyan gradients, grid horizons.",
    prompt_suffix=(
        "synthwave art style, retro 80s aesthetic, magenta and cyan color palette, "
        "grid horizon, chrome and neon, digital landscape, "
        "outrun style, sunset gradient, VHS grain"
    ),
    negative_suffix="modern, realistic, blurry, low quality",
    steps_override=25,
    cfg_override=7.5,
    tags=["synthwave", "retro", "80s", "retro-futurism"],
))

_register(StylePreset(
    id="neon_noir",
    name="Neon Noir",
    description="Moody dark scenes with selective neon glow, rain and reflections.",
    prompt_suffix=(
        "neon noir, dark moody atmosphere, selective neon lighting, "
        "rain reflections, wet asphalt, dramatic shadows, "
        "high contrast, cinematic, blade runner mood"
    ),
    negative_suffix="bright daylight, cheerful, blurry, low quality",
    steps_override=35,
    cfg_override=9.0,
    tags=["noir", "moody", "neon", "rain"],
))

_register(StylePreset(
    id="holographic",
    name="Holographic",
    description="Translucent iridescent surfaces, glitch effects, digital data streams.",
    prompt_suffix=(
        "holographic art, iridescent surfaces, glitch effects, "
        "digital data streams, prismatic colors, sci-fi interface, "
        "translucent layers, futuristic HUD elements"
    ),
    negative_suffix="organic, earthy, muted colors, blurry",
    steps_override=28,
    cfg_override=7.0,
    tags=["holographic", "glitch", "digital", "iridescent"],
))

_register(StylePreset(
    id="electric_dream",
    name="Electric Dream",
    description="Ethereal neon glow, soft focus, dreamlike cyberpunk landscapes.",
    prompt_suffix=(
        "electric dream aesthetic, ethereal neon glow, soft focus, "
        "dreamlike cyberpunk landscape, bioluminescent colors, "
        "atmospheric fog, pastel neon, floating lights"
    ),
    negative_suffix="harsh, dark, gritty, blurry, low quality",
    steps_override=30,
    cfg_override=7.5,
    tags=["dream", "ethereal", "neon", "soft"],
))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def list_presets() -> list[dict]:
    """Return all presets as plain dicts for the API."""
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "prompt_suffix": p.prompt_suffix,
            "negative_suffix": p.negative_suffix,
            "steps_override": p.steps_override,
            "cfg_override": p.cfg_override,
            "tags": p.tags,
        }
        for p in PRESETS.values()
    ]


def get_preset(preset_id: str) -> StylePreset | None:
    return PRESETS.get(preset_id)


def apply_preset(
    preset_id: str | None,
    prompt: str,
    negative_prompt: str,
    steps: int,
    cfg_scale: float,
) -> dict:
    """
    Apply a style preset to the user's inputs.
    Returns dict with keys: prompt, negative_prompt, steps, cfg_scale.
    """
    if not preset_id:
        return {"prompt": prompt, "negative_prompt": negative_prompt, "steps": steps, "cfg_scale": cfg_scale}

    preset = get_preset(preset_id)
    if preset is None:
        return {"prompt": prompt, "negative_prompt": negative_prompt, "steps": steps, "cfg_scale": cfg_scale}

    final_prompt = f"{prompt}, {preset.prompt_suffix}" if prompt else preset.prompt_suffix
    final_neg = f"{negative_prompt}, {preset.negative_suffix}" if negative_prompt else preset.negative_suffix

    final_steps = preset.steps_override if preset.steps_override is not None else steps
    final_cfg = preset.cfg_override if preset.cfg_override is not None else cfg_scale

    return {"prompt": final_prompt, "negative_prompt": final_neg, "steps": final_steps, "cfg_scale": final_cfg}
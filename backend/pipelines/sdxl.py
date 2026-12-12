"""
SDXL pipeline wrapper.
Uses diffusers when available; falls back to a stub so the rest of the
backend can be developed/tested before the heavy ML deps are installed.
"""
import os
import random


class SdxlPipeline:
    """Stable Diffusion XL text-to-image pipeline."""

    def __init__(self):
        self._pipe = None
        self._device = None
        self._load()

    def _load(self):
        try:
            import torch
            from diffusers import AutoPipelineForText2Image

            self._device = "cuda" if torch.cuda.is_available() else "cpu"
            self._pipe = AutoPipelineForText2Image.from_pretrained(
                "stabilityai/sdxl-turbo",
                torch_dtype=torch.float16 if self._device == "cuda" else torch.float32,
                variant="fp16" if self._device == "cuda" else None,
            ).to(self._device)
            print(f"[pipeline] SDXL-Turbo loaded on {self._device}")
        except ImportError:
            print("[pipeline] torch/diffusers not installed — using stub mode")
            self._pipe = None

    def generate(self, prompt, negative_prompt="", width=1024, height=1024,
                 steps=30, cfg_scale=7.5, seed=None):
        if seed is None:
            seed = random.randint(0, 2**31 - 1)

        if self._pipe is not None:
            return self._generate_real(
                prompt, negative_prompt, width, height, steps, cfg_scale, seed
            )
        return self._generate_stub(prompt, width, height, seed)

    def _generate_real(self, prompt, negative_prompt, width, height,
                       steps, cfg_scale, seed):
        import torch
        from diffusers import AutoPipelineForText2Image

        generator = torch.Generator(device=self._device).manual_seed(seed)

        # SDXL-Turbo is a 1-4 step model with guidance_scale=0.0 (ignores CFG)
        # Check if this is SDXL-Turbo by examining the model config
        is_turbo = hasattr(self._pipe, "unet") and hasattr(self._pipe.unet.config, "_class_name")
        
        # For SDXL-Turbo: clamp steps to 4-8 for better quality, use guidance_scale=0.0
        if is_turbo:
            result = self._pipe(
                prompt=[prompt],
                negative_prompt=[negative_prompt] if negative_prompt else None,
                num_inference_steps=min(max(steps, 4), 8),  # Ensure 4-8 steps for turbo
                guidance_scale=0.0,  # SDXL-Turbo ignores CFG, must be 0.0
                width=width,
                height=height,
                generator=generator,
            )
        else:
            # For full SDXL: use user-provided steps and cfg_scale
            result = self._pipe(
                prompt=[prompt],
                negative_prompt=[negative_prompt] if negative_prompt else None,
                num_inference_steps=steps,
                guidance_scale=cfg_scale,
                width=width,
                height=height,
                generator=generator,
            )

        image = result.images[0]
        return image, seed

    def _generate_stub(self, prompt, width, height, seed):
        """Generate a placeholder image so the UI can be tested without ML deps."""
        from PIL import Image, ImageDraw

        rng = random.Random(seed)
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        # Simple gradient background seeded by the seed value
        for y in range(height):
            r = int(40 + 180 * (y / height) * rng.random())
            g = int(40 + 100 * (x := 0) + 100 * rng.random())
            b = int(60 + 150 * (1 - y / height))
            draw.line([(0, y), (width, y)], fill=(r % 256, g % 256, b % 256))

        # Draw prompt text centered
        draw.text((width // 2 - 100, height // 2), prompt[:60], fill=(255, 255, 255))
        draw.text((width // 2 - 100, height // 2 + 20), f"seed: {seed}", fill=(200, 200, 200))

        return img, seed
"""
GenArt Backend - FastAPI server for AI image generation.
Runs locally, talks to Stable Diffusion pipeline.
"""
import io
import os
import time
import uuid
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from presets import list_presets, get_preset, apply_preset
from quality_evaluator import get_evaluator

app = FastAPI(title="GenArt API", version="0.1.0")

# Allow the Tauri webview / browser frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # local app only; tighten later if needed
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "generated_art")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class GenerateRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    width: int = 1024
    height: int = 1024
    steps: int = 30
    cfg_scale: float = 7.5
    seed: int | None = None
    preset_id: str | None = None  # optional style preset


class GenerateResponse(BaseModel):
    image_path: str
    prompt: str
    seed: int
    elapsed_seconds: float
    mode: str  # "real" (diffusers/GPU) or "stub"
    quality_scores: dict | None = None  # Quality evaluation scores


class HealthResponse(BaseModel):
    status: str
    gpu_available: bool
    gpu_name: str | None = None


# ---------------------------------------------------------------------------
# Pipeline (lazy-loaded so the server starts fast)
# ---------------------------------------------------------------------------

_pipeline = None


def get_pipeline():
    """Lazy-load the Stable Diffusion pipeline."""
    global _pipeline
    if _pipeline is None:
        from pipelines.sdxl import SdxlPipeline
        _pipeline = SdxlPipeline()
    return _pipeline


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/health", response_model=HealthResponse)
def health():
    gpu_ok, gpu_name = _check_gpu()
    return HealthResponse(status="ok", gpu_available=gpu_ok, gpu_name=gpu_name)


@app.get("/api/presets")
def presets():
    """List all available style presets."""
    return list_presets()


@app.get("/api/presets/{preset_id}")
def preset_detail(preset_id: str):
    """Get a single preset by ID."""
    preset = get_preset(preset_id)
    if preset is None:
        raise HTTPException(status_code=404, detail=f"Preset not found: {preset_id}")
    return preset


@app.post("/api/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt must not be empty")

    # Apply style preset if selected
    prompt = req.prompt
    negative_prompt = req.negative_prompt
    steps = req.steps
    cfg_scale = req.cfg_scale
    if req.preset_id:
        applied = apply_preset(req.preset_id, prompt, negative_prompt, steps, cfg_scale)
        prompt = applied["prompt"]
        negative_prompt = applied["negative_prompt"]
        steps = applied["steps"]
        cfg_scale = applied["cfg_scale"]

    pipeline = get_pipeline()
    t0 = time.time()

    mode = "real" if getattr(pipeline, "_pipe", None) is not None else "stub"

    try:
        image, seed_used = pipeline.generate(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=req.width,
            height=req.height,
            steps=steps,
            cfg_scale=cfg_scale,
            seed=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")

    elapsed = time.time() - t0

    # Save to generated_art/
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{seed_used}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    image.save(filepath, format="PNG")

    return GenerateResponse(
        image_path=filepath,
        prompt=req.prompt,
        seed=seed_used,
        elapsed_seconds=round(elapsed, 2),
        mode=mode,
    )


@app.get("/api/images")
def list_images():
    """List generated images, newest first."""
    if not os.path.isdir(OUTPUT_DIR):
        return []
    files = [f for f in os.listdir(OUTPUT_DIR) if f.lower().endswith(".png")]
    files.sort(reverse=True)  # timestamped names sort newest-first
    return [
        {"filename": f, "path": os.path.join(OUTPUT_DIR, f)}
        for f in files[:100]
    ]


@app.get("/api/images/{filename}")
def get_image(filename: str):
    # Prevent path traversal
    safe_name = os.path.basename(filename)
    filepath = os.path.join(OUTPUT_DIR, safe_name)
    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(filepath, media_type="image/png")


@app.post("/api/generate_with_refinement", response_model=GenerateResponse)
def generate_with_refinement(req: GenerateRequest):
    """
    Generate an image and automatically refine it until quality thresholds are met
    or time budget (30 seconds) is exhausted.
    """
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt must not be empty")

    # Apply style preset if selected
    prompt = req.prompt
    negative_prompt = req.negative_prompt
    steps = req.steps
    cfg_scale = req.cfg_scale
    if req.preset_id:
        applied = apply_preset(req.preset_id, prompt, negative_prompt, steps, cfg_scale)
        prompt = applied["prompt"]
        negative_prompt = applied["negative_prompt"]
        steps = applied["steps"]
        cfg_scale = applied["cfg_scale"]

    pipeline = get_pipeline()
    t0 = time.time()
    TIME_BUDGET = 30.0  # 30 seconds max for refinement

    mode = "real" if getattr(pipeline, "_pipe", None) is not None else "stub"
    evaluator = get_evaluator()

    # Generate initial image
    try:
        image, seed_used = pipeline.generate(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=req.width,
            height=req.height,
            steps=steps,
            cfg_scale=cfg_scale,
            seed=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")

    # Save to generated_art/
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{seed_used}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    image.save(filepath, format="PNG")

    # Evaluate quality
    scores = evaluator.evaluate(filepath)

    # Refinement loop (if time allows)
    refinement_attempts = 0
    best_filepath = filepath
    best_scores = scores

    while (time.time() - t0) < TIME_BUDGET and not evaluator.meets_thresholds(best_scores):
        refinement_attempts += 1
        weak_metrics = evaluator.get_weak_metrics(best_scores)

        # Refinement strategy: adjust prompt based on weak metrics
        refined_prompt = prompt
        if "composition" in weak_metrics:
            refined_prompt += ", balanced composition, rule of thirds"
        if "color_harmony" in weak_metrics:
            refined_prompt += ", harmonious color palette, complementary colors"
        if "sharpness" in weak_metrics:
            refined_prompt += ", sharp focus, high detail"
        if "detail_consistency" in weak_metrics:
            refined_prompt += ", consistent detail throughout"

        # Try to generate with refined prompt
        try:
            refined_image, new_seed = pipeline.generate(
                prompt=refined_prompt,
                negative_prompt=negative_prompt,
                width=req.width,
                height=req.height,
                steps=steps,
                cfg_scale=cfg_scale,
                seed=None,  # Random seed for variation
            )

            # Save refined version
            refined_filename = f"{timestamp}_{new_seed}_refined{refinement_attempts}.png"
            refined_filepath = os.path.join(OUTPUT_DIR, refined_filename)
            refined_image.save(refined_filepath, format="PNG")

            # Evaluate refined image
            refined_scores = evaluator.evaluate(refined_filepath)

            # Keep the best version
            if refined_scores["overall"] > best_scores["overall"]:
                best_filepath = refined_filepath
                best_scores = refined_scores
                image = refined_image
                seed_used = new_seed

        except Exception as e:
            print(f"Refinement attempt {refinement_attempts} failed: {e}")
            # Continue with best version so far

        # Check time budget
        if (time.time() - t0) >= TIME_BUDGET:
            break

    elapsed = time.time() - t0

    return GenerateResponse(
        image_path=best_filepath,
        prompt=req.prompt,
        seed=seed_used,
        elapsed_seconds=round(elapsed, 2),
        mode=mode,
        quality_scores=best_scores,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _check_gpu() -> tuple[bool, str | None]:
    try:
        import torch
        if torch.cuda.is_available():
            return True, torch.cuda.get_device_name(0)
        return False, None
    except ImportError:
        return False, None


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8321)
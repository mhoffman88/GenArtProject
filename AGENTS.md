# AI-Powered Generative Art Generator - Agent Tracker

## Project Identity
- **Name:** Personal Generative Art Generator
- **Type:** Desktop application with AI-powered image generation
- **Owner:** Matt
- **Status:** Planning / Setup phase
- **Last Updated:** 2026-12-11

## Architecture Overview
| Layer | Technology | Status |
|-------|-----------|--------|
| Desktop Shell | Tauri (Rust) | 🟡 Scaffold created, building |
| Frontend UI | HTML/CSS/JS | ✅ Complete (vanilla JS) |
| AI Backend | Python + FastAPI | ✅ Running on :8321 (stub mode) |
| GPU Inference | PyTorch + CUDA | 🔲 Not installed (stub mode active) |

## Directory Structure
```
GenArtProject/
├── src-tauri/          # Tauri Rust backend (empty)
├── frontend/            # Web UI (empty)
│   └── components/
├── backend/             # Python FastAPI server (empty)
│   ├── models/
│   └── pipelines/
├── generated_art/       # Output directory (empty)
├── models/              # AI model weights (empty)
├── docs/                # Documentation (empty)
├── PROJECT_PLAN.md      # Full project plan
└── AGENTS.md            # This file
```

## Key Open Source Dependencies
| Project | Purpose | Integration Plan |
|---------|---------|-----------------|
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI) | Node-based SD workflow engine | Expose workflows as API endpoints |
| [AUTOMATIC1111 WebUI](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | SD generation with API mode | `--api` flag enables HTTP API |
| [OpenCLIP](https://github.com/mlfoundations/open_clip) | Text-image similarity / style search | Find similar art by description |
| [ControlNet](https://github.com/ControlNet/ControlNet) | Pose/depth/edge conditioning | Precise composition control |
| [SDXL-Turbo](https://huggingface.co/stabilityai/sdxl-turbo) | Fast 1-4 step generation | Real-time-ish generation |
| [Tauri](https://tauri.app) | Desktop app framework | Native window + webview |
| [FastAPI](https://fastapi.tiangolo.com) | Python API server | Async AI backend |
| [Pillow](https://python-pillow.org) | Image manipulation | Post-processing |
| [OpenCV](https://opencv.org) | Filters, edge detection | Style algorithms |

## Phase Roadmap

### Phase 1: Foundation ✅ Complete
- [x] Set up Python FastAPI backend with basic health endpoint
- [x] Basic UI: prompt input, generate button, image display
- [x] Save generated images to `generated_art/`
- [x] Initialize Tauri project (Tauri v2.13.0, builds successfully)
- [x] Integrate SD via A1111 API mode or diffusers (SDXL-Turbo working, real GPU mode)

### Phase 2: Style & Variation ✅ Partial
- [x] Style presets (5 presets: cyberpunk_neon, synthwave, neon_noir, holographic, electric_dream)
- [x] Seed tracking for reproducibility
- [x] Automatic quality refinement loop (composition, color harmony, sharpness, detail consistency)
- [ ] Image-to-image generation
- [ ] CLIP-based art search (find similar pieces)

### Phase 3: Advanced Techniques 🔲
- [ ] ControlNet integration (pose, depth, edge)
- [ ] ComfyUI workflow integration
- [ ] Multi-step pipelines (generate → upscale → post-process)
- [ ] Parameter randomization for exploration

### Phase 4: Creative Expansion 🔲
- [ ] Audio-reactive generation
- [ ] Data-driven art (weather, news, social feeds)
- [ ] Animation/GIF export
- [ ] Batch generation with parameter sweeps

## Design Decisions Log
| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-12-11 | Tauri + Python backend | Lightweight, fast, modern; Python for AI ecosystem |
| 2026-12-11 | Local GPU inference | User has local GPU; avoids API costs, full control |
| 2026-12-11 | Desktop app format | User preference for standalone application |

## Open Questions
- [ ] Frontend: vanilla JS vs Svelte vs React?
- [ ] SD integration: ComfyUI API vs A1111 API vs direct diffusers?
- [ ] Model management: auto-download vs manual?
- [ ] Gallery storage: file-based vs database?
- [ ] Export formats: PNG, JPEG, WebP, GIF, MP4?

## Blockers & Notes
- None yet — early planning phase

## Session Log
| Date | Actions |
|------|---------|
| 2026-12-12 | Implemented iterative quality refinement loop (Phase 2). Created quality_evaluator.py with 4 metrics (composition, color_harmony, sharpness, detail_consistency). Added /api/generate_with_refinement endpoint with 30s time budget; evaluates image and appends artistic keywords for weak metrics. Frontend displays quality score bars with pass/fail thresholds. Tested: returns quality_scores in 8.63s @ 512x512. Commit 721abba pushed to main. |

## Session Log
| Date | Actions |
|------|---------|
| 2026-12-11 | Initial project setup: directory structure, PROJECT_PLAN.md, AGENTS.md created. Architecture decided: Tauri + Python/FastAPI backend, local GPU, SD-based generation. |
| 2026-12-12 | Tauri v2 build fixed by removing capabilities directory (JSON parse error resolved). SDXL-Turbo integration complete with real GPU mode on RTX 3090. Phase 1 foundation complete. |
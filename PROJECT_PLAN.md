# AI-Powered Generative Art Generator

## Project Overview
A personal desktop generative art generator using Tauri + Python backend, leveraging local GPU for AI model inference.

## Architecture
- **Desktop Shell:** Tauri (Rust) — lightweight native window
- **Frontend:** HTML/CSS/JS — controls, canvas preview, gallery browser
- **AI Backend:** Python + FastAPI — Stable Diffusion, CLIP, post-processing
- **GPU Inference:** PyTorch + CUDA (local)

## Key Open Source Dependencies

### AI Models & Inference
| Project | Purpose | Notes |
|---------|---------|-------|
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI) | Node-based SD workflow engine | Expose workflows as API endpoints |
| [AUTOMATIC1111 WebUI](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | SD generation with API mode | `--api` flag enables HTTP API |
| [OpenCLIP](https://github.com/mlfoundations/open_clip) | Text-image similarity / style search | Find similar art by description |
| [ControlNet](https://github.com/ControlNet/ControlNet) | Pose/depth/edge conditioning | Precise composition control |
| [SD-Next](https://github.com/madebyollin/sdxl-vae-fp16-fix) / SDXL-Turbo | Fast 1-4 step generation | Real-time-ish generation |

### Desktop & Frontend
| Project | Purpose |
|---------|---------|
| [Tauri](https://tauri.app) | Desktop app framework (Rust + webview) |
| [Svelte](https://svelte.dev) or vanilla JS | Frontend UI framework |
| [Tailwind CSS](https://tailwindcss.com) | Utility-first styling |

### Python Backend
| Project | Purpose |
|---------|---------|
| [FastAPI](https://fastapi.tiangolo.com) | Async Python API server |
| [PyTorch](https://pytorch.org) | Deep learning framework |
| [Pillow](https://python-pillow.org) | Image manipulation |
| [OpenCV](https://opencv.org) | Filters, edge detection, style algorithms |
| [NumPy](https://numpy.org) | Array operations |
| [uv](https://github.com/astral-sh/uv) | Fast Python package manager |

## Project Structure
```
GenArtProject/
├── src-tauri/              # Tauri (Rust) backend
│   ├── src/main.rs
│   ├── Cargo.toml
│   └── tauri.conf.json
├── frontend/               # Web UI (Tauri frontend)
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   └── components/
├── backend/                # Python AI server
│   ├── main.py             # FastAPI app
│   ├── models/
│   │   ├── stable_diffusion.py
│   │   ├── clip_search.py
│   │   └── post_process.py
│   ├── pipelines/          # Pre-built generation workflows
│   ├── requirements.txt
│   └── config.py
├── generated_art/          # Output directory
├── models/                 # Downloaded AI model weights
└── docs/
```

## Generation Approaches (Phase by Phase)

### Phase 1: Basic Text-to-Image
- Prompt-based generation with SDXL-Turbo
- Simple controls: prompt, negative prompt, seed, steps
- Save generated images to gallery

### Phase 2: Style & Variation
- Image-to-image generation
- Style presets (cyberpunk, watercolor, pixel art, etc.)
- Seed tracking for reproducibility
- CLIP-based art search (find similar generated pieces)

### Phase 3: Advanced Generative Techniques
- ControlNet integration (pose, depth, edge, segmentation)
- Custom workflows via ComfyUI integration
- Multi-step pipelines (generate → upscale → post-process)
- Parameter randomization for exploration

### Phase 4: Creative Expansion
- Audio-reactive generation (generate from music)
- Data-driven art (weather, news, social feeds)
- Animation/GIF export
- Batch generation with parameter sweeps

## Key Design Decisions
- [ ] Frontend framework: vanilla JS vs Svelte vs React?
- [ ] SD integration: ComfyUI API vs A1111 API vs direct diffusers?
- [ ] Model management: auto-download vs manual?
- [ ] Gallery: file-based vs database-backed?
- [ ] Export formats: PNG, JPEG, WebP, GIF, MP4?

## Next Steps
1. Set up Tauri project scaffold
2. Set up Python FastAPI backend
3. Integrate Stable Diffusion (start with A1111 API mode)
4. Build basic UI with prompt input and image display
5. Add generation controls and gallery

## Resources & Inspiration
- [r/generative](https://reddit.com/r/generative) — Generative art community
- [Artbreeder](https://www.artbreeder.com) — AI art mixing platform
- [ComfyUI Examples](https://comfyanonymous.github.io/ComfyUI_examples/) — Workflow examples
- [Prompt Art Book](https://promptartbook.com) — Prompt inspiration
- [OpenArt.ai](https://openart.ai) — Community gallery for reference
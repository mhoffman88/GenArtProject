# Generative Art Generator — Progress Tracker

## ✅ Completed
| Date | Item |
|------|------|
| 2026-12-11 | Project scaffold: `src-tauri/`, `frontend/`, `backend/`, `generated_art/`, `models/`, `docs/` |
| 2026-12-11 | `PROJECT_PLAN.md` + `AGENTS.md` tracker created |
| 2026-12-11 | Tauri v2.13.0 built successfully (MSI + NSIS bundles) |
| 2026-12-11 | FastAPI backend: health/generate/list endpoints working (stub mode) |
| 2026-12-11 | Frontend UI: prompt input, controls, image display (vanilla JS) |
| 2026-12-11 | Git repo initialized, `.gitignore` created |
| 2026-12-11 | GitHub CLI installed, authenticated as **mhoffman88** |
| 2026-12-11 | GitHub repo created: `mhoffman88/GenArtProject` (public) |
| 2026-12-11 | Style presets backend: `backend/presets.py` (5 cyberpunk/neon presets) |
| 2026-12-11 | `/api/presets` endpoint wired into FastAPI |
| 2026-12-11 | Committed: `Phase 2: Style presets (cyberpunk/neon), preset selection API` |
| 2026-12-11 | Pushed to GitHub main branch |

## 🔜 Next Steps (v0.3.0 — Phase 2 continuation)
1. **Image-to-image generation** — upload/reference image → img2img pipeline
2. **CLIP-based art search** — find similar pieces by text description
3. **Tauri shell integration** — package frontend + backend into single MSI/NSIS

## ✅ v0.2.0 Released (2026-12-11)
- Commit `6015e55`: seed tracking, presets UI, mode field, real GPU inference
- GitHub Release: https://github.com/mhoffman88/GenArtProject/releases/tag/v0.2.0
- Real SDXL-Turbo on RTX 3090 confirmed: 512² in 1.8s, 1024² in 6.6s
- Frontend shows `[Real GPU]` + elapsed time; API returns `mode` field
- ML env: `C:\venv` (torch 2.5.1+cu121, transformers 4.46.3, diffusers 0.31.0)
- Backend launch: `C:\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8321`

## 📋 Phase Roadmap
- [x] Phase 1: Foundation (Tauri, FastAPI, UI scaffold, Git)
- [ ] Phase 2: Style & Variation (presets ✅, img2img, seed tracking, CLIP search)
- [ ] Phase 3: Advanced Techniques (ControlNet, ComfyUI, pipelines)
- [ ] Phase 4: Creative Expansion (audio-reactive, animation, batch)

| 2026-12-11 | PyTorch 2.5.1+cu121 installed, CUDA confirmed working on RTX 3090 |
| 2026-12-11 | ML environment: `C:\venv` with transformers 4.46.3, diffusers 0.31.0, torch 2.5.1+cu121, tokenizers 0.20.3, accelerate 0.34.2 |
| 2026-12-11 | Seed tracking UI: random/copy/reuse buttons, history list, seed display |
| 2026-12-11 | Style presets frontend: dropdown, color swatches, Ctrl+Enter shortcut |
| 2026-12-11 | `backend/pipelines/sdxl.py` bugfix: `guidancescale` → `guidance_scale` |
| 2026-12-12 | **Preset dropdown UI fixed**: added `<select id="preset-select">` to index.html, wired loadPresets() to fetch /api/presets, sends preset_id in generation request |
| 2026-12-12 | Committed and pushed to GitHub: `5c7d4ac` (preset dropdown fix) |

## 🔧 Environment Notes
- `gh` CLI: full path `C:\Program Files\GitHub CLI\gh.exe`
- `git`: full path `C:\Program Files\Git\cmd\git.exe`
- npm: use `npm.cmd` (execution policy blocks `npm`)
- Cargo HTTP multiplexing disabled: `C:\Users\Matt\.cargo\config.toml`
- Python 3.11.9, Node v24.21.0, npm 11.19.0
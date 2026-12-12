## What's New
- **Real SDXL-Turbo GPU inference** — actual diffusers pipeline on RTX 3090, not stub
- **Seed tracking** — reproducible generations, seed controls in UI
- **Style presets UI** — 5 cyberpunk/neon presets, dropdown selector, Ctrl+Enter shortcut
- **Pipeline mode indicator** — frontend shows `[Real GPU]` vs `[Stub]` + elapsed time
- **ML environment** — torch 2.5.1+cu121, transformers 4.46.3, diffusers 0.31.0 in C:\venv

## Performance
- 512×512: ~1.8s
- 1024×1024: ~6.6s

## Setup
Requires `C:\venv` with ML packages. Launch backend with:
```
C:\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8321
```
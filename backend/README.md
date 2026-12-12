# GenArt Backend

FastAPI server for AI-powered image generation.

## Run

```powershell
cd backend
pip install -r requirements.txt
python main.py
```

Server starts at `http://127.0.0.1:8321`

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check + GPU status |
| POST | `/api/generate` | Generate image from prompt |
| GET | `/api/images` | List generated images |
| GET | `/api/images/{filename}` | Serve a generated image |

## Generate request body

```json
{
  "prompt": "a cyberpunk city at night",
  "negative_prompt": "blurry, low quality",
  "width": 1024,
  "height": 1024,
  "steps": 30,
  "cfg_scale": 7.5,
  "seed": null
}
```
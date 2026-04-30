# Hugging Face Space + API App

This project gives you a ready full-stack app:
- FastAPI backend (`backend/main.py`)
- HTML/CSS/JS frontend (`frontend/`)
- Model selector (DeepSeek, Qwen, GPT3-like, Kimi-like)
- API call to Hugging Face Inference API

## Step-by-step (your requested flow)

1. **Create a Hugging Face account**
   - Sign up at [https://huggingface.co/join](https://huggingface.co/join)

2. **Select a model**
   - Open [https://huggingface.co/models](https://huggingface.co/models)
   - Pick any model that supports text generation via Inference API

3. **Create one Space**
   - Go to [https://huggingface.co/new-space](https://huggingface.co/new-space)
   - Choose **SDK: Docker** (recommended for this repo)
   - Name your Space

4. **Deploy selected model in your Space**
   - Push this project files to your Space repo
   - Model can be changed in UI (model override input) or in backend mapping

5. **Get API key**
   - Create token at [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
   - In Space settings, add secret:
     - Key: `HF_API_KEY`
     - Value: your token

6. **Build frontend and backend app with your model**
   - Already done in this repo:
     - Backend route: `POST /api/generate`
     - Frontend button calls this route and shows response

7. **Start using your app**
   - Open your Space URL
   - Select model, enter prompt, click **Generate response**

---

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set:
```
HF_API_KEY=hf_...
```

Run:
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 7860 --reload
```

Open:
`http://127.0.0.1:7860`

---

## Notes

- Some listed models (for example certain Kimi/GPT3 variants) may not be available on Hugging Face Inference API in your plan/region.
- If a model fails, use **Model ID override** with another supported model.

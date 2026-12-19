# OCR

A web app for running OCR against documents and images through a choice of
backends — Tesseract, Docling, and a handful of vision-language models served
over the vLLM OpenAI-compatible API. Pick a model and an output format
(markdown, plaintext, searchable PDF, or docx), upload files, and download the
results.

## Architecture

Three containers, orchestrated with `docker compose`:

- **web** — FastAPI frontend. Uploads, job tracking, downloads, health-checks
  the configured model endpoints and hides the ones that don't respond.
- **worker** — Celery worker. Runs Tesseract locally, calls remote vLLM
  endpoints for the VLM-based OCR models, and calls a
  [Docling Serve](https://github.com/docling-project/docling-serve) instance
  for Docling / Docling-VLM pipelines.
- **redis** — broker for Celery and session/job state.

Model endpoints are not bundled — you point the app at vLLM and Docling Serve
instances you run yourself.

## Supported models

| Key in `OCR_MODELS`   | What it is                                            |
| --------------------- | ----------------------------------------------------- |
| `Tesseract`           | Local Tesseract (always available; no endpoint)       |
| `LightOnOCR-2-1B`     | LightOn's 2.1B native OCR model on vLLM               |
| `GLM-OCR`             | ZAI's GLM-OCR on vLLM                                 |
| `OlmOCR2`             | AllenAI's olmOCR 2 (7B) native OCR model on vLLM      |
| `Chandra`             | Datalab's Chandra (5B) OCR; emits HTML, converted to markdown |
| `dots-ocr`            | rednote dots.ocr (2B); emits HTML, converted to markdown |
| `Nanonets-OCR2`       | Nanonets-OCR2 (3B); markdown + HTML tables, converted to markdown |
| `Glimmer-1.5-30B`     | Glimmer 1.5 30B via LiteLLM vision-pool (general VLM, reasoning off, LaTeX-math OCR prompt; 2026-12-19) |
| `Mistral5-Nano`       | Mistral5-nano via LiteLLM chat-big (general VLM; its reasoning cannot be switched off, so it is slower; 2026-12-19) |
| `Qwen4-35B`           | Legacy: Qwen4 35B A3B via LiteLLM `qwen4-35b-xeon`, the old xeon llama.cpp server (Pascal GPU, markedly slower) |
| `Qwen4-35B-Think`     | Legacy: the same xeon Qwen4 with low thinking and the LaTeX-math prompt (about 50 s/page). A page that runs out of tokens or comes back empty is retried once with thinking off |
| `Qwen38-Next-Flash`   | Legacy: Qwen3.8-Next-Flash via LiteLLM `qwen3.8-next-llamacpp` on the same xeon server (thinking off) |
| `Inkling-2-Mini`      | Inkling 2 Mini via LiteLLM chat-dense (own tuned prompt, reasoning off) |
| `Docling`             | Docling Serve, standard (layout-based) pipeline       |
| `Docling-VLM`         | Docling Serve, VLM pipeline (calls vision-pool, now Glimmer) |

Each VLM key above except `Qwen4-35B-Think` also has an `-FS` variant (e.g. `Glimmer-1.5-30B-FS`) that strips running
headers/footers with Docling layout detection. Qwen35-9B, Qwen35-122B and the Gemma4 models
(12B, 26B, 31B, E4B) are still defined in the worker for reference but are no longer offered (2026-12-05);
likewise DeepSeek-OCR, whose backend was removed from the gateway (2026-12-18).

PDF pages that already carry a text layer and no images are taken from that text layer
directly; the selected model only reads scanned pages and pages with images.

Any model whose `/health` check fails at app startup is hidden from the UI, so
you only need to list the models you actually run.

## Quick start

1. Copy the example env file and edit it:

   ```bash
   cp .env.example .env
   ```

   Set `OCR_MODELS` to the endpoints you have, and `DOCLING_VLM_URL` if you
   plan to use the `Docling-VLM` pipeline.

2. Bring the stack up:

   ```bash
   docker compose up -d --build
   ```

3. Visit `http://localhost:8500` (or whatever `APP_PORT` you set).

## Configuration

See [`.env.example`](./.env.example) for the full list. The important ones:

- `APP_PORT` — host port for the web UI.
- `OCR_MODELS` — `DisplayName=BASE_URL;DisplayName=BASE_URL;...`
- `DOCLING_VLM_URL` — full `/chat/completions` URL of the VLM backend that
  Docling should call when the `Docling-VLM` pipeline is selected.
- `DOCLING_VLM_MODEL` — model name string passed to that backend.

## Output formats

- **Markdown** — plain `.md`. Images extracted by Docling are embedded as
  base64 data URIs.
- **Plaintext** — `.txt`, one page per form-feed boundary.
- **Searchable PDF** — the original PDF with an OCR text layer added.
- **DOCX** — Pandoc converts the markdown (including LaTeX-style tables and
  embedded images) into a real Word document.

## Running model backends

This repo doesn't include vLLM or Docling Serve — run them wherever you like.
Minimal examples:

```bash
# vLLM with LightOnOCR
docker run --gpus all -p 8000:8000 \
  vllm/vllm-openai:latest \
  --model switzerchees/LightOnOCR-2-1B-NVFP4

# Docling Serve
docker run --gpus all -p 5001:5001 \
  ghcr.io/docling-project/docling-serve-cu130:main
```

Then add them to `OCR_MODELS` in `.env`.

## License

[MIT](./LICENSE).

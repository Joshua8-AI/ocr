from pydantic_settings import BaseSettings

# Tesseract runs locally in the worker, no vLLM endpoint needed
LOCAL_MODELS = {"Tesseract": "local", "Tesseract-FS": "local"}

DISPLAY_NAMES = {
    "Tesseract": "Tesseract",
    "Tesseract-FS": "Tesseract (no headers/footers)",
    "Docling": "Docling",
    "Docling-VLM": "Docling+Glimmer",
    "LightOnOCR-2-1B": "LightOnOCR",
    "GLM-OCR": "GLM-OCR",
    "OlmOCR2": "OlmOCR2",
    "Qwen35-9B": "Qwen3.5-9B",
    "Qwen35-9B-FS": "Qwen3.5-9B (no headers/footers)",
    "Qwen35-122B": "Qwen3.5-122B",
    "Qwen35-122B-FS": "Qwen3.5-122B (no headers/footers)",
    "Glimmer-1.5-30B": "Glimmer-1.5-30B",
    "Glimmer-1.5-30B-FS": "Glimmer-1.5-30B (no headers/footers)",
    "Mistral5-Nano": "Mistral5-Nano",
    "Mistral5-Nano-FS": "Mistral5-Nano (no headers/footers)",
    "Qwen4-35B": "Qwen4-35B (legacy, slow)",
    "Qwen4-35B-FS": "Qwen4-35B (legacy, slow, no headers/footers)",
    "Qwen4-35B-Think": "Qwen4-35B Think (legacy, very slow)",
    "Qwen38-Next-Flash": "Qwen3.8-Next-Flash (legacy, slow)",
    "Qwen38-Next-Flash-FS": "Qwen3.8-Next-Flash (legacy, slow, no headers/footers)",
    "Inkling-2-Mini": "Inkling 2 Mini",
    "Inkling-2-Mini-FS": "Inkling 2 Mini (no headers/footers)",
    "Gemma4-12B": "Gemma4-12B",
    "Gemma4-26B": "Gemma4-26B",
    "Gemma4-31B": "Gemma4-31B",
    "Gemma4-E4B": "Gemma4-E4B",
    "Chandra": "Chandra",
    "DeepSeek-OCR": "DeepSeek-OCR",
    "dots-ocr": "dots.ocr",
    "Nanonets-OCR2": "Nanonets-OCR2",
    "PaddleOCR-VL": "PaddleOCR-VL-1.8",
    "OvisOCR2": "OvisOCR2",
}


# Approximate model size in billions of parameters, used to order the model
# picker from fast/small to accurate/large (matches the "fast → accurate" scale
# under the selector). Tesseract/Docling have no LLM params; ties are nudged with
# decimals so the faster/lighter option sits left of its heavier sibling.
MODEL_PARAMS = {
    "Tesseract": 0,
    "Tesseract-FS": 0.1,
    "Docling": 0.5,
    "OvisOCR2": 0.8,
    "PaddleOCR-VL": 0.9,
    "GLM-OCR": 1,
    "LightOnOCR-2-1B": 1.5,
    "dots-ocr": 2,
    "DeepSeek-OCR": 3,
    "Nanonets-OCR2": 3.1,
    "Gemma4-E4B": 4,
    "Chandra": 5,
    "OlmOCR2": 7,
    "Qwen35-9B": 9,
    "Qwen35-9B-FS": 9.1,
    "Gemma4-12B": 12,
    "Gemma4-26B": 26,
    "Gemma4-31B": 31,
    "Glimmer-1.5-30B": 30,
    "Glimmer-1.5-30B-FS": 30.1,
    "Docling-VLM": 30.5,  # Docling + Glimmer (vision-pool)
    "Inkling-2-Mini": 32,
    "Inkling-2-Mini-FS": 32.1,
    "Qwen4-35B": 35,
    "Qwen4-35B-FS": 35.1,
    "Qwen4-35B-Think": 35.2,
    # Size not published by the gateway; placed after the ~30B models.
    "Mistral5-Nano": 40,
    "Mistral5-Nano-FS": 40.1,
    "Qwen38-Next-Flash": 120,
    "Qwen38-Next-Flash-FS": 120.1,
    "Qwen35-122B": 122,
    "Qwen35-122B-FS": 122.1,
}


def _parse_models(raw: str) -> dict[str, str]:
    """Parse OCR_MODELS env var: 'DisplayName=http://host:port/v1;Other=http://...'"""
    models = {}
    for entry in raw.split(";"):
        entry = entry.strip()
        if "=" not in entry:
            continue
        name, url = entry.split("=", 1)
        models[name.strip()] = url.strip()
    return models


class Settings(BaseSettings):
    redis_url: str = "redis://redis:6379/0"
    vllm_url: str = "http://vllm:8000/v1"
    app_base_url: str = "http://localhost:8200"
    data_dir: str = "/data"
    max_files_per_request: int = 20
    ocr_models: str = ""

    @property
    def available_models(self) -> dict[str, str]:
        """Returns dict of model display name -> vLLM base URL (or 'local')."""
        models = dict(LOCAL_MODELS)
        if self.ocr_models:
            models.update(_parse_models(self.ocr_models))
        else:
            models["LightOnOCR-2-1B"] = self.vllm_url
        return models


settings = Settings()

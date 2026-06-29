#!/usr/bin/env python3
# =========================================================
# OmniVoice TTS Server
# Dijalankan oleh start.sh sebagai model server
# Menerima request dari worker.py dan generate audio
# =========================================================

import os
import base64
import logging
import soundfile as sf
import torch
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import uvicorn

# =========================================================
# CONFIG
# =========================================================

MODEL_NAME    = "k2-fsa/OmniVoice"
REF_AUDIO     = os.environ.get("REF_AUDIO", "/workspace/voice/reference.wav")
REF_TEXT_PATH = os.environ.get("REF_TEXT", "/workspace/voice/audio-text.txt")
OUTPUT_DIR    = "/workspace/output"
NUM_STEP      = 16
GUIDANCE_SCALE= 1.5
PORT          = 18000

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================================================
# LOGGING
# =========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler("/var/log/omnivoice/server.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# =========================================================
# LOAD REF TEXT
# =========================================================

def load_ref_text():
    if not os.path.exists(REF_TEXT_PATH):
        raise Exception(f"Reference text not found: {REF_TEXT_PATH}")
    with open(REF_TEXT_PATH, "r", encoding="utf-8") as f:
        return f.read().strip()

# =========================================================
# LOAD MODEL
# =========================================================

log.info("Loading OmniVoice model...")
from omnivoice import OmniVoice
model    = OmniVoice.from_pretrained(MODEL_NAME)
model    = model.to("cuda" if torch.cuda.is_available() else "cpu")
ref_text = load_ref_text()
log.info("Model loaded!")  # <-- ini yang ditangkap worker.py on_load

# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI()

class TTSItem(BaseModel):
    id: str
    text: str

class TTSRequest(BaseModel):
    action: str = "tts"
    items: List[TTSItem] = []

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/tts")
def tts(req: TTSRequest):
    generated = []
    failed    = []

    if req.action != "tts":
        return {"error": f"Unknown action: {req.action}"}

    for item in req.items:
        try:
            audio_list = model.generate(
                text=item.text,
                ref_audio=REF_AUDIO,
                ref_text=ref_text,
                num_step=NUM_STEP,
                guidance_scale=GUIDANCE_SCALE,
            )

            filename = item.id + ".wav"
            filepath = os.path.join(OUTPUT_DIR, filename)
            sf.write(filepath, audio_list[0], 24000)

            with open(filepath, "rb") as f:
                audio_b64 = base64.b64encode(f.read()).decode("utf-8")

            generated.append({
                "filename": filename,
                "audio_b64": audio_b64
            })

        except Exception as e:
            log.error(f"Error on {item.id}: {e}")
            failed.append(item.id)

    return {"generated": generated, "failed": failed}

# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="info")

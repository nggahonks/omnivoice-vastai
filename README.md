# OmniVoice TTS — Vast.ai Serverless

PyWorker untuk menjalankan OmniVoice TTS di Vast.ai Serverless.

## Struktur File

```
├── worker.py         # PyWorker — dijalankan Vast.ai Serverless
├── server.py         # FastAPI server — generate audio dengan OmniVoice
├── start.sh          # Start script — install dependencies dan jalankan server
├── requirements.txt  # Python dependencies
└── README.md
```

## Setup di Vast.ai

### 1. Konfigurasi Template

Di Vast.ai Template, set environment variable:
```
PYWORKER_REPO = https://github.com/USERNAME/omnivoice-vastai
REF_AUDIO     = /workspace/voice/reference.wav
REF_TEXT      = /workspace/voice/audio-text.txt
```

On-start Script:
```bash
git clone $PYWORKER_REPO /workspace/pyworker
cp /workspace/pyworker/server.py /workspace/server.py
bash /workspace/pyworker/start.sh
```

### 2. Upload Reference Files

Setelah instance running, upload via SCP:
```bash
scp -P PORT reference.wav root@IP:/workspace/voice/
scp -P PORT audio-text.txt root@IP:/workspace/voice/
```

### 3. Format Request

```json
{
  "action": "tts",
  "items": [
    {"id": "item_001", "text": "Teks yang akan di-TTS"}
  ]
}
```

### 4. Format Response

```json
{
  "generated": [
    {"filename": "item_001.wav", "audio_b64": "...base64..."}
  ],
  "failed": []
}
```

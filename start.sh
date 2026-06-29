#!/bin/bash
# =========================================================
# OmniVoice Start Script untuk Vast.ai Serverless
# Dijalankan otomatis saat instance start
# =========================================================

set -e

echo "=========================================="
echo " OmniVoice TTS Server — Starting"
echo "=========================================="

# =========================================================
# BUAT DIREKTORI
# =========================================================

mkdir -p /var/log/omnivoice
mkdir -p /workspace/voice
mkdir -p /workspace/output

# =========================================================
# CEK REFERENCE FILES
# =========================================================

if [ ! -f "/workspace/voice/reference.wav" ]; then
    echo "[WARNING] reference.wav tidak ditemukan di /workspace/voice/"
    echo "[WARNING] Upload dulu: scp reference.wav root@IP:/workspace/voice/"
fi

if [ ! -f "/workspace/voice/audio-text.txt" ]; then
    echo "[WARNING] audio-text.txt tidak ditemukan di /workspace/voice/"
fi

# =========================================================
# INSTALL DEPENDENCIES (jika belum)
# =========================================================

echo ""
echo "[1/3] Mengecek dependencies..."

pip install --quiet \
    torch \
    torchaudio \
    soundfile \
    fastapi \
    "uvicorn[standard]" \
    python-multipart \
    pydantic \
    vastai

echo "  Dependencies siap."

# =========================================================
# INSTALL OMNIVOICE (jika belum)
# =========================================================

echo ""
echo "[2/3] Mengecek OmniVoice..."

if ! python3 -c "import omnivoice" 2>/dev/null; then
    echo "  Installing OmniVoice..."
    pip install --quiet git+https://github.com/k2-fsa/OmniVoice.git
    echo "  OmniVoice terinstall."
else
    echo "  OmniVoice sudah terinstall."
fi

# =========================================================
# JALANKAN SERVER
# =========================================================

echo ""
echo "[3/3] Menjalankan OmniVoice server..."
echo "  Log: /var/log/omnivoice/server.log"
echo ""

# Jalankan server.py (model server)
python3 /workspace/server.py >> /var/log/omnivoice/server.log 2>&1 &

echo "  Server berjalan di port 18000"
echo ""
echo "=========================================="
echo " Start script selesai"
echo "=========================================="

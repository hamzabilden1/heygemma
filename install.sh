#!/bin/bash
set -e
echo "=== Hey Gemma Kurulum Scripti ==="

# Sistem bağımlılıkları
sudo apt-get update -qq
sudo apt-get install -y ffmpeg portaudio19-dev libnotify-bin python3-venv python3-dev libxcb-cursor0

# Ollama kurulumu
if ! command -v ollama &> /dev/null; then
    echo "Ollama kuruluyor..."
    curl -fsSL https://ollama.com/install.sh | sh
fi

# Python sanal ortamı
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install openWakeWord>=0.6.0 --no-deps

# OpenWakeWord modellerini indir (ONNX)
MODEL_DIR="venv/lib/python3.12/site-packages/openwakeword/resources/models"
mkdir -p "$MODEL_DIR"
wget -q -O "$MODEL_DIR/hey_jarvis_v0.1.onnx" "https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/hey_jarvis_v0.1.onnx"
wget -q -O "$MODEL_DIR/melspectrogram.onnx" "https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/melspectrogram.onnx"
wget -q -O "$MODEL_DIR/embedding_model.onnx" "https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/embedding_model.onnx"

# Gemma modelini çek
ollama pull gemma4:e2b

# Systemd servisi kur
bash scripts/install_systemd.sh

echo ""
echo "✅ Kurulum tamamlandı!"
echo "   GUI için: python main.py"
echo "   Servis durumu: systemctl --user status hey-gemma"

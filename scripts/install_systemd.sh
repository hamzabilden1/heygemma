#!/bin/bash
SERVICE_NAME="hey-gemma"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="$PROJECT_DIR/venv/bin/python"
SERVICE_FILE="$HOME/.config/systemd/user/$SERVICE_NAME.service"

mkdir -p "$HOME/.config/systemd/user"

cat > "$SERVICE_FILE" << EOF
[Unit]
Description=Hey Gemma Sesli Masaüstü Asistan
After=graphical-session.target

[Service]
Type=simple
ExecStart=$PYTHON $PROJECT_DIR/main.py --no-gui
Restart=on-failure
RestartSec=5
Environment=DISPLAY=:0
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/%i/bus

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable $SERVICE_NAME
systemctl --user start $SERVICE_NAME
echo "✓ Hey Gemma servisi kuruldu ve başlatıldı."

#!/bin/bash
# รันแอปด้วย Python ใน venv เสมอ (แก้ปัญหา Numpy is not available)
cd "$(dirname "$0")"
if [ ! -d "venv" ]; then
  echo "ยังไม่มีโฟลเดอร์ venv ให้รันก่อน:"
  echo "  python3 -m venv venv"
  echo "  source venv/bin/activate"
  echo "  python3 -m pip install -r requirements.txt"
  exit 1
fi
./venv/bin/python -m streamlit run app.py

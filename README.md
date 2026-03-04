# Video Upload App

A Streamlit web app for uploading videos, running YOLOv8 cat detection with ByteTrack, and viewing the annotated output.

## Setup

**แนะนำ:** ใช้ virtual environment แยกสำหรับโปรเจกต์นี้ จะได้ไม่ชนกับแพ็กเกจอื่น (เช่น conflict กับ `get-crypto-price`):

```bash
cd video-upload-app
python3 -m venv venv
source venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

จากนั้นทุกครั้งที่รันแอป ให้เปิดโฟลเดอร์นี้แล้ว `source venv/bin/activate` ก่อน แล้วค่อย `streamlit run app.py`

**ถ้าไม่ใช้ venv** (ติดตั้งลงระบบตรง ๆ):

```bash
cd video-upload-app
python3 -m pip install -r requirements.txt
```

On first run, the app will download the pre-trained `yolov8n.pt` model (Ultralytics).

### If you get SSL / certificate errors on macOS

Python from [python.org](https://www.python.org/downloads/) on macOS often doesn’t use system certificates. Fix it once:

**If you installed Python 3.9 from the official installer:**

```bash
/Applications/Python\ 3.9/Install\ Certificates.command
```

Then upgrade pip and install again:

```bash
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

**If that script doesn’t exist** (e.g. different Python version or install path), use a Python that has working SSL, for example Homebrew:

```bash
brew install python@3.11
python3.11 -m pip install --upgrade pip
python3.11 -m pip install -r requirements.txt
```

Then run the app with that Python: `python3.11 -m streamlit run app.py`.

## Run

ถ้าใช้ venv อยู่แล้ว (เห็น `(venv)` ข้างหน้า prompt):

```bash
streamlit run app.py
```

หรือใช้ `python3 -m streamlit run app.py` ก็ได้

Then open the URL shown in the terminal (default: http://localhost:8501).

## Features

- **Upload** – Upload video files (MP4, WebM, OGG, MOV, AVI, MKV); saved to `uploads/`
- **Settings** – Sidebar: Confidence Threshold for YOLOv8
- **Process** – Detects only **cat** (COCO class 15), tracks with **ByteTrack**, draws boxes and labels (e.g. `Cat #1`)
- **Output** – Processed video saved to `outputs/` and shown in the UI

## Push to GitHub

```bash
cd video-upload-app
./push-to-github.sh
```

จากนั้นไปที่ [github.com/new](https://github.com/new) สร้าง repository ใหม่ แล้วรัน:

```bash
git remote add origin https://github.com/YOUR_USERNAME/video-upload-app.git
git branch -M main
git push -u origin main
```

(แทน `YOUR_USERNAME` ด้วยชื่อ GitHub ของคุณ)

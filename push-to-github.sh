#!/bin/bash
# สคริปต์สำหรับ push โปรเจกต์ขึ้น GitHub
# ใช้: ./push-to-github.sh
# หรือ: ./push-to-github.sh your-username/video-upload-app

set -e
cd "$(dirname "$0")"

# สร้าง git repo ถ้ายังไม่มี
if [ ! -d .git ]; then
  git init || { echo "Error: git init failed"; exit 1; }
fi

# add ทุกไฟล์ (venv, uploads, outputs ถูก ignore อยู่แล้วใน .gitignore)
git add .
git status

# commit ถ้ามีการเปลี่ยนแปลง
if ! git diff --staged --quiet 2>/dev/null; then
  git commit -m "Initial commit: Streamlit video upload + YOLOv8 cat tracking"
fi

# ถ้าใส่ argument เป็น repo name (เช่น username/repo)
REPO="$1"
if [ -n "$REPO" ]; then
  if git remote get-url origin 2>/dev/null; then
    git remote set-url origin "https://github.com/$REPO.git"
  else
    git remote add origin "https://github.com/$REPO.git"
  fi
  git branch -M main
  echo ""
  echo "ต่อไปรัน: git push -u origin main"
  echo "(ถ้ายังไม่ได้สร้าง repo บน GitHub ให้ไปสร้างที่ https://github.com/new ก่อน)"
  exit 0
fi

# ไม่ได้ใส่ repo name — แสดงวิธีใช้
echo ""
echo "✅ Git พร้อมแล้ว (commit แล้วถ้ามีการเปลี่ยนแปลง)"
echo ""
echo "ขั้นตอนต่อไป — อัปโหลดขึ้น GitHub:"
echo ""
echo "  1. ไปที่ https://github.com/new"
echo "  2. สร้าง repository ใหม่ (ชื่อเช่น video-upload-app)"
echo "     - ไม่ต้องใส่ README / .gitignore (มีอยู่แล้ว)"
echo "  3. ในเทอร์มินัลรัน:"
echo ""
echo "     git remote add origin https://github.com/YOUR_USERNAME/video-upload-app.git"
echo "     git branch -M main"
echo "     git push -u origin main"
echo ""
echo "  หรือถ้ามี GitHub CLI (gh):"
echo "     gh repo create video-upload-app --private --source=. --push"
echo ""

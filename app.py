"""
Video Upload App - Streamlit web application for uploading, processing with YOLOv8
(cat detection + ByteTrack), and displaying videos.
"""

import sys
from pathlib import Path
from typing import Optional

try:
    import numpy as np  # noqa: F401
except ImportError as e:
    sys.exit(
        "NumPy not found. Run the app via venv:\n"
        "  cd video-upload-app && ./run.sh\n"
        f"({e})"
    )

import streamlit as st

from video_processor import process_video

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Video Upload",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 600;
        color: #1f77b4;
        margin-bottom: 1.5rem;
    }
    .stVideo {
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


def save_uploaded_file(uploaded_file) -> Optional[str]:
    """Save uploaded file to uploads/ directory. Returns saved path or None."""
    if uploaded_file is None:
        return None
    file_path = UPLOAD_DIR / uploaded_file.name
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(file_path)


def main():
    st.markdown('<p class="main-header">🎬 Video Upload & Cat Tracking</p>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        st.divider()
        confidence_threshold = st.slider(
            "Confidence Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.25,
            step=0.05,
            help="Lower = detect more (may include false positives). Higher = only confident detections.",
        )
        st.caption(f"Current value: **{confidence_threshold:.2f}**")
        st.divider()
        st.caption("Upload a video, then click **Process** to detect and track cats.")

    # File upload
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=["mp4", "webm", "ogg", "mov", "avi", "mkv"],
        help="Supported formats: MP4, WebM, OGG, MOV, AVI, MKV",
    )

    if uploaded_file is not None:
        saved_path = save_uploaded_file(uploaded_file)
        if not saved_path:
            st.error("Failed to save uploaded file.")
            return

        st.success(f"Video saved to `{saved_path}`")

        st.subheader("📺 Original video")
        st.video(uploaded_file)

        if st.button("🔍 Process video (detect & track cats)", type="primary"):
            progress_bar = st.progress(0, text="Starting…")
            status_text = st.empty()

            def on_progress(frame_idx, total_frames, n_det):
                pct = frame_idx / max(total_frames, 1)
                progress_bar.progress(
                    min(pct, 1.0),
                    text=f"Frame {frame_idx}/{total_frames} — {n_det} cat(s) in this frame",
                )

            try:
                output_path = process_video(
                    input_path=saved_path,
                    confidence_threshold=confidence_threshold,
                    progress_callback=on_progress,
                )
                progress_bar.progress(1.0, text="Done!")
                st.session_state["last_output_path"] = output_path
                st.session_state["last_input_path"] = saved_path
                status_text.success("Processing complete!")
            except Exception as e:
                progress_bar.empty()
                st.error(f"Processing failed: {e}")
                raise

        out_path = st.session_state.get("last_output_path")
        if (
            out_path
            and st.session_state.get("last_input_path") == saved_path
            and Path(out_path).exists()
        ):
            st.subheader("📺 Processed video (cat tracking)")
            st.video(out_path)
            st.caption(f"Output saved to `{out_path}`")
    else:
        st.info("👆 Upload a video file to get started.")
        st.markdown("---")
        st.caption("Only **cat** (COCO class 15) is detected and tracked with ByteTrack.")


if __name__ == "__main__":
    main()

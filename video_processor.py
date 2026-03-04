"""
Video processing with YOLOv8 + Supervision: cat detection, ByteTrack, and annotation.
"""

import subprocess
import shutil
from pathlib import Path
from typing import Optional, Callable

import cv2
import numpy as np
from ultralytics import YOLO
import supervision as sv

CAT_CLASS_ID = 15  # COCO class ID for 'cat'

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


def _reencode_to_h264(src: str, dst: str) -> bool:
    """Re-encode video to H.264 using ffmpeg (required for browser playback)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    try:
        subprocess.run(
            [ffmpeg, "-y", "-i", src, "-c:v", "libx264", "-preset", "fast",
             "-crf", "23", "-pix_fmt", "yuv420p", "-an", dst],
            capture_output=True, check=True,
        )
        return True
    except subprocess.CalledProcessError:
        return False


def process_video(
    input_path: str,
    output_path: Optional[str] = None,
    confidence_threshold: float = 0.5,
    model_path: str = "yolov8n.pt",
    progress_callback: Optional[Callable[[int, int, int], None]] = None,
) -> str:
    """
    Process video: detect cats, track with ByteTrack, draw boxes and labels.

    Args:
        progress_callback: optional fn(frame_idx, total_frames, detections_in_frame)
    Returns:
        path to the saved output video (H.264 if ffmpeg available).
    """
    model = YOLO(model_path)

    tracker = sv.ByteTrack()
    box_annotator = sv.BoxAnnotator(thickness=2)
    label_annotator = sv.LabelAnnotator(
        text_position=sv.Position.TOP_LEFT,
        text_scale=0.6,
        text_thickness=1,
    )

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {input_path}")

    fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    stem = Path(input_path).stem
    if output_path is None:
        output_path = str(OUTPUT_DIR / f"{stem}_processed.mp4")

    # Write with mp4v first; re-encode to H.264 afterwards for browser compat
    tmp_path = str(OUTPUT_DIR / f"{stem}_tmp.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(tmp_path, fourcc, fps, (width, height))

    frame_idx = 0
    total_detections = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model.predict(
            frame,
            conf=confidence_threshold,
            verbose=False,
            classes=[CAT_CLASS_ID],
        )[0]

        detections = sv.Detections.from_ultralytics(results)

        detections = tracker.update_with_detections(detections)

        labels = [
            f"Cat #{tid}" if tid is not None else "Cat"
            for tid in detections.tracker_id
        ]

        annotated = frame.copy()
        annotated = box_annotator.annotate(scene=annotated, detections=detections)
        annotated = label_annotator.annotate(
            scene=annotated, detections=detections, labels=labels
        )

        out.write(annotated)

        n_det = len(detections)
        total_detections += n_det
        frame_idx += 1

        if progress_callback:
            progress_callback(frame_idx, total_frames, n_det)

    cap.release()
    out.release()

    # Re-encode to H.264 so browsers / Streamlit can play it
    if _reencode_to_h264(tmp_path, output_path):
        Path(tmp_path).unlink(missing_ok=True)
    else:
        # ffmpeg not available — fall back to the mp4v file
        shutil.move(tmp_path, output_path)

    return output_path

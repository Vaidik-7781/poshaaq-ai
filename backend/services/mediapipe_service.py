"""
MediaPipe Pose service.
Extracts 33 body landmarks from a person photo.
With user-provided height, converts pixel distances → real-world cm.
"""
import asyncio
import logging
import math
import tempfile
from pathlib import Path
from typing import Dict, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np

from utils.image_utils import download_image

logger = logging.getLogger(__name__)

mp_pose     = mp.solutions.pose
mp_drawing  = mp.solutions.drawing_utils

# MediaPipe landmark indices
LM = mp_pose.PoseLandmark


def _euclidean(a, b) -> float:
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)


def _midpoint(a, b):
    class Point:
        pass
    p = Point()
    p.x = (a.x + b.x) / 2
    p.y = (a.y + b.y) / 2
    return p


async def extract_landmarks(image_url: str) -> Optional[Dict]:
    """
    Download image and run MediaPipe Pose.
    Returns landmark dict or None if detection fails.
    """
    img_bytes = await download_image(image_url)
    return await asyncio.to_thread(_run_mediapipe, img_bytes)


def _run_mediapipe(img_bytes: bytes) -> Optional[Dict]:
    nparr = np.frombuffer(img_bytes, np.uint8)
    img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    rgb   = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    with mp_pose.Pose(
        static_image_mode=True,
        model_complexity=2,        # highest accuracy
        enable_segmentation=False,
        min_detection_confidence=0.5,
    ) as pose:
        results = pose.process(rgb)

    if not results.pose_landmarks:
        logger.warning("MediaPipe: no pose detected")
        return None

    lm = results.pose_landmarks.landmark
    h, w = img.shape[:2]

    # world landmarks give metric estimates (in meters from hip center)
    world = None
    if results.pose_world_landmarks:
        world = results.pose_world_landmarks.landmark

    return {
        "landmarks": lm,
        "world_landmarks": world,
        "image_width": w,
        "image_height": h,
        "image_shape": img.shape,
    }


def calculate_measurements(
    landmark_data: Dict,
    height_cm: float,
    weight_kg: float,
) -> Dict[str, float]:
    """
    Convert normalised MediaPipe landmarks to real-world measurements in cm.
    Uses the pixel-ratio approach: known_height_px → scale → all other distances.

    Returns dict with measurement keys in cm.
    """
    lm = landmark_data["landmarks"]
    ih = landmark_data["image_height"]
    iw = landmark_data["image_width"]

    # pixel positions (unnormalized)
    def px(landmark):
        class P:
            pass
        p = P()
        p.x = landmark.x * iw
        p.y = landmark.y * ih
        p.z = landmark.z
        p.visibility = landmark.visibility
        return p

    # key landmarks
    nose         = px(lm[LM.NOSE])
    l_shoulder   = px(lm[LM.LEFT_SHOULDER])
    r_shoulder   = px(lm[LM.RIGHT_SHOULDER])
    l_hip        = px(lm[LM.LEFT_HIP])
    r_hip        = px(lm[LM.RIGHT_HIP])
    l_knee       = px(lm[LM.LEFT_KNEE])
    r_knee       = px(lm[LM.RIGHT_KNEE])
    l_ankle      = px(lm[LM.LEFT_ANKLE])
    r_ankle      = px(lm[LM.RIGHT_ANKLE])
    l_wrist      = px(lm[LM.LEFT_WRIST])
    r_wrist      = px(lm[LM.RIGHT_WRIST])
    l_elbow      = px(lm[LM.LEFT_ELBOW])
    r_elbow      = px(lm[LM.RIGHT_ELBOW])

    mid_shoulder = _midpoint(l_shoulder, r_shoulder)
    mid_hip      = _midpoint(l_hip, r_hip)
    mid_ankle    = _midpoint(l_ankle, r_ankle)

    # pixel distance nose→ankle = approx full-body height in pixels
    # (not exact but close enough for ratio scaling)
    height_px = math.sqrt(
        (nose.x - mid_ankle.x) ** 2 + (nose.y - mid_ankle.y) ** 2
    )

    if height_px < 1:
        height_px = ih * 0.85  # fallback

    px_per_cm = height_px / height_cm

    def dist_cm(a, b) -> float:
        d_px = math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)
        return round(d_px / px_per_cm, 1)

    # raw measurements
    shoulder_width_cm = dist_cm(l_shoulder, r_shoulder)
    torso_cm          = dist_cm(mid_shoulder, mid_hip)
    hip_width_px_cm   = dist_cm(l_hip, r_hip)

    l_arm_cm = dist_cm(l_shoulder, l_elbow) + dist_cm(l_elbow, l_wrist)
    r_arm_cm = dist_cm(r_shoulder, r_elbow) + dist_cm(r_elbow, r_wrist)
    arm_length_cm = round((l_arm_cm + r_arm_cm) / 2, 1)

    l_inseam = dist_cm(l_hip, l_knee) + dist_cm(l_knee, l_ankle)
    r_inseam = dist_cm(r_hip, r_knee) + dist_cm(r_knee, r_ankle)
    inseam_cm = round((l_inseam + r_inseam) / 2, 1)

    # circumference estimates (body is not flat — use empirical multipliers)
    # chest circumference ≈ shoulder_width × 2.6 (calibrated from avg body)
    chest_cm = round(shoulder_width_cm * 2.6, 1)

    # waist = mid-torso width × 2.4 + body-fat correction
    bmi = weight_kg / ((height_cm / 100) ** 2)
    waist_correction = max(0, (bmi - 22) * 0.8)   # add cm per BMI unit above 22
    waist_cm = round(hip_width_px_cm * 2.2 + waist_correction, 1)

    # hip circumference ≈ hip_width × 2.8
    hip_cm = round(hip_width_px_cm * 2.8, 1)

    # confidence: average visibility of key landmarks
    key_lms = [l_shoulder, r_shoulder, l_hip, r_hip, l_ankle, r_ankle]
    confidence = round(
        sum(getattr(l, "visibility", 0.8) for l in key_lms) / len(key_lms), 2
    )

    return {
        "height_cm": round(height_cm, 1),
        "shoulder_width_cm": shoulder_width_cm,
        "chest_cm": chest_cm,
        "waist_cm": waist_cm,
        "hip_cm": hip_cm,
        "inseam_cm": inseam_cm,
        "arm_length_cm": arm_length_cm,
        "torso_length_cm": round(torso_cm, 1),
        "confidence": confidence,
    }


async def get_body_measurements(
    image_url: str,
    height_cm: float,
    weight_kg: float,
) -> Optional[Dict[str, float]]:
    """High-level: URL → measurements dict. Returns None if pose not detected."""
    landmark_data = await extract_landmarks(image_url)
    if landmark_data is None:
        return None
    return calculate_measurements(landmark_data, height_cm, weight_kg)

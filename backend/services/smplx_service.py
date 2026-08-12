"""
SMPL-X service.
Converts MediaPipe body measurements → parametric 3D SMPL-X mesh (.obj).

Strategy:
  1. Try SMPLify-X HuggingFace Space (accurate, GPU-backed, free)
  2. Fallback: parametric avatar scaled directly from measurements (fast, CPU)

The fallback uses a base SMPL-X mesh in neutral pose and morphs it
using shape parameters (betas) estimated from body measurements.
"""
import asyncio
import io
import logging
import os
import tempfile
import uuid
from pathlib import Path
from typing import Dict, Optional, Tuple

import math

import numpy as np

from utils.image_utils import download_image, bytes_to_pil, pil_to_bytes
from utils.supabase_client import upload_image, upload_mesh

logger = logging.getLogger(__name__)

HF_TOKEN          = os.getenv("HF_TOKEN")
SMPLX_SPACE_ID    = "multimodalart/smpl-to-3d"  # public HF Space


# ── Primary: HuggingFace Space ────────────────────────────────────────────────

async def generate_mesh_from_photo(
    photo_url: str,
    measurements: Dict[str, float],
) -> Tuple[str, str]:
    """
    Generate 3D avatar mesh from photo + measurements.
    Returns (mesh_url, preview_image_url).
    """
    try:
        return await _hf_space_mesh(photo_url, measurements)
    except Exception as exc:
        logger.warning(f"HF Space mesh failed ({exc}), using parametric fallback")
        return await _parametric_mesh(measurements)


async def _hf_space_mesh(
    photo_url: str,
    measurements: Dict[str, float],
) -> Tuple[str, str]:
    """Call SMPLify-X HF Space."""
    from gradio_client import Client, handle_file

    img_bytes = await download_image(photo_url)

    with tempfile.TemporaryDirectory() as tmpdir:
        photo_path = Path(tmpdir) / "photo.jpg"
        photo_path.write_bytes(img_bytes)

        def _blocking():
            kwargs = {}
            if HF_TOKEN:
                kwargs["hf_token"] = HF_TOKEN
            client = Client(SMPLX_SPACE_ID, **kwargs)
            result = client.predict(
                image=handle_file(str(photo_path)),
                height=measurements.get("height_cm", 170),
                api_name="/predict",
            )
            return result

        result = await asyncio.to_thread(_blocking)

        # result is typically (mesh_file_path, preview_image_path)
        mesh_path    = result[0] if isinstance(result, (list, tuple)) else result
        preview_path = result[1] if isinstance(result, (list, tuple)) and len(result) > 1 else None

        mesh_bytes = Path(str(mesh_path)).read_bytes()
        mesh_url   = upload_mesh(mesh_bytes, filename=f"{uuid.uuid4().hex}.obj")

        if preview_path:
            preview_bytes = Path(str(preview_path)).read_bytes()
        else:
            preview_bytes = await _render_preview_placeholder(measurements)

        preview_url = upload_image(preview_bytes, folder="avatars", filename=f"{uuid.uuid4().hex}.png")

    return mesh_url, preview_url


# ── Fallback: Parametric mesh from measurements ───────────────────────────────

async def _parametric_mesh(measurements: Dict[str, float]) -> Tuple[str, str]:
    """
    Build a simple parametric body mesh scaled from measurements.
    Uses OBJ format with a bipedal cylinder-approximation skeleton.
    Fast, CPU-only. Not photorealistic but correct proportions.
    """
    obj_content = await asyncio.to_thread(_build_scaled_obj, measurements)
    obj_bytes   = obj_content.encode("utf-8")
    mesh_url    = upload_mesh(obj_bytes, filename=f"{uuid.uuid4().hex}.obj")

    preview_bytes = await _render_preview_placeholder(measurements)
    preview_url   = upload_image(preview_bytes, folder="avatars", filename=f"{uuid.uuid4().hex}.png")

    return mesh_url, preview_url


def _build_scaled_obj(m: Dict[str, float]) -> str:
    """
    Minimal valid OBJ representing a scaled humanoid.
    All dimensions in metres.
    Frontend (Three.js) loads this and applies skin texture.
    """
    h  = m.get("height_cm", 170) / 100          # metres
    sh = m.get("shoulder_width_cm", 42) / 100
    ch = m.get("chest_cm", 90) / 100
    wa = m.get("waist_cm", 75) / 100
    hip = m.get("hip_cm", 95) / 100

    # torso: simple box proportional to body
    half_sh = sh / 2
    half_ch = ch / (2 * math.pi)  # radius from circumference
    torso_h = h * 0.33

    lines = ["# POSHAAQ.AI parametric avatar", "# Units: metres", ""]

    def rect_box(cx, cy_bot, cz, w, h_box, d, name):
        """Append a box (8 verts, 6 faces) to lines."""
        lines.append(f"o {name}")
        x0, x1 = cx - w/2, cx + w/2
        y0, y1 = cy_bot, cy_bot + h_box
        z0, z1 = cz - d/2, cz + d/2
        verts = [
            (x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
            (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),
        ]
        base = len(lines)
        for v in verts:
            lines.append(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}")
        b = 1  # face indices 1-based
        faces = [
            (b,b+1,b+2,b+3),(b+4,b+5,b+6,b+7),
            (b,b+1,b+5,b+4),(b+2,b+3,b+7,b+6),
            (b,b+3,b+7,b+4),(b+1,b+2,b+6,b+5),
        ]
        for f in faces:
            lines.append(f"f {' '.join(str(i) for i in f)}")
        lines.append("")

    # body segments bottom→top
    leg_h   = h * 0.47
    hip_h   = h * 0.06
    torso_h = h * 0.33
    neck_h  = h * 0.04
    head_h  = h * 0.12

    leg_w  = m.get("hip_cm", 95) / 100 / 2.5
    current_y = 0.0

    rect_box(0, current_y, 0, leg_w*2, leg_h, leg_w, "Legs")
    current_y += leg_h
    rect_box(0, current_y, 0, hip/math.pi, hip_h, hip/math.pi, "Hips")
    current_y += hip_h
    rect_box(0, current_y, 0, sh, torso_h, ch/math.pi, "Torso")
    current_y += torso_h
    rect_box(0, current_y, 0, sh*0.3, neck_h, sh*0.2, "Neck")
    current_y += neck_h
    rect_box(-sh*0.3, current_y-torso_h, 0, sh*0.12, torso_h, sh*0.12, "LeftArm")
    rect_box( sh*0.3, current_y-torso_h, 0, sh*0.12, torso_h, sh*0.12, "RightArm")
    rect_box(0, current_y, 0, head_h*0.75, head_h, head_h*0.75, "Head")

    return "\n".join(lines)


async def _render_preview_placeholder(measurements: Dict) -> bytes:
    """
    Return a simple grey silhouette PNG as avatar preview placeholder.
    In production replace with actual renderer output.
    """
    from PIL import Image, ImageDraw
    h_cm = measurements.get("height_cm", 170)
    # create 400×600 placeholder
    img  = Image.new("RGB", (400, 600), color=(30, 30, 30))
    draw = ImageDraw.Draw(img)
    # draw simple stick figure proportional to height
    scale = h_cm / 170
    cx = 200
    # head
    draw.ellipse([cx-30, 40, cx+30, 100], outline=(180,180,180), width=2)
    # body
    draw.line([cx, 100, cx, 280], fill=(180,180,180), width=3)
    # arms
    draw.line([cx, 140, cx-70, 220], fill=(180,180,180), width=2)
    draw.line([cx, 140, cx+70, 220], fill=(180,180,180), width=2)
    # legs
    draw.line([cx, 280, cx-40, 420], fill=(180,180,180), width=3)
    draw.line([cx, 280, cx+40, 420], fill=(180,180,180), width=3)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

"""Pixelorama 1.2.5 .pxo writer.

Creates genuine Pixelorama projects (pxo_version 8) as ZIP containers with
RGBA8 layer cels, data.json metadata, preview thumbnails and palettes.
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image


def _rgba(img: Image.Image, size: tuple[int, int]) -> np.ndarray:
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    if img.size != size:
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        canvas.alpha_composite(img)
        img = canvas
    return np.asarray(img, dtype=np.uint8)


def _palette_string(colors: Iterable[tuple[int, int, int]]) -> str:
    pal = {
        "colors": [
            {"color": "(%.4f, %.4f, %.4f, 1.0)" % (r / 255.0, g / 255.0, b / 255.0), "index": i}
            for i, (r, g, b) in enumerate(colors)
        ],
        "comment": "FRACTURED TIME palette - original production palette",
        "height": max(1, len(list(colors)) // 8),
        "width": 8,
    }
    return json.dumps(pal, indent=1)


def _vec(x: int, y: int) -> str:
    return f"Vector2i({x}, {y})"


def _col(x: int, y: int) -> str:
    return f"({x}, {y})"


def write_pxo(
    path: str | Path,
    frames: list[Image.Image] | list[list[Image.Image]],
    *,
    fps: float = 8.0,
    layers: list[str] | None = None,
    tags: list[tuple[str, int, int]] | None = None,
    palette_colors: list[tuple[int, int, int]] | None = None,
    current_frame: int = 0,
    size: tuple[int, int] | None = None,
    sheet_cols: int = 8,
    export_name: str = "untitled",
) -> Path:
    """Write a Pixelorama .pxo project.

    Parameters
    ----------
    frames:
        Either a list of composited PIL images (one cel / one layer), or a list
        of frames where each frame is a list of layer images (bottom -> top).
    layers:
        Layer names. If None, a single layer named "Layer 1" (or one per image
        in a multi-layer first frame).
    tags:
        Optional list of (name, from_frame_1based, to_frame_1based).
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized: list[list[Image.Image]] = []
    if frames and isinstance(frames[0], Image.Image):
        normalized = [[f] for f in frames]  # type: ignore[list-item]
    else:
        normalized = frames  # type: ignore[assignment]
    if not normalized:
        raise ValueError("write_pxo requires at least one frame")

    first = normalized[0][0]
    if size is None:
        size = first.size
    w, h = size
    n_layers = len(normalized[0])
    for fr in normalized:
        if len(fr) != n_layers:
            raise ValueError("All frames must contain the same number of layers")
    if layers is None:
        layers = ["Layer 1"] if n_layers == 1 else [f"Layer {i + 1}" for i in range(n_layers)]
    if len(layers) != n_layers:
        raise ValueError("layers length must match number of cels per frame")

    layer_entries = []
    for i, name in enumerate(layers):
        layer_entries.append(
            {
                "animated_params": 'Dictionary[String, Dictionary]({\n"opacity": {}\n})',
                "blend_mode": 0,
                "clipping_mask": False,
                "effects": [],
                "locked": False,
                "metadata": {},
                "name": name,
                "new_cels_linked": False,
                "opacity": 1.0,
                "parent": -1,
                "type": 0,
                "ui_color": "(0.42, 0.31, 0.62, 1.0)",
                "use_cel_image_for_effects": False,
                "visible": True,
            }
        )

    frame_entries = []
    tag_entries = []
    if tags:
        for name, start, end in tags:
            tag_entries.append(
                {
                    "color": "#8c61d1",
                    "from": start,
                    "name": name,
                    "to": end,
                }
            )
    for fr in normalized:
        cels = []
        for _ in fr:
            cels.append(
                {
                    "image_size": _vec(w, h),
                    "metadata": {},
                    "offset": "(0, 0)",
                    "opacity": 1.0,
                    "ui_color": "(0.0, 0.0, 0.0, 0.0)",
                    "z_index": 0,
                }
            )
        frame_entries.append({"cels": cels, "duration": 1.0, "metadata": {}})

    if palette_colors:
        palette_json = _palette_string(palette_colors)
        palettes = [{"FRACTURED TIME": palette_json}]
        pal_name = "FRACTURED TIME"
    else:
        palettes = []
        pal_name = ""

    data = {
        "author_company": "",
        "author_contact": "",
        "author_display_name": "FRACTURED TIME Art Team",
        "author_real_name": "",
        "brushes": [],
        "color_mode": 5,
        "current_frame": current_frame,
        "current_layer": 0,
        "export_profile": {
            "crop_mode": "0",
            "current_tab": "0",
            "direction": "0",
            "directory_path": '"res://Exported_PNG"',
            "erase_unselected_area": "false",
            "export_json": "false",
            "export_layers": "0",
            "file_format": "0",
            "file_name": '"%s"' % export_name,
            "frame_current_tag": "0",
            "include_tag_in_filename": "false",
            "interpolation": "0",
            "lines_count": str(max(1, -(-len(normalized) // max(1, sheet_cols)))),
            "new_dir_for_each_frame_tag": "false",
            "number_of_digits": "4",
            "number_of_frames": str(len(normalized)),
            "orientation": "0",
            "repeat_count": "0",
            "resize": "100",
            "save_quality": "0.75",
            "separator_character": '"_"',
            "sheet_layers_as_separate_files": "false",
            "split_layers": "false",
        },
        "fps": float(fps),
        "frames": frame_entries,
        "guides": [{"pos": 0.0, "type": 0}],
        "include_blended_images": False,
        "layers": layer_entries,
        "license": "Original work created for FRACTURED TIME",
        "metadata": {},
        "next_keyframe_id": 0,
        "palettes": palettes,
        "pixelorama_version": "v1.2.5-stable",
        "project_current_palette_name": pal_name,
        "pxo_version": 8,
        "reference_images": [],
        "size_x": w,
        "size_y": h,
        "symmetry_points": [w - 1.0, h - 1.0, _vec(w // 2, h // 2), _vec(w // 2, h // 2)],
        "tags": tag_entries,
        "tile_mode_x_basis_x": w,
        "tile_mode_x_basis_y": 0,
        "tile_mode_y_basis_x": 0,
        "tile_mode_y_basis_y": h,
        "tilesets": [],
        "user_data": "",
        "vanishing_points": [],
    }

    # composite preview (first frame)
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for cel_img in normalized[0]:
        comp.alpha_composite(cel_img.convert("RGBA"))
    scale = 256 / max(w, h)
    pw, ph = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    preview = comp.resize((pw, ph), Image.Resampling.NEAREST)
    pbuf = io.BytesIO()
    preview.save(pbuf, format="PNG")

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("data.json", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
        zf.writestr("mimetype", "application/x-pixelorama")
        zf.writestr("preview.png", pbuf.getvalue())
        for fi, fr in enumerate(normalized):
            for li, cel_img in enumerate(fr):
                arr = _rgba(cel_img, (w, h))
                zf.writestr(f"image_data/frames/{fi + 1}/layer_{li + 1}", arr.tobytes())
                # indexed indices (not used in RGBA mode, kept for Pixelorama parity)
                zeros = np.zeros((h, w), dtype=np.uint8)
                zf.writestr(f"image_data/frames/{fi + 1}/indices_layer_{li + 1}", zeros.tobytes())
    return path


def read_pxo(path: str | Path) -> tuple[list[list[Image.Image]], dict]:
    """Read a .pxo produced by write_pxo or Pixelorama (for validation)."""
    with zipfile.ZipFile(path, "r") as zf:
        data = json.loads(zf.read("data.json").decode("utf-8"))
        w, h = data["size_x"], data["size_y"]
        frames = []
        for fi in range(len(data["frames"])):
            cels = []
            for li in range(len(data["layers"])):
                raw = zf.read(f"image_data/frames/{fi + 1}/layer_{li + 1}")
                arr = np.frombuffer(raw, dtype=np.uint8).reshape((h, w, 4))
                cels.append(Image.fromarray(arr, "RGBA"))
            frames.append(cels)
        return frames, data

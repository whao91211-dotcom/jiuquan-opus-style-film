#!/usr/bin/env python3
"""
Jiuquan Hometown Promo v4 — Full-Frame Mixed-Media Beat-Cut Architecture
- Zero artificial semicircular masks (ARC_ALPHA / ARC_RIM removed), zero procedural noise textures, zero web photos
- 37 unique full-frame Nano Banana mixed-media subjects (16 existing gen_v2 + 21 new gen_v4)
- Locked circular-world-film timing (1920x1080, 25 fps, 502 frames, 20.08 s, 38 beat-matched hard cuts)
- Stream-copied reference-score.m4a (or custom --audio)
- Part 1 (Shots 1-14): 9 centered bilingual Jiuquan intro cards (楷体 56px + Georgia 24px, y_bottom=290)
- Part 2 (Shots 15-37): Stepped growing curved calligraphy (小篆 -> 隶书 -> 魏碑 -> 行楷, y_bottom=535)
- Shot 38: Rising Gobi Qilian twilight closing bookend (大漠向星辰 -> 酒泉 楷体)
"""

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ============================================================
# Paths & Constants
# ============================================================
BASE_DIR = Path(__file__).resolve().parent
SKILL_DIR = BASE_DIR / "circular-world-film"
TIMELINE_PATH = SKILL_DIR / "assets" / "timeline.json"
DEFAULT_AUDIO = SKILL_DIR / "assets" / "audio" / "reference-score.m4a"
GEN_V2 = BASE_DIR / "assets" / "gen_v2"
GEN_V4 = BASE_DIR / "assets" / "gen_v4"
PREVIEW_DIR = BASE_DIR / "previews_v4"
OUT_VIDEO = BASE_DIR / "output" / "Jiuquan_Hometown_OpusStyle_v4.mp4"

FONT_SEAL = BASE_DIR / "assets" / "fonts" / "fangzhengxiaozhuan.TTF"
FONT_LISHU = Path(r"C:\Windows\Fonts\STLITI.TTF")
FONT_WEIBEI = Path(r"C:\Windows\Fonts\STXINWEI.TTF")
FONT_XINGKAI = Path(r"C:\Windows\Fonts\STXINGKA.TTF")
FONT_KAITI = Path(r"C:\Windows\Fonts\STKAITI.TTF")
FONT_GEORGIA = Path(r"C:\Windows\Fonts\georgia.ttf")

W, H = 1920, 1080
FPS = 25
TOTAL_FRAMES = 502
EXPECTED_BOUNDARIES = [
    0, 32, 58, 84, 95, 101, 107, 120, 135, 148, 162, 177, 190, 204, 219, 227,
    237, 245, 256, 268, 276, 286, 294, 302, 313, 320, 326, 334, 342, 349, 357,
    363, 370, 377, 384, 390, 395, 400, 502
]

# ============================================================
# 37 Unique Full-Frame Mixed-Media Scenes
# ============================================================
SCENES_V4 = {
    # Part 1: Shots 1-14 (9 centered bilingual Jiuquan intro cards)
    "scene01": {"path": GEN_V2 / "hero_sunset.jpg",       "is_scene01": True, "polarity": "ivory",      "zoom": (1.00, 1.028), "pan": (0, 0),    "rot": 0.00, "scrim": None},
    "scene02": {"path": GEN_V2 / "hero_jade_v2.jpg",      "polarity": "ivory",      "zoom": (1.00, 1.032), "pan": (10, 0),   "rot": 0.10, "scrim": None},
    "scene03": {"path": GEN_V4 / "n02_mogao_pavilion.jpg","polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-12, 0),  "rot": 0.00, "scrim": None},
    "scene04": {"path": GEN_V2 / "hero_horse_v2.jpg",     "polarity": "near-black", "zoom": (1.00, 1.030), "pan": (22, 0),   "rot": 0.00, "scrim": None},
    "scene05": {"path": GEN_V4 / "n03_yumen_pass.jpg",    "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (10, 0),   "rot": 0.00, "scrim": None},
    "scene06": {"path": GEN_V4 / "n01_wine_spring.jpg",   "polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-10, 0),  "rot": 0.00, "scrim": None},
    "scene07": {"path": GEN_V4 / "n08_yadan_sunset.jpg",  "polarity": "ivory",      "zoom": (1.00, 1.032), "pan": (14, 0),   "rot": 0.00, "scrim": None},
    "scene08": {"path": GEN_V4 / "n07_crescent_lake.jpg", "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (-14, 0),  "rot": 0.00, "scrim": None},
    "scene09": {"path": GEN_V2 / "hero_leaf.jpg",         "polarity": "near-black", "zoom": (1.00, 1.030), "pan": (12, 0),   "rot": 0.06, "scrim": None},
    "scene10": {"path": GEN_V4 / "n09_jinta_forest.jpg",  "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (-12, 0),  "rot": 0.00, "scrim": None},
    "scene11": {"path": GEN_V4 / "n12_niangpi.jpg",       "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (0, -8),   "rot": 0.00, "scrim": None},
    "scene12": {"path": GEN_V2 / "hero_huguo.jpg",        "polarity": "ivory",      "zoom": (1.00, 1.032), "pan": (0, -6),   "rot": 0.05, "scrim": None},
    "scene13": {"path": GEN_V2 / "hero_collage_v2.jpg",   "polarity": "near-black", "zoom": (1.00, 1.030), "pan": (-10, 0),  "rot": 0.00, "scrim": None},
    "scene14": {"path": GEN_V2 / "hero_launch_v3.jpg",    "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (10, -14), "rot": 0.00, "scrim": None},

    # Part 2 Phase 1: Shots 15-19 (小篆: 自汉关 / From ancient sands)
    "scene15": {"path": GEN_V2 / "hero_jade_v1.jpg",      "polarity": "ivory",      "zoom": (1.00, 1.030), "pan": (8, 0),    "rot": 0.08, "scrim": None},
    "scene16": {"path": GEN_V4 / "n05_yangguan_woodcut.jpg","polarity":"near-black","zoom": (1.00, 1.034), "pan": (-10, 0),  "rot": 0.00, "scrim": None},
    "scene17": {"path": GEN_V4 / "n04_dunhuang_apsaras.jpg","polarity":"ivory",     "zoom": (1.00, 1.034), "pan": (12, 0),   "rot": 0.00, "scrim": None, "top_pad": 70},
    "scene18": {"path": GEN_V2 / "hero_horse_v1.jpg",     "polarity": "near-black", "zoom": (1.00, 1.032), "pan": (18, 0),   "rot": 0.00, "scrim": None},
    "scene19": {"path": GEN_V4 / "n06_suoyang_ruins.jpg", "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (-12, 0),  "rot": 0.00, "scrim": None},

    # Part 2 Phase 2: Shots 20-24 (隶书: 入烟火 / in every form)
    "scene20": {"path": GEN_V4 / "n17_guazhou_melon.jpg", "polarity": "near-black", "zoom": (1.00, 1.034), "pan": (0, -8),   "rot": 0.00, "scrim": None, "top_pad": 120},
    "scene21": {"path": GEN_V4 / "n14_red_willow_bbq.jpg","polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (8, -6),   "rot": 0.00, "scrim": None},
    "scene22": {"path": GEN_V4 / "n16_apricot_drink.jpg", "polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-8, 0),   "rot": 0.00, "scrim": None, "top_pad": 220},
    "scene23": {"path": GEN_V4 / "n13_donkey_noodles.jpg","polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (0, -8),   "rot": 0.00, "scrim": None},
    "scene24": {"path": GEN_V2 / "tex_leaf.jpg",          "polarity": "near-black", "zoom": (1.02, 1.060), "pan": (14, 0),   "rot": 0.00, "scrim": "light"},

    # Part 2 Phase 3a: Shots 25-30 (魏碑: 越祁连 / to the stars)
    "scene25": {"path": GEN_V2 / "hero_collage_v1.jpg",   "polarity": "near-black", "zoom": (1.00, 1.032), "pan": (10, 0),   "rot": 0.00, "scrim": None},
    "scene26": {"path": GEN_V4 / "n15_mutton_feast.jpg",  "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (0, -8),   "rot": 0.00, "scrim": None},
    "scene27": {"path": GEN_V4 / "n18_mongolian_yurt.jpg","polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-10, 0),  "rot": 0.00, "scrim": None},
    "scene28": {"path": GEN_V4 / "n19_pavilion_night.jpg","polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (10, 0),   "rot": 0.00, "scrim": None},
    "scene29": {"path": GEN_V4 / "n10_qilian_glacier.jpg","polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-12, 0),  "rot": 0.00, "scrim": None},
    "scene30": {"path": GEN_V2 / "tex_jade.jpg",          "polarity": "ivory",      "zoom": (1.02, 1.058), "pan": (-14, 0),  "rot": 0.00, "scrim": "dark"},

    # Part 2 Phase 3b: Shots 31-37 (行楷: 向星辰 / to the stars)
    "scene31": {"path": GEN_V4 / "n20_mogao_eaves.jpg",   "polarity": "near-black", "zoom": (1.00, 1.034), "pan": (12, 0),   "rot": 0.00, "scrim": None},
    "scene32": {"path": GEN_V2 / "tex_dunes.jpg",         "polarity": "near-black", "zoom": (1.02, 1.058), "pan": (16, 0),   "rot": 0.00, "scrim": "light"},
    "scene33": {"path": GEN_V4 / "n11_gobi_milkyway.jpg", "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (0, -10),  "rot": 0.00, "scrim": None},
    "scene34": {"path": GEN_V4 / "n21_solar_tower.jpg",   "polarity": "near-black", "zoom": (1.00, 1.034), "pan": (-10, 0),  "rot": 0.00, "scrim": None, "top_pad": 110},
    "scene35": {"path": GEN_V2 / "tex_pigments.jpg",      "polarity": "ivory",      "zoom": (1.02, 1.058), "pan": (-14, 0),  "rot": 0.00, "scrim": "dark"},
    "scene36": {"path": GEN_V2 / "hero_launch_v2.jpg",    "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (8, -12),  "rot": 0.00, "scrim": None},
    "scene37": {"path": GEN_V2 / "hero_launch_v1.jpg",    "polarity": "ivory",      "zoom": (1.00, 1.034), "pan": (-8, -12), "rot": 0.00, "scrim": None},
}

INTRO_CARDS = {
    0:  ("祁连山 · 河西走廊", "Qilian Mountains · Hexi Corridor", "ivory", 801),
    1:  ("酒泉夜光杯", "Luminous Jade Cup", "ivory", 802),
    2:  ("敦煌莫高窟", "Dunhuang Mogao Caves", "near-black", 803),
    3:  ("丝绸之路 · 玉门关", "Silk Road · Yumen Pass", "near-black", 804),
    4:  ("丝绸之路 · 玉门关", "Silk Road · Yumen Pass", "ivory", 804),
    5:  ("丝绸之路 · 玉门关", "Silk Road · Yumen Pass", "near-black", 804),
    6:  ("鸣沙山 · 雅丹地貌", "Mingsha Dunes · Yadan", "ivory", 805),
    7:  ("鸣沙山 · 雅丹地貌", "Mingsha Dunes · Yadan", "ivory", 805),
    8:  ("金塔胡杨林", "Jinta Populus Forest", "near-black", 806),
    9:  ("金塔胡杨林", "Jinta Populus Forest", "ivory", 806),
    10: ("酒泉糊锅 · 酿皮", "Jiuquan Huguo & Niangpi", "ivory", 807),
    11: ("酒泉糊锅 · 酿皮", "Jiuquan Huguo & Niangpi", "ivory", 807),
    12: ("酒泉钟鼓楼", "Bell & Drum Tower", "near-black", 808),
    13: ("酒泉卫星发射中心", "Jiuquan Satellite Launch Center", "ivory", 809),
}


# ============================================================
# Image Helpers, Film Grain & Soft Localized Scrim
# ============================================================
def load_pil_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


def save_pil_rgb(path: Path, arr: np.ndarray, quality: int = 92):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.astype(np.uint8)).save(str(path), quality=quality)


# 12 precomputed monochrome film-grain tiles matching timeline.json (~sigma 2.1)
GRAIN_TILES = []
for g_idx in range(12):
    r_g = np.random.default_rng(23000 + g_idx * 37)
    g_small = r_g.normal(0.0, 2.1, (H // 2, W // 2, 1)).astype(np.float32)
    GRAIN_TILES.append(cv2.resize(g_small, (W, H), interpolation=cv2.INTER_NEAREST)[..., None])


def build_soft_scrim_mask() -> np.ndarray:
    """Barely perceptible localized Gaussian scrim centered behind Part 2 typography (y=460)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - W * 0.5) / 760.0) ** 2 + ((yy - 460.0) / 230.0) ** 2
    return np.exp(-d2)[..., None].astype(np.float32)


SCRIM_MASK = build_soft_scrim_mask()


def apply_soft_scrim(frame: np.ndarray, mode: str) -> np.ndarray:
    if mode is None:
        return frame
    f = frame.astype(np.float32)
    if mode == "light":
        # Gentle lift toward warm parchment cream behind dark ink (max 42%)
        a = SCRIM_MASK * 0.42
        target = np.array([242.0, 237.0, 224.0], dtype=np.float32)[None, None, :]
        return np.clip(f * (1.0 - a) + target * a, 0, 255).astype(np.uint8)
    if mode == "dark":
        # Gentle darkening behind ivory ink (max 48%)
        a = SCRIM_MASK * 0.48
        target = np.array([12.0, 14.0, 18.0], dtype=np.float32)[None, None, :]
        return np.clip(f * (1.0 - a) + target * a, 0, 255).astype(np.uint8)
    return frame


def prepare_scene01_base(raw_sunset: np.ndarray) -> np.ndarray:
    """Create the clean 1920x1080 scene01 image with seamless Gobi gravel foreground."""
    im = Image.fromarray(raw_sunset).resize((2080, 1170), Image.Resampling.LANCZOS)
    raw = np.asarray(im)
    ih, iw = raw.shape[:2]
    x_off = (iw - W) // 2
    y_crop0 = 265
    avail_h = ih - y_crop0
    out = np.zeros((H, W, 3), dtype=np.float32)
    out[:avail_h] = raw[y_crop0:ih, x_off:x_off + W].astype(np.float32)

    need_h = H - avail_h
    gravel_src = raw[890:1170, x_off:x_off + W][:, ::-1].astype(np.float32)
    feather_h = min(110, len(gravel_src) - need_h)
    patch_h = need_h + feather_h
    patch = gravel_src[:patch_h]
    patch = patch * np.linspace(0.92, 0.68, patch_h, dtype=np.float32)[:, None, None]

    y_blend0 = avail_h - feather_h
    alpha = np.linspace(0.0, 1.0, feather_h, dtype=np.float32)[:, None, None]
    out[y_blend0:avail_h] = out[y_blend0:avail_h] * (1.0 - alpha) + patch[:feather_h] * alpha
    out[avail_h:H] = patch[feather_h:]
    return np.clip(out, 0, 255).astype(np.uint8)


def build_image_cache() -> tuple:
    cache = {}
    rng = np.random.default_rng(42)
    for sid, spec in SCENES_V4.items():
        p = spec["path"]
        arr = load_pil_rgb(p)
        if spec.get("is_scene01"):
            scene01_base = prepare_scene01_base(arr)
            overscan = np.asarray(Image.fromarray(scene01_base).resize((2080, 1170), Image.Resampling.LANCZOS))
            cache[sid] = overscan
        else:
            pad = int(spec.get("top_pad", 0))
            if pad > 0:
                base = np.asarray(Image.fromarray(arr).resize((1920, 1080), Image.Resampling.LANCZOS), dtype=np.float32)
                bg_col = np.mean(base[:24, :], axis=(0, 1), dtype=np.float32)
                canvas = np.empty((1080, 1920, 3), dtype=np.float32)
                canvas[:, :] = bg_col
                noise = rng.normal(0.0, 1.8, size=(pad + 64, 1920, 3)).astype(np.float32)
                canvas[:pad] = np.clip(bg_col + noise[:pad], 0.0, 255.0)
                src_h = 1080 - pad
                canvas[pad:] = base[:src_h]
                feather_h = min(64, src_h)
                if feather_h > 0:
                    t = np.linspace(0.0, 1.0, feather_h, dtype=np.float32)[:, None, None]
                    alpha = t * t * (3.0 - 2.0 * t)
                    top_band = np.clip(bg_col + noise[pad:pad + feather_h], 0.0, 255.0)
                    canvas[pad:pad + feather_h] = top_band * (1.0 - alpha) + base[:feather_h] * alpha
                arr = np.clip(canvas, 0.0, 255.0).astype(np.uint8)
            overscan = np.asarray(Image.fromarray(arr).resize((2080, 1170), Image.Resampling.LANCZOS))
            cache[sid] = overscan
    return cache, prepare_scene01_base(load_pil_rgb(SCENES_V4["scene01"]["path"]))


# ============================================================
# Exact film.py Distressed-Ink Curved Bilingual Typography
# ============================================================
def render_distressed_mask(text: str, size: float, font_file: Path, seed: int) -> Image.Image:
    """3x supersampled raster with deterministic film.py ink dropouts & coarse modulation."""
    font = ImageFont.truetype(str(font_file), max(12, round(size * 3)))
    box = font.getbbox(text)
    pad = 24
    mw = max(8, box[2] - box[0] + pad * 2)
    mh = max(8, box[3] - box[1] + pad * 2)
    mask = Image.new("L", (mw, mh), 0)
    ImageDraw.Draw(mask).text((pad - box[0], pad - box[1]), text, font=font, fill=255)
    mask = mask.resize((max(4, round(mw / 3)), max(4, round(mh / 3))), Image.Resampling.LANCZOS)
    a = np.asarray(mask).astype(np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.random(a.shape)
    a *= np.where(noise < 0.018, 0.24, np.where(noise < 0.07, 0.78, 1.0))
    coarse = Image.fromarray(
        rng.integers(185, 255, (max(2, a.shape[0] // 7), max(2, a.shape[1] // 7)), dtype=np.uint8)
    )
    coarse = np.asarray(coarse.resize((a.shape[1], a.shape[0]), Image.Resampling.BICUBIC)) / 255.0
    a *= 0.87 + 0.13 * coarse
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def curve_mask(mask: Image.Image) -> Image.Image:
    """Apply film.py curved baseline: ends lower than center."""
    a = np.asarray(mask).astype(np.float32)
    bend = max(4, round(a.shape[1] * 0.031))
    warped = np.zeros((a.shape[0] + bend, a.shape[1]), dtype=np.float32)
    denom = max(a.shape[1] - 1, 1)
    for x in range(a.shape[1]):
        dy = round(bend * ((2.0 * x / denom - 1.0) ** 2))
        warped[dy:dy + a.shape[0], x] = a[:, x]
    out = Image.fromarray(np.clip(warped, 0, 255).astype(np.uint8))
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def build_bilingual_title_tile(cn_text: str, cn_font: Path, cn_size: float,
                               en_text: str, en_size: float, seed: int,
                               curve: bool, rgb: tuple) -> Image.Image:
    m_cn = render_distressed_mask(cn_text, cn_size, cn_font, seed)
    m_en = render_distressed_mask(en_text, en_size, FONT_GEORGIA, seed + 50)
    gap = max(8, round(m_cn.height * 0.22))
    cw = max(m_cn.width, m_en.width)
    ch = m_cn.height + gap + m_en.height
    combined = Image.new("L", (cw, ch), 0)
    combined.paste(m_cn, ((cw - m_cn.width) // 2, 0))
    combined.paste(m_en, ((cw - m_en.width) // 2, m_cn.height + gap))
    if curve:
        combined = curve_mask(combined)
    rgba = Image.new("RGBA", combined.size, rgb + (0,))
    rgba.putalpha(combined)
    return rgba


def build_all_titles(timeline: dict) -> dict:
    titles = {}
    # Part 1 (Shots 1-14): Centered upper-sky bilingual Jiuquan intro cards
    for i, (cn_text, en_text, pol, seed) in INTRO_CARDS.items():
        rgb = (247, 241, 222) if pol == "ivory" else (26, 25, 22)
        tile = build_bilingual_title_tile(cn_text, FONT_KAITI, 56, en_text, 24, seed, True, rgb)
        x0 = (W - tile.width) // 2
        y0 = 290 - tile.height
        arr = np.asarray(tile)
        titles[i] = (x0, y0, arr[:, :, :3].astype(np.float32), (arr[:, :, 3:4].astype(np.float32) / 255.0))

    # Part 2 (Shots 15-37): Stepped growing curved bilingual calligraphy
    for i, s in enumerate(timeline["shots"]):
        j = s.get("title_index")
        if j is None:
            continue
        spec = s["typography"]
        base_sz = float(spec["font_size"])
        pol = SCENES_V4[s["scene_id"]]["polarity"]
        rgb = (247, 241, 222) if pol == "ivory" else (26, 25, 22)

        if j < 5:        # Shots 15-19
            cn_text, cn_font, en_text = "自 汉 关", FONT_SEAL, "From ancient sands"
        elif j < 10:     # Shots 20-24
            cn_text, cn_font, en_text = "入 烟 火", FONT_LISHU, "in every form"
        elif j < 16:     # Shots 25-30
            cn_text, cn_font, en_text = "越 祁 连", FONT_WEIBEI, "to the stars"
        else:            # Shots 31-37
            cn_text, cn_font, en_text = "向 星 辰", FONT_XINGKAI, "to the stars"

        cn_sz = base_sz * 0.68
        en_sz = base_sz * 0.36
        tile = build_bilingual_title_tile(cn_text, cn_font, cn_sz, en_text, en_sz, 900 + j, True, rgb)
        if tile.width > W * 0.84:
            k = (W * 0.84) / tile.width
            tile = tile.resize((round(tile.width * k), round(tile.height * k)), Image.Resampling.LANCZOS)

        x0 = (W - tile.width) // 2
        y0 = 535 - tile.height
        arr = np.asarray(tile)
        titles[i] = (x0, y0, arr[:, :, :3].astype(np.float32), (arr[:, :, 3:4].astype(np.float32) / 255.0))

    # Closing titles (uncurved)
    c1 = build_bilingual_title_tile("大漠向星辰", FONT_XINGKAI, 88, "From Silk Road to the Stars", 30, 450, False, (247, 241, 225))
    c2 = build_bilingual_title_tile("酒  泉", FONT_KAITI, 108, "Jiuquan · Gansu", 32, 451, False, (247, 241, 225))
    for key, tile in (("closing1", c1), ("closing2", c2)):
        arr = np.asarray(tile)
        titles[key] = (arr[:, :, :3].astype(np.float32), (arr[:, :, 3:4].astype(np.float32) / 255.0))
    return titles


def blend_title(frame: np.ndarray, x0: int, y0: int, rgb: np.ndarray, alpha: np.ndarray):
    th, tw = rgb.shape[:2]
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W, x0 + tw), min(H, y0 + th)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    sx0, sy0 = fx0 - x0, fy0 - y0
    sx1, sy1 = sx0 + (fx1 - fx0), sy0 + (fy1 - fy0)
    roi = frame[fy0:fy1, fx0:fx1].astype(np.float32)
    a = alpha[sy0:sy1, sx0:sx1]
    frame[fy0:fy1, fx0:fx1] = np.clip(roi * (1.0 - a) + rgb[sy0:sy1, sx0:sx1] * a, 0, 255).astype(np.uint8)


# ============================================================
# Frame Rendering (Full-Frame Beat-Synced Motion + Closing)
# ============================================================
def render_fullframe_shot(overscan_arr: np.ndarray, spec: dict, prog: float) -> np.ndarray:
    ih, iw = overscan_arr.shape[:2]
    z0, z1 = spec["zoom"]
    zoom = z0 + (z1 - z0) * prog
    px, py = spec["pan"]
    tx = px * (prog - 0.5)
    ty = py * (prog - 0.5)
    angle = spec["rot"] * (prog - 0.5)

    M = cv2.getRotationMatrix2D((iw * 0.5, ih * 0.58), -angle, zoom)
    M[0, 2] += (W - iw) * 0.5 + tx
    M[1, 2] += (H - ih) * 0.5 + ty
    frame = cv2.warpAffine(overscan_arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
    if spec.get("scrim"):
        frame = apply_soft_scrim(frame, spec["scrim"])
    return frame


def render_closing_frame(scene01_base: np.ndarray, timeline: dict, titles: dict,
                         global_frame: int, f_in_shot: int, total_in_shot: int) -> np.ndarray:
    keys = timeline["closing"]["keyframes"]
    rise = float(np.interp(global_frame, [k["frame"] for k in keys], [k["rise_px"] for k in keys]))
    prog = f_in_shot / max(total_in_shot - 1, 1)
    zoom = 1.0 + 0.025 * prog
    M = cv2.getRotationMatrix2D((W * 0.5, H * 0.72), 0.0, zoom)
    pic = cv2.warpAffine(scene01_base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)

    shift = round(730.0 - rise)
    bg_col = np.mean(pic[:24, :], axis=(0, 1), dtype=np.float32)
    canvas = np.empty((H, W, 3), dtype=np.float32)
    canvas[:] = bg_col

    if 0 <= shift < H:
        h_vis = H - shift
        slice_pic = pic[:h_vis].astype(np.float32)
        feather_h = min(240, h_vis)
        alpha = np.ones((h_vis, 1, 1), dtype=np.float32)
        t_lin = np.linspace(0.0, 1.0, feather_h, dtype=np.float32)
        alpha[:feather_h, 0, 0] = t_lin * t_lin * (3.0 - 2.0 * t_lin)
        canvas[shift:] = bg_col * (1.0 - alpha) + slice_pic * alpha
    elif shift < 0 and -shift < H:
        canvas[:H + shift] = pic[-shift:].astype(np.float32)

    frame = np.clip(canvas + GRAIN_TILES[global_frame % 12] * 0.60, 0, 255).astype(np.uint8)
    t_key = "closing1" if global_frame < timeline["closing"]["switch_frame"] else "closing2"
    rgb, alpha = titles[t_key]
    x0 = (W - rgb.shape[1]) // 2
    y0 = round(456.0 - rise)
    blend_title(frame, x0, y0, rgb, alpha)
    return frame


def render_frame(global_frame: int, timeline: dict, cache: dict, titles: dict, scene01_base: np.ndarray) -> np.ndarray:
    shots = timeline["shots"]
    slot = None
    slot_idx = 0
    for idx, s in enumerate(shots):
        if s["start_frame"] <= global_frame < s["end_frame"]:
            slot = s
            slot_idx = idx
            break
    if slot is None:
        slot = shots[-1]
        slot_idx = len(shots) - 1

    f_in_shot = global_frame - slot["start_frame"]
    n_frames = slot["frames"]
    prog = f_in_shot / max(n_frames - 1, 1)

    if slot["closing"]:
        return render_closing_frame(scene01_base, timeline, titles, global_frame, f_in_shot, n_frames)

    sid = slot["scene_id"]
    frame = render_fullframe_shot(cache[sid], SCENES_V4[sid], prog)
    grain_scale = 0.85 if slot_idx >= 14 else 0.40
    frame = np.clip(frame.astype(np.float32) + GRAIN_TILES[global_frame % 12] * grain_scale, 0, 255).astype(np.uint8)

    if slot_idx in titles:
        x0, y0, rgb, alpha = titles[slot_idx]
        blend_title(frame, x0, y0, rgb, alpha)

    return frame


# ============================================================
# CLI Check, Preview & Full Render
# ============================================================
def run_check() -> int:
    print("=== v4 Preflight Check ===")
    assert TIMELINE_PATH.is_file(), f"Missing {TIMELINE_PATH}"
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    assert timeline["fps"] == FPS and timeline["total_frames"] == TOTAL_FRAMES
    assert len(timeline["shots"]) == 38
    assert timeline["cuts_frames"] == EXPECTED_BOUNDARIES
    print(f"[OK] timeline.json: {FPS}fps, {TOTAL_FRAMES} frames, 38 shots")

    for name, fpath in [
        ("Seal", FONT_SEAL), ("Lishu", FONT_LISHU), ("Weibei", FONT_WEIBEI),
        ("Xingkai", FONT_XINGKAI), ("Kaiti", FONT_KAITI), ("Georgia", FONT_GEORGIA),
    ]:
        assert fpath.is_file(), f"Missing font {name}: {fpath}"
    print("[OK] All 6 calligraphy & serif fonts present")

    assert DEFAULT_AUDIO.is_file(), f"Missing audio: {DEFAULT_AUDIO}"
    print(f"[OK] Reference audio present: {DEFAULT_AUDIO}")

    # Validate title rasterization (uses fonts + timeline without loading images)
    titles = build_all_titles(timeline)
    print(f"[OK] Built {len(titles)} title overlays (Part 1 + Part 2 + Closing)")

    ready, pending = [], []
    for sid in sorted(SCENES_V4.keys()):
        p = SCENES_V4[sid]["path"]
        if p.is_file():
            ready.append((sid, p.name))
        else:
            pending.append((sid, str(p)))
    print(f"[ASSETS] Ready: {len(ready)}/37 | Pending (gen_v4): {len(pending)}/37")
    for sid, p in pending:
        print(f"  PENDING {sid} -> {p}")
    return 0


def build_contact_sheet(shot_paths, out_path: Path):
    cols = 4
    tw, th = 390, 220
    pad_x, pad_y = 10, 32
    rows = math.ceil(len(shot_paths) / cols)
    canvas = Image.new("RGB", (cols * (tw + pad_x) + pad_x, rows * (th + pad_y) + pad_y), (16, 18, 22))
    draw = ImageDraw.Draw(canvas)
    f_lbl = ImageFont.truetype(str(FONT_GEORGIA), 16)
    for i, p in enumerate(shot_paths):
        r, c = divmod(i, cols)
        x = pad_x + c * (tw + pad_x)
        y = pad_y + r * (th + pad_y)
        with Image.open(p) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.text((x + 4, y + th + 4), p.stem, font=f_lbl, fill=(225, 222, 215))
    save_pil_rgb(out_path, np.asarray(canvas), quality=92)
    print("Saved contact sheet:", out_path, flush=True)


def run_preview(timeline: dict, cache: dict, titles: dict, scene01_base: np.ndarray):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)
    shot_paths = []
    for s in timeline["shots"]:
        mid = (s["start_frame"] + s["end_frame"]) // 2
        frame = render_frame(mid, timeline, cache, titles, scene01_base)
        p = PREVIEW_DIR / f"shot{s['shot']:02d}.jpg"
        save_pil_rgb(p, frame, quality=92)
        shot_paths.append(p)
    build_contact_sheet(shot_paths, PREVIEW_DIR / "contact_sheet.jpg")

    for f_idx, name in [(219, "boundary_219"), (399, "boundary_399"), (420, "closing_420"), (501, "closing_501")]:
        fr = render_frame(f_idx, timeline, cache, titles, scene01_base)
        save_pil_rgb(PREVIEW_DIR / f"{name}.jpg", fr, quality=92)
    print("Preview generation complete!", flush=True)


def run_full_render(timeline: dict, cache: dict, titles: dict, scene01_base: np.ndarray, audio_path: Path):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    is_ref_m4a = (audio_path.resolve() == DEFAULT_AUDIO.resolve())
    audio_args = ["-c:a", "copy"] if is_ref_m4a else ["-af", "afade=t=in:st=0:d=0.3,afade=t=out:st=18.58:d=1.5", "-c:a", "aac", "-b:a", "192k"]

    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-i", str(audio_path),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        *audio_args,
        "-t", "20.08",
        "-movflags", "+faststart",
        str(OUT_VIDEO),
    ]
    print(f"Encoding {OUT_VIDEO} ({FPS}fps, {TOTAL_FRAMES} frames) with audio {audio_path.name}...", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    midpoints = {((s["start_frame"] + s["end_frame"]) // 2): s["shot"] for s in timeline["shots"]}
    shot_paths = []
    try:
        for idx in range(TOTAL_FRAMES):
            frame = render_frame(idx, timeline, cache, titles, scene01_base)
            proc.stdin.write(frame.tobytes())
            if idx in midpoints:
                p = PREVIEW_DIR / f"shot{midpoints[idx]:02d}.jpg"
                save_pil_rgb(p, frame, quality=92)
                shot_paths.append(p)
            if idx % 100 == 0:
                print(f"Rendered {idx}/{TOTAL_FRAMES} frames...", flush=True)
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret}")
    except Exception:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        raise

    shot_paths.sort()
    build_contact_sheet(shot_paths, PREVIEW_DIR / "contact_sheet.jpg")
    print("SUCCESS! Saved:", OUT_VIDEO, flush=True)


def main():
    parser = argparse.ArgumentParser(description="Build Jiuquan Hometown Promo v4 (Full-Frame Mixed-Media)")
    parser.add_argument("--check", action="store_true", help="Verify timeline, fonts, audio, and asset readiness")
    parser.add_argument("--preview", action="store_true", help="Render 38-shot contact sheet and boundary previews only")
    parser.add_argument("--audio", type=str, default=None, help="Optional custom audio path")
    args = parser.parse_args()

    if args.check:
        raise SystemExit(run_check())

    missing = [str(v["path"]) for v in SCENES_V4.values() if not v["path"].is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} assets, first: {missing[0]}")

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    assert timeline["fps"] == FPS and timeline["total_frames"] == TOTAL_FRAMES
    assert len(timeline["shots"]) == 38
    assert timeline["cuts_frames"] == EXPECTED_BOUNDARIES

    print("Building v4 full-frame mixed-media cache...", flush=True)
    cache, scene01_base = build_image_cache()
    titles = build_all_titles(timeline)

    if args.preview:
        run_preview(timeline, cache, titles, scene01_base)
    else:
        audio_path = Path(args.audio) if args.audio else DEFAULT_AUDIO
        run_full_render(timeline, cache, titles, scene01_base, audio_path)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Génère 3 stickers animés .tgs (Lottie 60 fps, 512x512, fond transparent, gzip)
conformes aux spécifications officielles Telegram pour le Bot NOC Smart Campus UPL :
  1. noc_radar.tgs : Radar NOC minimaliste cyan/teal qui pulse en boucle
  2. noc_alert.tgs : Onde d'alerte critique rouge épurée
  3. noc_ok.tgs    : Cercle + coche émeraude minimaliste qui s'anime proprement
"""

import gzip
import json
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stickers")
os.makedirs(OUT_DIR, exist_ok=True)


def save_tgs(name: str, lottie: dict):
    path = os.path.join(OUT_DIR, name)
    raw = json.dumps(lottie, separators=(",", ":")).encode("utf-8")
    with gzip.open(path, "wb", compresslevel=9) as f:
        f.write(raw)
    print(f"✓ Sticker .tgs généré : {name} ({os.path.getsize(path)} octets)")


def base_doc(name: str, layers: list, op: int = 120):
    return {
        "v": "5.7.4",
        "fr": 60,
        "ip": 0,
        "op": op,
        "w": 512,
        "h": 512,
        "nm": name,
        "ddd": 0,
        "assets": [],
        "tgs": 1,
        "layers": layers,
    }


def ring_layer(ind: int, nm: str, color: list, stroke_w: float, scale_start: int, scale_end: int, op_start: int, op_end: int, delay: int = 0, dur: int = 90):
    return {
        "ddd": 0,
        "ind": ind,
        "ty": 4,
        "nm": nm,
        "sr": 1,
        "ks": {
            "o": {
                "a": 1,
                "k": [
                    {"t": delay, "s": [op_start], "e": [op_end], "i": {"x": [0.4], "y": [1]}, "o": {"x": [0.2], "y": [0]}},
                    {"t": delay + dur, "s": [op_end]},
                ],
            },
            "r": {"a": 0, "k": 0},
            "p": {"a": 0, "k": [256, 256, 0]},
            "a": {"a": 0, "k": [0, 0, 0]},
            "s": {
                "a": 1,
                "k": [
                    {"t": delay, "s": [scale_start, scale_start, 100], "e": [scale_end, scale_end, 100], "i": {"x": [0.2, 0.2, 0.2], "y": [1, 1, 1]}, "o": {"x": [0.2, 0.2, 0.2], "y": [0, 0, 0]}},
                    {"t": delay + dur, "s": [scale_end, scale_end, 100]},
                ],
            },
        },
        "ao": 0,
        "shapes": [
            {
                "ty": "gr",
                "it": [
                    {"ty": "el", "p": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [360, 360]}, "nm": "Circle"},
                    {"ty": "st", "c": {"a": 0, "k": color}, "o": {"a": 0, "k": 100}, "w": {"a": 0, "k": stroke_w}, "lc": 2, "lj": 2, "nm": "Stroke"},
                    {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [100, 100]}, "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}},
                ],
                "nm": "Ring",
            }
        ],
        "ip": 0,
        "op": 120,
        "st": 0,
    }


def center_dot(ind: int, color: list, size: int = 64):
    return {
        "ddd": 0,
        "ind": ind,
        "ty": 4,
        "nm": "Core",
        "sr": 1,
        "ks": {
            "o": {"a": 0, "k": 100},
            "r": {"a": 0, "k": 45},
            "p": {"a": 0, "k": [256, 256, 0]},
            "a": {"a": 0, "k": [0, 0, 0]},
            "s": {
                "a": 1,
                "k": [
                    {"t": 0, "s": [95, 95, 100], "e": [112, 112, 100], "i": {"x": [0.5, 0.5, 0.5], "y": [1, 1, 1]}, "o": {"x": [0.5, 0.5, 0.5], "y": [0, 0, 0]}},
                    {"t": 60, "s": [112, 112, 100], "e": [95, 95, 100], "i": {"x": [0.5, 0.5, 0.5], "y": [1, 1, 1]}, "o": {"x": [0.5, 0.5, 0.5], "y": [0, 0, 0]}},
                    {"t": 120, "s": [95, 95, 100]},
                ],
            },
        },
        "ao": 0,
        "shapes": [
            {
                "ty": "gr",
                "it": [
                    {"ty": "rc", "p": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [size, size]}, "r": {"a": 0, "k": 10}, "nm": "Diamond"},
                    {"ty": "fl", "c": {"a": 0, "k": color}, "o": {"a": 0, "k": 100}, "nm": "Fill"},
                    {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [100, 100]}, "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}},
                ],
                "nm": "DiamondGroup",
            }
        ],
        "ip": 0,
        "op": 120,
        "st": 0,
    }


def build_all():
    # 1. noc_radar.tgs (Teal/Cyan minimalist NOC radar)
    teal = [0.08, 0.72, 0.65, 1]
    cyan = [0.22, 0.74, 0.97, 1]
    save_tgs("noc_radar.tgs", base_doc("noc_radar", [
        center_dot(1, teal, 58),
        ring_layer(2, "StaticOrbit", [0.08, 0.72, 0.65, 1], 8, 62, 62, 45, 45, 0, 120),
        ring_layer(3, "Pulse1", cyan, 10, 28, 118, 95, 0, 0, 95),
        ring_layer(4, "Pulse2", teal, 8, 28, 118, 85, 0, 40, 80),
    ]))

    # 2. noc_alert.tgs (Red minimalist critical pulse)
    red = [0.94, 0.27, 0.27, 1]
    amber = [0.98, 0.45, 0.09, 1]
    save_tgs("noc_alert.tgs", base_doc("noc_alert", [
        center_dot(1, red, 68),
        ring_layer(2, "AlertRing1", red, 14, 30, 125, 100, 0, 0, 60),
        ring_layer(3, "AlertRing2", amber, 10, 30, 125, 90, 0, 30, 60),
        ring_layer(4, "AlertRing3", red, 14, 30, 125, 100, 0, 60, 60),
    ]))

    # 3. noc_ok.tgs (Emerald minimalist circle + check trace)
    emerald = [0.06, 0.73, 0.51, 1]
    check_layer = {
        "ddd": 0,
        "ind": 1,
        "ty": 4,
        "nm": "Check",
        "sr": 1,
        "ks": {
            "o": {"a": 0, "k": 100},
            "r": {"a": 0, "k": 0},
            "p": {"a": 0, "k": [256, 256, 0]},
            "a": {"a": 0, "k": [0, 0, 0]},
            "s": {"a": 0, "k": [100, 100, 100]},
        },
        "ao": 0,
        "shapes": [
            {
                "ty": "gr",
                "it": [
                    {
                        "ty": "sh",
                        "ks": {
                            "a": 0,
                            "k": {
                                "i": [[0, 0], [0, 0], [0, 0]],
                                "o": [[0, 0], [0, 0], [0, 0]],
                                "v": [[-78, 6], [-20, 64], [86, -54]],
                                "c": False,
                            },
                        },
                        "nm": "CheckPath",
                    },
                    {"ty": "st", "c": {"a": 0, "k": emerald}, "o": {"a": 0, "k": 100}, "w": {"a": 0, "k": 24}, "lc": 2, "lj": 2, "nm": "Stroke"},
                    {
                        "ty": "tm",
                        "s": {"a": 0, "k": 0},
                        "e": {
                            "a": 1,
                            "k": [
                                {"t": 15, "s": [0], "e": [100], "i": {"x": [0.2], "y": [1]}, "o": {"x": [0.2], "y": [0]}},
                                {"t": 55, "s": [100]},
                            ],
                        },
                        "o": {"a": 0, "k": 0},
                        "nm": "Trim",
                    },
                    {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [100, 100]}, "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}},
                ],
                "nm": "CheckGroup",
            }
        ],
        "ip": 0,
        "op": 120,
        "st": 0,
    }
    save_tgs("noc_ok.tgs", base_doc("noc_ok", [
        check_layer,
        ring_layer(2, "OkHalo", emerald, 14, 72, 82, 95, 70, 0, 50),
        ring_layer(3, "OkPulse", emerald, 8, 75, 118, 65, 0, 20, 75),
    ]))


if __name__ == "__main__":
    build_all()

# -*- coding: utf-8 -*-
r"""
美术课件素材自动取色与氛围分析脚本（art-courseware-visual-director 2.0 配套工具）

功能：
1. 遍历指定素材目录下的图片（.jpg / .jpeg / .png / .webp）；
2. 使用 Pillow 中位切分量化（quantize）提取每张图和全局合集的主色；
3. 计算平均亮度、平均饱和度、冷暖色温倾向，以及每张图尺寸与宽高比；
4. 按 60-30-10 配色纪律输出推荐候选色板（60% 中性底面、30% 结构墨色、10% 高辨识度点缀色）。

用法：
  python scripts/analyze_assets.py "<素材目录>" [--max-images 8] [--json]
r"""
import argparse
import colorsys
import json
import os
import sys
from collections import Counter

try:
    from PIL import Image
except ImportError:
    print(
        "错误：当前 Python 环境未安装 Pillow（PIL）。\n"
        "请先安装依赖后重试：\n"
        "  pip install -r requirements.txt\n"
        '  python scripts/analyze_assets.py "<素材目录>"',
        file=sys.stderr,
    )
    sys.exit(2)

SUPPORTED_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def rgb_to_hsl_tuple(rgb):
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360.0, s, l


def calc_luminance(rgb):
    # 相对亮度近似（用于明暗判断与对比度参考）
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def color_distance(c1, c2):
    return ((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2) ** 0.5


def color_temperature_score(rgb):
    # 正值偏暖，负值偏冷
    return (rgb[0] - rgb[2]) / 255.0


def extract_palette(img, n_colors=8):
    thumb = img.convert("RGB").copy()
    thumb.thumbnail((160, 160))
    quantized = thumb.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette() or []
    counts = quantized.getcolors() or []
    total = sum(c for c, _ in counts) or 1

    items = []
    for count, idx in sorted(counts, key=lambda x: x[0], reverse=True):
        base = idx * 3
        if base + 2 >= len(palette):
            continue
        rgb = (palette[base], palette[base + 1], palette[base + 2])
        h, s, l = rgb_to_hsl_tuple(rgb)
        items.append(
            {
                "hex": rgb_to_hex(rgb),
                "rgb": list(rgb),
                "ratio": round(count / total, 4),
                "hsl": [round(h, 1), round(s, 3), round(l, 3)],
                "lum": round(calc_luminance(rgb), 3),
            }
        )
    return items


def dedupe_colors(items, min_dist=36, limit=12):
    picked = []
    for item in items:
        if all(color_distance(item["rgb"], p["rgb"]) >= min_dist for p in picked):
            picked.append(item)
            if len(picked) >= limit:
                break
    return picked


def recommend_60_30_10(global_items, avg_lum):
    # 60% 主导中性背景候选：低饱和度（s <= 0.34），依据整体亮度倾向选浅底或暗底
    neutral_candidates = [c for c in global_items if c["hsl"][1] <= 0.38]
    if avg_lum >= 0.45:
        bg_pool = sorted(
            neutral_candidates or global_items,
            key=lambda c: (c["lum"] * 0.7 + (1 - c["hsl"][1]) * 0.3 + c["ratio"] * 0.2),
            reverse=True,
        )
    else:
        bg_pool = sorted(
            neutral_candidates or global_items,
            key=lambda c: ((1 - c["lum"]) * 0.7 + (1 - c["hsl"][1]) * 0.3 + c["ratio"] * 0.2),
            reverse=True,
        )
    bg_color = bg_pool[0] if bg_pool else {"hex": "#F5F2EB", "rgb": [245, 242, 235], "ratio": 0.6}

    # 30% 结构/墨色候选：与背景明暗反差最大、且偏稳重
    struct_pool = sorted(
        global_items,
        key=lambda c: (abs(c["lum"] - bg_color["lum"]) * 0.8 + (1 - c["hsl"][1]) * 0.25),
        reverse=True,
    )
    struct_colors = []
    for c in struct_pool:
        if color_distance(c["rgb"], bg_color["rgb"]) >= 45:
            if all(color_distance(c["rgb"], s["rgb"]) >= 36 for s in struct_colors):
                struct_colors.append(c)
        if len(struct_colors) >= 2:
            break

    # 10% 高辨识度点缀色：中高饱和度、避免过暗/过灰/过白噪点
    accent_pool = [
        c
        for c in global_items
        if c["hsl"][1] >= 0.28 and 0.16 <= c["lum"] <= 0.86
    ]
    accent_pool.sort(
        key=lambda c: (c["hsl"][1] * 0.65 + min(c["ratio"] * 4, 0.45) + abs(c["lum"] - 0.5) * -0.15),
        reverse=True,
    )
    accent_colors = []
    for c in accent_pool:
        if color_distance(c["rgb"], bg_color["rgb"]) < 40:
            continue
        if all(color_distance(c["rgb"], a["rgb"]) >= 42 for a in accent_colors):
            accent_colors.append(c)
        if len(accent_colors) >= 4:
            break

    return {
        "dominant_60": {
            "role": "60% 主导中性底面",
            "hex": bg_color["hex"],
            "rgb": bg_color["rgb"],
        },
        "structure_30": [
            {
                "role": "30% 主体结构/墨色" if idx == 0 else "30% 次级辅助边框色",
                "hex": c["hex"],
                "rgb": c["rgb"],
            }
            for idx, c in enumerate(struct_colors)
        ],
        "accent_10": [
            {
                "role": f"10% 点缀候选 {idx + 1}",
                "hex": c["hex"],
                "rgb": c["rgb"],
                "saturation": c["hsl"][1],
                "hue": c["hsl"][0],
            }
            for idx, c in enumerate(accent_colors)
        ],
    }


def analyze_directory(target_dir, max_images=8):
    if not os.path.isdir(target_dir):
        raise FileNotFoundError(f"未找到素材目录: {target_dir}")

    files = [
        f
        for f in sorted(os.listdir(target_dir))
        if os.path.splitext(f)[1].lower() in SUPPORTED_EXTS
        and os.path.isfile(os.path.join(target_dir, f))
    ]
    if not files:
        raise RuntimeError(f"目录内没有受支持的图片文件（{', '.join(SUPPORTED_EXTS)}）: {target_dir}")

    selected_files = files[:max_images]
    image_reports = []
    bucket_weights = Counter()
    lum_samples = []
    sat_samples = []
    temp_samples = []

    for fname in selected_files:
        fpath = os.path.join(target_dir, fname)
        with Image.open(fpath) as img:
            w, h = img.size
            aspect = round(w / h, 2) if h else 1.0
            orientation = "横幅" if aspect > 1.15 else ("竖幅" if aspect < 0.85 else "方图")
            palette = extract_palette(img, n_colors=8)

            # 全局统计采样
            small = img.convert("RGB").copy()
            small.thumbnail((96, 96))
            pixels = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())
            if pixels:
                step = max(1, len(pixels) // 400)
                sampled = pixels[::step]
                lum_samples.append(sum(calc_luminance(p) for p in sampled) / len(sampled))
                sat_samples.append(sum(rgb_to_hsl_tuple(p)[1] for p in sampled) / len(sampled))
                temp_samples.append(sum(color_temperature_score(p) for p in sampled) / len(sampled))

            # 将量化主色按权重汇入全局桶（按 12 步长聚合近色）
            for item in palette:
                r, g, b = item["rgb"]
                key = (min(255, round(r / 12) * 12), min(255, round(g / 12) * 12), min(255, round(b / 12) * 12))
                bucket_weights[key] += item["ratio"]

            image_reports.append(
                {
                    "filename": fname,
                    "size": f"{w}x{h}",
                    "width": w,
                    "height": h,
                    "aspect_ratio": aspect,
                    "orientation": orientation,
                    "palette": palette[:5],
                }
            )

    total_w = sum(bucket_weights.values()) or 1.0
    raw_global = []
    for rgb, wt in bucket_weights.most_common(48):
        h, s, l = rgb_to_hsl_tuple(rgb)
        raw_global.append(
            {
                "hex": rgb_to_hex(rgb),
                "rgb": list(rgb),
                "ratio": round(wt / total_w, 4),
                "hsl": [round(h, 1), round(s, 3), round(l, 3)],
                "lum": round(calc_luminance(rgb), 3),
            }
        )
    global_palette = dedupe_colors(raw_global, min_dist=28, limit=12)

    avg_lum = round(sum(lum_samples) / len(lum_samples), 3) if lum_samples else 0.5
    avg_sat = round(sum(sat_samples) / len(sat_samples), 3) if sat_samples else 0.3
    avg_temp = round(sum(temp_samples) / len(temp_samples), 3) if temp_samples else 0.0

    mood_polarity = "亮调" if avg_lum >= 0.58 else ("暗调" if avg_lum <= 0.38 else "中性明度")
    mood_sat = "高饱和波普" if avg_sat >= 0.38 else ("素雅低饱和" if avg_sat <= 0.2 else "适中彩度")
    mood_temp = "偏暖" if avg_temp >= 0.05 else ("偏冷" if avg_temp <= -0.05 else "冷暖均衡")

    recommended = recommend_60_30_10(global_palette, avg_lum)

    return {
        "directory": os.path.abspath(target_dir),
        "total_images_found": len(files),
        "analyzed_images": len(selected_files),
        "atmosphere": {
            "avg_luminance": avg_lum,
            "avg_saturation": avg_sat,
            "avg_temperature": avg_temp,
            "polarity": mood_polarity,
            "saturation_style": mood_sat,
            "temperature_style": mood_temp,
        },
        "recommended_60_30_10": recommended,
        "global_palette": global_palette,
        "images": image_reports,
    }


def print_human_summary(result):
    atm = result["atmosphere"]
    rec = result["recommended_60_30_10"]
    print("=" * 64)
    print(f"素材取色与氛围分析报告 | 目录：{result['directory']}")
    print(f"共发现图片 {result['total_images_found']} 张，本次采样分析 {result['analyzed_images']} 张")
    print("=" * 64)
    print(
        f"整体氛围：{atm['polarity']}（亮度 {atm['avg_luminance']}） | "
        f"{atm['saturation_style']}（饱和度 {atm['avg_saturation']}） | "
        f"{atm['temperature_style']}（色温 {atm['avg_temperature']:+.3f}）"
    )
    print("\n【60-30-10 推荐候选色板】")
    print(f"  - {rec['dominant_60']['role']}: {rec['dominant_60']['hex']}  RGB{tuple(rec['dominant_60']['rgb'])}")
    for item in rec["structure_30"]:
        print(f"  - {item['role']}: {item['hex']}  RGB{tuple(item['rgb'])}")
    for item in rec["accent_10"]:
        print(
            f"  - {item['role']}: {item['hex']}  RGB{tuple(item['rgb'])}  "
            f"(色相 {item['hue']}° / 饱和度 {item['saturation']})"
        )

    print("\n【全局量化主色（去重前 10）】")
    for c in result["global_palette"][:10]:
        print(f"  - {c['hex']}  占比 {c['ratio']*100:4.1f}%  亮度 {c['lum']:.2f}  饱和度 {c['hsl'][1]:.2f}")

    print("\n【单图尺寸、版式与代表色】")
    for img in result["images"]:
        top_hex = " ".join(p["hex"] for p in img["palette"][:4])
        print(f"  - {img['filename']} [{img['size']} | {img['orientation']} {img['aspect_ratio']}] -> {top_hex}")
    print("=" * 64)


def main():
    parser = argparse.ArgumentParser(description="美术课件素材自动取色与氛围分析")
    parser.add_argument("directory", help="素材图片目录路径")
    parser.add_argument("--max-images", type=int, default=8, help="最多分析图片数量（默认 8）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")
    args = parser.parse_args()

    result = analyze_directory(args.directory, max_images=max(1, args.max_images))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human_summary(result)


if __name__ == "__main__":
    main()

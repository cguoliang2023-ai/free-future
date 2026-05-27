from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def radial_background(width, height):
    img = Image.new("RGB", (width, height), "#061b23")
    px = img.load()
    anchors = [
        (width * 0.18, height * 0.25, (0, 104, 112), 1.0),
        (width * 0.72, height * 0.36, (24, 155, 139), 0.78),
        (width * 0.52, height * 0.80, (113, 160, 92), 0.54),
    ]
    for y in range(height):
        for x in range(width):
            base = [6, 27, 35]
            for ax, ay, color, strength in anchors:
                d = math.sqrt((x - ax) ** 2 + (y - ay) ** 2)
                v = max(0, 1 - d / (width * 0.72)) ** 2 * strength
                for i in range(3):
                    base[i] = int(base[i] * (1 - v) + color[i] * v)
            px[x, y] = tuple(base)
    return img


def draw_energy_field(draw, width, height):
    random.seed(42)
    for i in range(130):
        x = random.randint(int(width * 0.35), width + 120)
        y = random.randint(-60, height + 60)
        r = random.randint(2, 8)
        color = random.choice([(127, 225, 217, 150), (255, 255, 255, 90), (213, 154, 50, 110)])
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)

    for i in range(11):
        points = []
        phase = i * 0.72
        for t in range(0, 260):
            x = width * 0.43 + t * width * 0.0026
            y = height * (0.2 + i * 0.058) + math.sin(t * 0.055 + phase) * 22
            points.append((x, y))
        color = (116, 220, 212, 80 if i % 2 else 120)
        draw.line(points, fill=color, width=2)


def hero():
    width, height = 1800, 1120
    img = radial_background(width, height).convert("RGBA")
    field = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(field)
    draw_energy_field(draw, width, height)

    membrane = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    md = ImageDraw.Draw(membrane)
    for offset, alpha in [(0, 210), (24, 90), (-24, 70)]:
        points = []
        for t in range(0, height + 120, 8):
            x = width * 0.58 + math.sin(t * 0.012) * 70 + offset
            points.append((x, t - 60))
        md.line(points, fill=(179, 243, 236, alpha), width=10 if offset == 0 else 3)
    for r, alpha in [(145, 120), (225, 70), (330, 34)]:
        md.ellipse((width * 0.58 - r, height * 0.43 - r, width * 0.58 + r, height * 0.43 + r), outline=(139, 225, 217, alpha), width=3)

    field = field.filter(ImageFilter.GaussianBlur(0.35))
    img.alpha_composite(field)
    img.alpha_composite(membrane)

    label = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ld = ImageDraw.Draw(label)
    ld.text((width * 0.63, height * 0.39), "SOE", font=font(94, True), fill=(235, 255, 252, 220))
    ld.text((width * 0.635, height * 0.50), "Singlet Oxygen Energy", font=font(28), fill=(180, 235, 229, 190))
    img.alpha_composite(label)
    img.convert("RGB").save(ASSETS / "hero-soe.png", quality=92)


def tech_pathway():
    width, height = 1200, 820
    img = Image.new("RGB", (width, height), "#f7fbfa")
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle((58, 58, width - 58, height - 58), radius=22, fill="#ffffff", outline="#d7e4e0", width=2)
    draw.text((88, 88), "SOE 氧能量空间系统技术路径", font=font(34, True), fill="#10212b")
    draw.text((90, 135), "水活化 · 自由基簇 · 塑氧门控 · 生物有效氧", font=font(20), fill="#60717a")

    nodes = [
        (180, 380, "水溶性因子", "受控水流活化"),
        (430, 380, "SRR 自由基簇", "复合氧化反应"),
        (680, 380, "塑氧门控", "浓度与速率控制"),
        (930, 380, "SOE 输出", "空气 / 水 / 空间覆盖"),
    ]

    for idx, (x, y, title, sub) in enumerate(nodes):
        fill = ["#e8f6f4", "#ddf1ed", "#eff4e7", "#fff4df"][idx]
        outline = ["#36c3bb", "#007c78", "#7aa95c", "#d59a32"][idx]
        draw.rounded_rectangle((x - 102, y - 86, x + 102, y + 86), radius=18, fill=fill, outline=outline, width=3)
        draw.text((x - 72, y - 30), title, font=font(24, True), fill="#10212b")
        draw.text((x - 68, y + 12), sub, font=font(17), fill="#60717a")
        if idx < len(nodes) - 1:
            draw.line((x + 112, y, nodes[idx + 1][0] - 112, y), fill="#007c78", width=4)
            ax = nodes[idx + 1][0] - 112
            draw.polygon([(ax, y), (ax - 15, y - 9), (ax - 15, y + 9)], fill="#007c78")

    for angle in range(0, 360, 18):
        cx, cy = 930, 380
        x = cx + math.cos(math.radians(angle)) * 145
        y = cy + math.sin(math.radians(angle)) * 145
        draw.line((cx, cy, x, y), fill="#b8ddd8", width=1)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#36c3bb")

    foot = [
        ("矿化分解", "VOCs / 恶臭 / 有机污染"),
        ("广谱消杀", "细菌 / 霉菌 / 病原体"),
        ("健康赋能", "富氧水 / 空气养生 / 高原场景"),
    ]
    for i, (title, sub) in enumerate(foot):
        x = 160 + i * 340
        draw.rounded_rectangle((x, 620, x + 270, 710), radius=12, fill="#10212b")
        draw.text((x + 24, 640), title, font=font(22, True), fill="#ffffff")
        draw.text((x + 24, 674), sub, font=font(16), fill="#c8d9d6")

    img.save(ASSETS / "tech-pathway.png", quality=94)


if __name__ == "__main__":
    hero()
    tech_pathway()
    print(f"Generated assets in {ASSETS}")

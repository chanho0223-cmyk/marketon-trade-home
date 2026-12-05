#!/usr/bin/env python3
"""마켓온 트레이드(MARKETON TRADE) 아이콘·스플래시 에셋 생성.

원본 (사용자 제공):
  attachments/2026-12-05/4955-...jpg  홈 아이콘
  attachments/2026-12-05/4954-...jpg  앱 시작 화면

실행:  python3 scripts/make-assets.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "attachments" / "2026-12-05"
ICON_SRC = SRC / "4955-4e3486fa2db14424b318cba65a8e5a84.jpg"
SPLASH_SRC = SRC / "4954-f870b23c6d734101bf0a6dc1848302d1.jpg"
OUT = ROOT / "assets" / "img"
NAVY = (2, 11, 38)  # #020B26


def square_badge(src: Image.Image, radius_ratio: float = 0.2225) -> Image.Image:
    """둥근 모서리 밖의 흰 여백을 딥 네이비로 채워 꽉 찬 정사각형으로 만든다."""
    src = src.convert("RGB")
    size = src.size[0]
    ss = 4
    mask = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * ss - 1, size * ss - 1),
        radius=int(size * ss * radius_ratio),
        fill=255,
    )
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGB", (size, size), NAVY)
    out.paste(src, (0, 0), mask)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    badge = square_badge(Image.open(ICON_SRC))

    # PWA / 브라우저 아이콘 (여백 없이 꽉 차게)
    for size, name in [
        (512, "icon-512.png"),
        (192, "icon-192.png"),
        (180, "icon-180.png"),   # apple-touch-icon
        (64, "favicon.png"),
    ]:
        badge.resize((size, size), Image.LANCZOS).save(OUT / name, optimize=True)

    # 마스커블: 안드로이드가 원형/스퀘어클로 잘라도 로고가 살아 있도록 80% 배치,
    # 배경은 아이콘 자체를 크게 흐린 톤으로 채워 이음새 없이 이어지게 한다.
    size = 512
    backdrop = badge.resize((48, 48), Image.LANCZOS).resize((size, size), Image.BICUBIC)
    backdrop = backdrop.filter(ImageFilter.GaussianBlur(radius=26))
    inner = int(size * 0.80)
    offset = (size - inner) // 2
    canvas = backdrop.copy()
    canvas.paste(badge.resize((inner, inner), Image.LANCZOS), (offset, offset))
    canvas.save(OUT / "icon-maskable-512.png", optimize=True)

    # 스플래시: 세로 원본을 폰 화면용 WebP로 최적화 (2x 밀도까지 커버)
    splash = Image.open(SPLASH_SRC).convert("RGB")
    w, h = splash.size
    for width, name in [(900, "splash.webp"), (560, "splash-small.webp")]:
        img = splash.resize((width, round(h * width / w)), Image.LANCZOS)
        img.save(OUT / name, "WEBP", quality=82, method=6)
    print("saved to", OUT)


if __name__ == "__main__":
    main()

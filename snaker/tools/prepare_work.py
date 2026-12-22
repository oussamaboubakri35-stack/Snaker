"""Copy and compress portfolio media from ../rimontada and ../nextedge-video
into public/work/ so the site serves light web files.

    python3 tools/prepare_work.py      (needs Pillow and ffmpeg)

Images are resized and saved as WebP; reels are re-encoded for the web and
get a poster frame. Re-run it after changing any source project.
"""
import os
import subprocess
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
REPO = os.path.dirname(SITE)
OUT = os.path.join(SITE, "public", "work")
RIM = os.path.join(REPO, "rimontada")
NXT = os.path.join(REPO, "nextedge-video")
LOGOS = os.path.join(REPO, "logos")
LOGO_SLUGS = ["rimontada", "medina-roast", "fade-district", "sahel-athletic"]


def img(src, dst, max_side=1600, quality=82, bg=None):
    im = ImageOps.exif_transpose(Image.open(src))
    if bg and im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        base = Image.new("RGBA", im.size, bg)
        base.alpha_composite(im)
        im = base
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    path = os.path.join(OUT, dst)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    keep_alpha = im.mode == "RGBA" and not bg
    im.convert("RGBA" if keep_alpha else "RGB").save(path, "WEBP", quality=quality, method=6)
    print(f"{dst:44s} {im.size[0]}x{im.size[1]}  {os.path.getsize(path)//1024} KB")


def reel(src, name, poster_at):
    vid = os.path.join(OUT, "reels", name + ".mp4")
    jpg = os.path.join(OUT, "reels", name + ".jpg")
    os.makedirs(os.path.dirname(vid), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                    "-vf", "scale=720:-2", "-c:v", "libx264", "-profile:v", "high",
                    "-crf", "23", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", vid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(poster_at), "-i", src,
                    "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "4", jpg], check=True)
    print(f"reels/{name}.mp4  {os.path.getsize(vid)//1024} KB")


def identity_cover():
    """A 16:10 card cover: the badge next to the horizontal lockup on coal."""
    W, H = 1600, 1000
    base = Image.new("RGBA", (W, H), "#0E0B09")
    badge = Image.open(f"{RIM}/logo/emblem.png").convert("RGBA")
    badge.thumbnail((640, 640), Image.LANCZOS)
    base.alpha_composite(badge, (110, (H - badge.size[1]) // 2))
    lock = Image.open(f"{RIM}/logo/lockup_arabic_on_black.png").convert("RGBA")
    lock.thumbnail((700, 460), Image.LANCZOS)
    base.alpha_composite(lock, (820, (H - lock.size[1]) // 2))
    path = os.path.join(OUT, "rimontada", "identity_cover.webp")
    base.convert("RGB").save(path, "WEBP", quality=84, method=6)
    print(f"rimontada/identity_cover.webp  {os.path.getsize(path)//1024} KB")


def main():
    # Rimontada: identity
    img(f"{RIM}/logo/emblem.png", "rimontada/emblem.webp", 1200, bg="#0E0B09")
    img(f"{RIM}/logo/icon_on_black.png", "rimontada/icon.webp", 1000)
    img(f"{RIM}/logo/lockup_horizontal_on_black.png", "rimontada/lockup.webp", 1600)
    img(f"{RIM}/logo/lockup_arabic_on_black.png", "rimontada/lockup_ar.webp", 1200)
    img(f"{RIM}/logo/wordmark_on_black.png", "rimontada/wordmark.webp", 1400)
    img(f"{RIM}/rimontada_brand_board.jpg", "rimontada/brand_board.webp", 1800)
    # Rimontada: signage and mockups
    img(f"{RIM}/signage/fascia.png", "rimontada/fascia.webp", 2400)
    img(f"{RIM}/signage/menu_panel.png", "rimontada/menu_panel.webp", 1400)
    img(f"{RIM}/signage/wall_poster.png", "rimontada/wall_poster.webp", 1000)
    img(f"{RIM}/photos/storefront_front.jpg", "rimontada/storefront_before.webp", 1600)
    img(f"{RIM}/mockups/storefront_after.jpg", "rimontada/storefront_after.webp", 1600)
    img(f"{RIM}/photos/interior_wall.jpg", "rimontada/interior_before.webp", 1400)
    img(f"{RIM}/mockups/interior_after.jpg", "rimontada/interior_after.webp", 1400)
    # Rimontada: packaging renders
    img(f"{RIM}/packaging/packaging_hero.png", "rimontada/packaging_hero.webp", 1600)
    img(f"{RIM}/packaging/packaging_bag.png", "rimontada/packaging_bag.webp", 1200)
    img(f"{RIM}/packaging/packaging_lid.png", "rimontada/packaging_lid.webp", 1600)
    identity_cover()
    # NEXT EDGE
    img(f"{NXT}/assets/logo_original.jpg", "nextedge/logo.webp", 1200)
    img(f"{NXT}/storyboard.jpg", "nextedge/storyboard.webp", 1600)
    # Logo concepts
    for slug in LOGO_SLUGS:
        img(f"{LOGOS}/{slug}/board.png", f"logos/{slug}/board.webp", 1600, quality=86)
        img(f"{LOGOS}/{slug}/mark.png", f"logos/{slug}/mark.webp", 900, quality=86)
        img(f"{LOGOS}/{slug}/lockup_light.png", f"logos/{slug}/lockup_light.webp", 1600, quality=86)
        img(f"{LOGOS}/{slug}/stacked_dark.png", f"logos/{slug}/stacked_dark.webp", 1200, quality=86)
    # Reels
    reel(f"{RIM}/reels/rimontada_brand_reel.mp4", "rimontada_brand", 4.2)
    reel(f"{RIM}/reels/rimontada_menu_reel.mp4", "rimontada_menu", 3.2)
    reel(f"{NXT}/build/nextedge_brand_reel.mp4", "nextedge_brand", 4.0)


if __name__ == "__main__":
    main()


from pathlib import Path
from PIL import Image

folder = Path(
    r"D:\GConnect\backend\apps\accounts\static\accounts\images"
)

files = [
    "federal.jpg",
    "punjab.jpg",
    "kp.jpg",
    "sindh.jpg",
    "balochistan.jpg",
]

for filename in files:
    source = folder / filename
    destination = folder / f"{source.stem}.webp"

    with Image.open(source) as img:
        img.thumbnail((1200, 900), Image.Resampling.LANCZOS)

        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")

        img.save(
            destination,
            "WEBP",
            quality=82,
            method=6
        )

    original_size = source.stat().st_size / 1024 / 1024
    optimized_size = destination.stat().st_size / 1024

    print(f"{filename} -> {destination.name}")
    print(f"Original: {original_size:.2f} MB")
    print(f"Optimized: {optimized_size:.2f} KB")
    print("-" * 35)

print("All five photographs optimized successfully.")

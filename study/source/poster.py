"""Crop the traced bell. All positions in pixels."""
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent.parent
im=Image.open(root/'one.png')
im.crop((65,554,649,861)).resize((1200,630),Image.Resampling.LANCZOS).save(root/'poster.png')

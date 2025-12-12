import cairosvg
from PIL import Image
import numpy as np
from pathlib import Path
import io
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CLASS_MAP = {
    "light-can": 0, "light-2x4": 1, "light-wall": 2,
    "power-duplex": 3, "power-duplex-gfci": 4, "power-quad": 5,
    "power-switch": 6, "power-switch-3way": 7, 
    "power-switch-dimmer": 8, "power-box-junction": 9,
}

SCALE_CONFIG = {
    "light-can": 48, "light-2x4": 80, "light-wall": 48,
    "power-duplex": 85, "power-duplex-gfci": 85, "power-quad": 110,
    "power-switch": 50, "power-switch-3way": 50, 
    "power-switch-dimmer": 50, "power-box-junction": 80,
}

def svg_to_png_transparent(svg_path, output_path, target_width):
    """
    Convert SVG to RGBA PNG with intelligent scaling.
    
    Algorithm:
    1. Render SVG at 2x target resolution (for anti-aliasing)
    2. Convert to RGBA
    3. Resize with LANCZOS for quality
    4. Save with PNG transparency
    """
    try:
        logger.info(f"Converting {svg_path.name}...")
        
        # Render at 2x resolution for better quality
        png_bytes = io.BytesIO()
        cairosvg.svg2png(
            url=str(svg_path),
            write_to=png_bytes,
            output_width=target_width * 3
        )
        png_bytes.seek(0)
        
        # Open as RGBA to preserve transparency
        img = Image.open(png_bytes).convert("RGBA")
        
        # Maintain aspect ratio
        ratio = target_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
        
        # Save
        img.save(output_path, "PNG")
        logger.info(f"✓ {svg_path.name} → {output_path.name} ({target_width}px)")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Failed: {svg_path.name} - {e}")
        return False

def verify_pngs(output_dir):
    """Verify all PNGs are valid."""
    for png_file in Path(output_dir).glob("*.png"):
        img = Image.open(png_file)
        assert img.mode == "RGBA", f"{png_file} is not RGBA"
        assert img.width > 0 and img.height > 0, f"{png_file} has 0 dimension"
    
    logger.info(f"✓ Verified {len(list(Path(output_dir).glob('*.png')))} PNGs")

def main():
    input_dir = Path("./svgs")
    output_dir = Path("./assets/fixtures")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    converted = 0
    for class_name, class_id in CLASS_MAP.items():
        svg_path = input_dir / f"{class_name}.svg"
        
        if svg_path.exists():
            output_path = output_dir / f"{class_id}_{class_name}.png"
            target_width = SCALE_CONFIG[class_name]
            
            if svg_to_png_transparent(svg_path, output_path, target_width):
                converted += 1
        else:
            logger.warning(f"⚠ Missing: {svg_path}")
    
    logger.info(f"\n✓ Converted {converted}/10 SVGs")
    
    if converted == 10:
        verify_pngs(output_dir)
        logger.info("Phase 1 Complete! Ready for synthetic data generation.")
    else:
        logger.error("Some SVGs missing. Check svgs/ directory.")

if __name__ == "__main__":
    main()

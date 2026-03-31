#!/usr/bin/env python3

import os
import sys
from PIL import Image, ImageDraw

def stitch_fourths(image_filenames, output_filename, line_thickness=6):
    """
    Takes exactly 4 image filenames, slices them into perfect fourths,
    and stitches them together with opaque white dividing lines.
    """
    # 1. Load images
    images = []
    for filename in image_filenames:
        if not os.path.exists(filename):
            print(f"Error: Could not find {filename}. Are you in the right directory?")
            sys.exit(1)
        images.append(Image.open(filename).convert("RGBA"))

    if len(images) != 4:
            print(f"Error: Expected exactly 4 images, got {len(images)}.")
            sys.exit(1)

    # 2. Get dimensions
    width, height = images[0].size
    slice_width = width // 4

    # 3. Create a blank canvas
    composite = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(composite)

    # 4. Paste the slices
    for i in range(4):
        # Calculate the vertical slice boundaries
        left = i * slice_width

        # Ensure the final slice perfectly hits the right edge
        right = width if i == 3 else (i + 1) * slice_width

        img_slice = images[i].crop((left, 0, right, height))
        composite.paste(img_slice, (left, 0))

        # Draw the pure white dividing line on the left edge of slices 1, 2, and 3
        if i > 0:
            draw.line(
                [(left, 0), (left, height)],
                fill=(255, 255, 255, 255),
                width=line_thickness
            )

    # 5. Save the final image
    composite.save(output_filename)
    print(f"Successfully created: {output_filename}")

if __name__ == "__main__":
    # --- 1. STITCH THE LUMINANCE SWEEP ---
    lum_files = [
        "01_luminance_p00.png",
        "01_luminance_p01.png",
        "01_luminance_p02.png",
        "01_luminance_p03.png"
    ]
    stitch_fourths(lum_files, "stitched_luminance_fourths.png")

    # --- 2. STITCH THE MASK SWEEP ---
    mask_files = [
        "02_mask_p00.png",
        "02_mask_p01.png",
        "02_mask_p02.png",
        "02_mask_p03.png"
    ]
    stitch_fourths(mask_files, "stitched_mask_fourths.png")

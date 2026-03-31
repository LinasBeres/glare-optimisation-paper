#!/usr/bin/env python3

import os
import sys
import numpy as np
from PIL import Image, ImageDraw

def create_diagonal_sweep(image_filenames, output_filename="stitched_diagonal_sweep.png", line_thickness=8):
    """
    Stitches multiple images into diagonal bands.
    Calculates 45-degree regions mathematically based on pixel coordinates,
    and draws pure white, opaque dividing lines between them.
    """
    # 1. Load images and ensure identical dimensions
    images = []
    w, h = 0, 0

    for filename in image_filenames:
        if not os.path.exists(filename):
            print(f"Error: {filename} not found.")
            sys.exit(1)

        img = Image.open(filename).convert("RGBA")
        if not images:
            w, h = img.size
        elif img.size != (w, h):
            print(f"Error: {filename} dimensions do not match initial image.")
            sys.exit(1)
        images.append(img)

    num_images = len(images)
    if num_images == 0:
        print("No images provided.")
        return

    # 2. Create blank canvas and coordinate grids
    composite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y, x = np.ogrid[:h, :w]

    # Diagonal Value for every pixel (Top-left is 0, bottom-right is W+H)
    diagonal_index = x + y
    max_diag = w + h
    region_width = (max_diag + 1) / num_images

    # Map each pixel to a region
    region_map = (diagonal_index // region_width).astype(int)
    region_map = np.clip(region_map, 0, num_images - 1)

    # 3. Paste regions through masks
    for i in range(num_images):
        img_np = np.array(images[i])
        mask = region_map == i
        img_np[~mask] = 0

        region_img = Image.fromarray(img_np, "RGBA")
        composite.paste(region_img, (0, 0), region_img)

    # 4. Draw pure white dividing lines
    draw = ImageDraw.Draw(composite)

    for i in range(1, num_images):
        val = i * region_width
        intersections = []

        # Find where the line x + y = val intersects the image boundaries

        # Left edge (x=0)
        y_int = val
        if 0 <= y_int < h:
            intersections.append((0, y_int))

        # Top edge (y=0)
        x_int = val
        if 0 <= x_int < w:
            intersections.append((x_int, 0))

        # Right edge (x=w-1)
        y_int = val - (w - 1)
        if 0 <= y_int < h:
            intersections.append((w - 1, y_int))

        # Bottom edge (y=h-1)
        x_int = val - (h - 1)
        if 0 <= x_int < w:
            intersections.append((x_int, h - 1))

        # Draw the line if we found exactly 2 valid intersection points
        if len(intersections) == 2:
            # Enforce pure opaque white
            draw.line(intersections, fill=(255, 255, 255, 255), width=line_thickness)

    # 5. Save the result
    composite.save(output_filename)
    print(f"Successfully created {output_filename} with {num_images} diagonal slices!")

if __name__ == "__main__":
    # --- CONFIGURE YOUR SLICES HERE ---
    files_to_stitch = [
        "02_step_mask.png",       # Top-Left (Hard Boundary)
        "03_sigmoid_k15.0.png",
        "03_sigmoid_k10.0.png",
        "03_sigmoid_k05.0.png",
        "03_sigmoid_k02.5.png",
    ]

    create_diagonal_sweep(files_to_stitch, "stitched_diagonal_sigmoid.png", line_thickness=8)

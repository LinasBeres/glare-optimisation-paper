#!/usr/bin/env python3

import os
import sys
from PIL import Image, ImageDraw

def compile_paper_figures():
    # --- 1. CONFIGURATION ---
    # Global Crop
    crop_top = 0.0
    crop_bottom = 0.75
    crop_left = 0.10
    crop_right = 0.75

    # Target Resolution
    target_res = (1024, 1024)
    line_thickness = 8

    # Files
    reference_files = ["00_render.png", "01_luminance.png"]
    sweep_files = [
        "02_step_mask.png",
        "03_sigmoid_k15.0.png",
        "03_sigmoid_k10.0.png",
        "03_sigmoid_k05.0.png",
        "03_sigmoid_k03.0.png",
        #  "03_sigmoid_k01.0.png"
    ]

    # Check if files exist
    all_files = reference_files + sweep_files
    for f in all_files:
        if not os.path.exists(f):
            print(f"Error: Could not find {f}")
            sys.exit(1)

    # --- 2. CALCULATE EXACT BOUNDING BOX ---
    # We open the first image just to get the base dimensions
    base_img = Image.open(reference_files[0])
    orig_width, orig_height = base_img.size

    bbox = (
        int(orig_width * crop_left),
        int(orig_height * crop_top),
        int(orig_width * crop_right),
        int(orig_height * crop_bottom)
    )

    # The dimensions of the image AFTER cropping, BEFORE resizing
    work_width = bbox[2] - bbox[0]
    work_height = bbox[3] - bbox[1]

    # --- 3. PROCESS REFERENCE IMAGES (Render & Luminance) ---
    print("Processing reference images...")
    for ref_file in reference_files:
        img = Image.open(ref_file).convert("RGBA")

        # Crop
        img_cropped = img.crop(bbox)

        # Resize using Lanczos for the highest quality down/up-scaling
        img_resized = img_cropped.resize(target_res, Image.Resampling.LANCZOS)

        # Save with a new prefix so we don't overwrite the originals
        out_name = f"final_{ref_file}"
        img_resized.save(out_name)
        print(f" -> Saved {out_name} at {target_res[0]}x{target_res[1]}")

    # --- 4. PROCESS THE SWEEP ---
    print("Processing and stitching parameter sweep...")
    num_images = len(sweep_files)

    # Crop all sweep images first
    cropped_sweep_images = []
    for f in sweep_files:
        img = Image.open(f).convert("RGBA")
        cropped_sweep_images.append(img.crop(bbox))

    # Slice Weights (First image gets 2.5x the space)
    weights = [1.0, 1.0, 1.0, 1.0, 1.0]
    total_weight = sum(weights)

    # Create the composite canvas (using the cropped dimensions)
    composite = Image.new("RGBA", (work_width, work_height))
    draw = ImageDraw.Draw(composite)

    current_x = 0
    for i in range(num_images):
        img = cropped_sweep_images[i]

        slice_pixel_width = int(work_width * (weights[i] / total_weight))
        right = work_width if i == num_images - 1 else current_x + slice_pixel_width

        img_slice = img.crop((current_x, 0, right, work_height))
        composite.paste(img_slice, (current_x, 0))

        if i > 0:
            draw.line(
                [(current_x, 0), (current_x, work_height)],
                fill=(255, 255, 255, 255),
                width=line_thickness
            )

        current_x = right

    # Finally, resize the stitched composite to exactly 1024x1024
    final_sweep = composite.resize(target_res, Image.Resampling.LANCZOS)
    final_sweep.save("final_stitched_sweep.png")
    print(f" -> Saved final_stitched_sweep.png at {target_res[0]}x{target_res[1]}")
    print("\nAll figures compiled successfully!")

if __name__ == "__main__":
    compile_paper_figures()

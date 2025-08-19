import numpy as np
import rasterio

# Change the paths below to the location of the files you want to smooth
classification_file = "/habitat_mapping_results/final_maps/entire_roi_2024.tif"
confidence_file = "/habitat_mapping_results/final_maps/entire_roi_2024_confidence.tif"
output_file = "/habitat_mapping_results/final_maps/entire_roi_2024_smoothed.tif"

# Note: This code will take a few minutes to run, larger files will result in more time.

# Function that returns the majority class in a 3x3 window
def majority_class(window):
    vals, counts = np.unique(window, return_counts=True)
    return vals[np.argmax(counts)]

# Function that smooths an image
def smoothing_map():
    # Load classification raster
    with rasterio.open(classification_file) as src:
        class_data = src.read(1)
        profile = src.profile

    # Load confidence raster (bands = class probabilities)
    with rasterio.open(confidence_file) as conf_src:
        confidence_data = conf_src.read()

    # Get max confidence per pixel
    max_conf = np.max(confidence_data, axis=0)

    # Extract the pixels with a confidence below a certain threshold.
    # You can change the number below to adjust how much smoothing will be performed.
    # 1 will completely smooth and 0 will not smooth anything. 
    low_conf_mask = max_conf < 1

    fixed_data = class_data.copy()
    rows, columns = class_data.shape
    for i in range(rows):
        for j in range(columns):
            if low_conf_mask[i, j]:
                # Extract 3×3 neighborhood (with edge padding)
                i_min, i_max = max(i - 1, 0), min(i + 2, rows)
                j_min, j_max = max(j - 1, 0), min(j + 2, columns)
                window = class_data[i_min:i_max, j_min:j_max]

                # Pads the window to 3×3 if pixel is at the edge of the image
                padded_window = np.pad(window,((0, 3 - window.shape[0]), (0, 3 - window.shape[1])),mode="edge")

                fixed_data[i, j] = majority_class(padded_window.flatten())
    # Save output
    with rasterio.open(output_file, "w", **profile) as dst:
        dst.write(fixed_data, 1)

smoothing_map()
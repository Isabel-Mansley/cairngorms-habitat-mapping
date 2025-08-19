# This code was initially designed to compare multiple year outputs of tessera, for example 2017 vs 2024, but could be used to compare any files.
# It outputs a file with only the pixels that differ between the two input files.
# It is recommended to smooth the input and output maps to gain a clearer output with less interference.
import rasterio
import numpy as np


# This first function just compares two years, from what I've seen it results in a lot of interference but has the most flexibility
def compare_two_years():
    # Change the paths below to the location of the files you want to compare
    newest_file = "entire_roi_2024_smoothed.tif"
    oldest_file = "entire_roi_2017_smoothed.tif"
    output_file = "smoothed_comparison_2017_2024.tif"

    with rasterio.open(newest_file) as src:
        new_data = src.read(1)
        profile = src.profile

    with rasterio.open(oldest_file) as src:
        old_data = src.read(1)

    # Masking unchanged pixels to 0, keep new class where changed
    changes = np.where(new_data != old_data, new_data, 0).astype(profile["dtype"])


    with rasterio.open(output_file, "w", **profile) as dst:
        dst.write(changes, 1)

# This function looks at the pixel from multiple years and then compares that average to the newest file.
# It only outputs a pixel if the newest pixel is different to all of the previous years.
# It should reduce the interference but means that you cannot track as many changes.
# For example, if comparing the average of 2017, 18, 19 with 2024 you can only see changes post 2019.

def compare_multiple_years():
    # Change the paths below to the location of the files you want to compare
    newest_file = "entire_roi_2024_smoothed.tif"
    old_file_1 = "entire_roi_2017_smoothed.tif"
    old_file_2 = "entire_roi_2018_smoothed.tif"
    old_file_3 = "entire_roi_2019_smoothed.tif"
    output_file = "comparison_roi_smoothed.tif"
    
    with rasterio.open(newest_file) as src:
        new_data = src.read(1)
        profile = src.profile

    with rasterio.open(old_file_1) as src:
        old_data_1 = src.read(1)
    with rasterio.open(old_file_2) as src:
        old_data_2 = src.read(1)
    with rasterio.open(old_file_3) as src:
        old_data_3 = src.read(1)


    # Masking unchanged pixels to 0, keep new class where changed
    changes = np.where(
        (new_data == old_data_1) | (new_data == old_data_2) | (new_data == old_data_3), 0 , new_data).astype(profile["dtype"])


    with rasterio.open(output_file, "w", **profile) as dst:
        dst.write(changes, 1)






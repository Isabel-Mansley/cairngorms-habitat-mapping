# This file creates a confusion matrix of two maps
# I mainly used this to try to establish the accuracy of the tessera map by comparing it to other maps, like the one made by space intelligence
# It can also be used to compare years and what classes differ the most by just changing actual_file to the other year you want to compare

import matplotlib.pyplot as plt
import numpy as np
from sklearn import metrics
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from shapely.geometry import box
import pandas as pd
from rasterio.warp import reproject, Resampling

# Change the paths below to the location of the files you want to compare
prediction_file = "/habitat_mapping_results/final_maps/entire_roi_2024.tif"
actual_file = "HLCM_2022_EUNIS_LEVEL2_clipped.tif"


# Open prediction raster (used as reference)
with rasterio.open(prediction_file) as pred_src:
    predictions = pred_src.read(1)
    pred_shape = (pred_src.height, pred_src.width)
    pred_transform = pred_src.transform
    pred_crs = pred_src.crs

# Open actual raster (will be resampled to match prediction)
with rasterio.open(actual_file) as actual_src:
    actual_data = actual_src.read(1)
    actual_crs = actual_src.crs
    actual_transform = actual_src.transform

    # Allocate array for resampled data
    actual_resampled = np.empty(pred_shape, dtype=actual_data.dtype)

    # Reproject actual to match prediction
    reproject(
        source=actual_data,
        destination=actual_resampled,
        src_transform=actual_transform,
        src_crs=actual_crs,
        dst_transform=pred_transform,
        dst_crs=pred_crs,
        resampling=Resampling.nearest  # Use nearest for classification
    )

# Use resampled actual data
actual = actual_resampled

# You will need to change the labels below. The left side of the colon refers to the value in the map, whereas the right side refers to what you want to refer to it as in this program
# You can assign multiple values to one which is useful if you are comparing your map with another company's that might have different classes that you have had to merge / split.


# space intelligence
label_mapping_actual = {
    14: 1,#broadleaved
    15: 2, 16: 2,#pine
    5: 3, 6: 3, 7: 3, 21: 3,#grassland
    8: 4,#alpine
    23: 5, 24: 5, #clearfell
    11: 6, 12: 6, 13: 6,#heath
    10: 7,#alpine_heath
    2: 8, 3: 8,#bog
    19: 9,#scree
    22: 10,#urban
    1: 11#water

}
label_mapping_prediction = {
    5: 1,
    10: 2, 11:2,
    8: 3, 13: 3,
    0: 4,
    6: 5,
    7: 6,
    1: 7,
    2: 8, 3: 8, 4: 8,
    12: 9,
    15: 10,
    16: 11
}

# These refer to what each class is called, it is not necessary to alter these but will make it easier to read.
label_names = {
    1: "broadleaved",
    2: "pine",
    3: "grassland",
    4: "alpine",
    5: 'clearfell',
    6: "heath",
    7: "alpine_heath",
    8: "bog",
    9: "scree",
    10: "urban",
    11: "water"
}

labels = sorted(label_names.keys())

# Remapping function that ignores unmapped values (returns -1)
def remap_with_ignore(array, mapping):
    return np.vectorize(lambda x: mapping.get(x, -1))(array)


actual_mapped = remap_with_ignore(actual, label_mapping_actual)
prediction_mapped = remap_with_ignore(predictions, label_mapping_prediction)

# Create a mask to ignore unmapped values - unmapped are assigned (-1)
valid_mask = (actual_mapped != -1) & (prediction_mapped != -1)

actual_mapped = actual_mapped[valid_mask]

prediction_mapped = prediction_mapped[valid_mask]

# Compute confusion matrix
conf_matrix = metrics.confusion_matrix(actual_mapped, prediction_mapped, labels = labels)
confusion_matrix = pd.DataFrame(conf_matrix,
                       index=[f"Actual: {label_names[i]}" for i in labels],
                       columns=[f"Pred: {label_names[i]}" for i in labels])
print("Confusion matrix:\n", confusion_matrix)

# Creates a visualisation of the confusion matrix
plt.figure(figsize=(10, 8))
plt.imshow(conf_df, cmap='jet')
plt.title("Confusion Matrix")
plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.colorbar()
plt.show()

print("Accuracy:", metrics.accuracy_score(actual_mapped, prediction_mapped))

# This is optional but gives you more details and numbers.
print(metrics.classification_report(actual_mapped, prediction_mapped, digits=3))

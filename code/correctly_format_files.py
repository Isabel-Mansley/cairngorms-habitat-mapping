# This file provides functions to help you convert your training points into the format that tessera requires.

import geopandas as gpd
import json
from pyproj import Transformer
import pandas as pd
import json
import os
from pathlib import Path

# This is a very simple function to check the coordinate system used in your file and to correctly convert it into a tessera acceptable format (EPSG:4326)
def check_espg():
    # replace this with the file path that you want to checl
    file = gpd.read_file("training_points.gpkg")
    print("This file's coordinate system is: ", file.crs)
    file = file.to_crs(epsg=4326)
    print(f"This file has been reprojected to: {file.crs}")

    # you can also choose to save it to a new .geojson file
    file.to_file("training_points.geojson", driver="GeoJSON")

check_espg()


# This function combines multiple files into one, I used this when combining multiple randomly generated point files from QGIS, this only works with files of the same class
def combine_point_files():

    # Define input folder and files
    folder = "/habitat_mapping_results/labels"
    file1 = f"{folder}/UrbanParklandRandomPoints.gpkg"
    file2 = f"{folder}/UrbanParklandRandomPoints1.gpkg"
    file3 = f"{folder}/UrbanParklandRandomPoints2.pkg"
    existing_combined = f"{folder}/combined_urban_parkland_random_points.gpkg"

    # Read input files
    file_1 = gpd.read_file(file1)
    file_2 = gpd.read_file(file2)
    file_3 = gpd.read_file(file3)
    file__existing = gpd.read_file(existing_combined)

    # Combine them
    combined = gpd.GeoDataFrame(
        pd.concat([file_1, file_2, file_3], ignore_index=True),
        crs=file_1.crs
    )

    # You will need to change this line to the heading and class you want it to use
    combined["label"] = "urban_parkland_and_open_space"

    # Merge with existing combined file
    combined = gpd.GeoDataFrame(
        pd.concat([combined, file__existing], ignore_index=True),
        crs=combined.crs
    )

    # Save to disk
    output_file = f"{folder}/combined_urban_parkland_random_points.gpkg"
    combined.to_file(output_file, driver="GPKG")
    print(f"Combined file saved to {output_file} with {len(combined)} points.")

    return combined

combine_point_files()

# This function converts the file to a .json file in format [[lat, lon], label]
def export_to_json():

    # Path to input and output
    input_file = "training_points.gpkg"
    output_file = "training_points.json"

    gdf = gpd.read_file(input_file)

    training_points = []
    for _, row in gdf.iterrows():
        geom = row.geometry
        if geom is not None:
            training_points.append([[geom.y, geom.x], row["label"]]) # note you may need to change label

    # Save to JSON
    os.makedirs(Path(output_file).parent, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump({"training_points": training_points}, f, indent=2)

    print(f"Saved {len(training_points)} training points to {output_file}")

export_to_json()


# This function was sent to me by Jovana, it ensures everything is correctly formatted and so I always run it last.
def reformat_and_reproject(
    input_path: str = "training_points.json",
    output_path: str = "verified_training_points.json",
    source_crs: str = "EPSG:4326",
    target_crs: str = "EPSG:4326",
):
    """
    Comprehensive converter that handles both structure fixes and coordinate transformations.

    This function:
    1. Fixes extra nesting in training_points if present
    2. Converts coordinates from any CRS to lat/lon (WGS84)
    3. Maintains the correct training points format

    Args:
        input_path: Path to input JSON file
        output_path: Path for output JSON file
        source_crs: Source coordinate system (default: British National Grid)
        target_crs: Target coordinate system (default: WGS84 lat/lon)
    """
    print(f"--- Comprehensive conversion: {input_path} → {output_path} ---")

    # 1. Load the input JSON data
    with open(input_path, "r") as f:
        data = json.load(f)

    # 2. Fix nesting structure if needed
    training_points = data.get("training_points", [])

    # Check if training_points has extra nesting
    if (
        len(training_points) == 1
        and isinstance(training_points[0], list)
        and len(training_points[0]) > 0
        and isinstance(training_points[0][0], list)
        and len(training_points[0][0]) == 2
    ):
        print(f"✅ Fixed extra nesting: unwrapped {len(training_points[0])} points")
        training_points = training_points[0]  # Unwrap the extra nesting
    else:
        print(f"✅ No nesting issues found")

    # 3. Set up coordinate transformation
    transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)
    print(f"✅ Set up coordinate transformation: {source_crs} → {target_crs}")

    # 4. Transform coordinates and rebuild training points
    converted_points = []
    coordinate_errors = 0

    for i, point in enumerate(training_points):
        try:
            coords = point[0]  # [x, y] or [lon, lat]
            label = point[1]  # class label

            if source_crs == target_crs:
                # No transformation needed
                if target_crs == "EPSG:4326":
                    # Ensure lat/lon order for WGS84
                    converted_points.append([[coords[1], coords[0]], label])
                else:
                    converted_points.append([coords, label])
            else:
                # Transform coordinates
                x, y = transformer.transform(coords[0], coords[1])

                if target_crs == "EPSG:4326":
                    # For WGS84, store as [lat, lon]
                    converted_points.append([[x, y], label])
                else:
                    # For projected CRS, store as [x, y]
                    converted_points.append([[x, y], label])

        except Exception as e:
            coordinate_errors += 1
            print(f"⚠️  Error converting point {i}: {e}")
            # Keep original point if conversion fails
            converted_points.append(point)

    # 5. Build the output data structure
    output_data = {
        "training_points": converted_points,
        "class_color_map": data.get("class_color_map", {}),
    }

    # 6. Save the converted data
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)

    # 7. Report results
    print(f"✅ Conversion complete!")
    print(f"    📊 Processed: {len(converted_points)} points")
    print(
        f"    🎯 Classes: {len(output_data['class_color_map'])} ({list(output_data['class_color_map'].keys())})"
    )
    print(f"    ⚠️  Errors: {coordinate_errors}")
    print(f"    💾 Saved to: {output_path}")

    # Show sample of converted coordinates
    if len(converted_points) > 0:
        print(f"\n📍 Sample conversions:")
        for i in range(min(3, len(converted_points))):
            original = training_points[i][0]
            converted = converted_points[i][0]
            label = converted_points[i][1]
            print(f"    {label}: {original} → {converted}")

    return output_data

reformat_and_reproject()
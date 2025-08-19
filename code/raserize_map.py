# This code converts a file with polygons into a map of pixels so it can be compared with our tessera outputs.


import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from shapely.geometry import box

# Change the paths below to the location of the files you want to rasterize
input_file = "/habitat_mapping_results/final_maps/polygons_map.geojson"
intersection_file = "/habitat_mapping_results/final_maps/entire_roi_2024.tif"
output_file = "/habitat_mapping_results/final_maps/polygons_map_rasterized.geojson"


actual = gpd.read_file(input_file)

# This is the file that chooses the area that you want the polygons from.
with rasterio.open(intersection_file) as src:
    transform = src.transform
    crs = src.crs
    bounds = src.bounds
    width = src.width
    height = src.height

    # Convert bounds to a GeoDataFrame (to use in intersection)
    raser_bounds_geometry = box(*bounds)
    raster_bounds_gdf = gpd.GeoDataFrame(geometry=[raser_bounds_geometry], crs=crs)

if actual.crs != crs:
    actual = actual.to_crs(crs)


# You will need to change "habitat_id" and "natural" to the column name and property you want respectively
column_name = "habitat_id"
property = "natural"
actual_clipped = gpd.overlay(actual, raster_bounds_gdf, how='intersection')
unique_codes = actual_clipped[property].unique()
code_map = {code: i+1 for i, code in enumerate(unique_codes)}  # note: avoid using 0
actual_clipped[column_name] = actual_clipped[property].map(code_map)

shapes = ((geom, value) for geom, value in zip(actual_clipped.geometry, actual_clipped[column_name]))

raster = rasterize(
    shapes,
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8"
)

with rasterio.open(
    output_file,
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=1,
    dtype="uint8",
    crs=crs,
    transform=transform
) as dst:
    dst.write(raster, 1)
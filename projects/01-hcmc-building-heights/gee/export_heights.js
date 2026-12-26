// Google Earth Engine Code Editor: export the original 2023 building heights for central HCMC.
// Run it, start the task in the Tasks tab, then save the file as data/raw/gee_heights_2023.tif
// and set heights.source in config.yaml to that path.
var aoi = ee.Geometry.Rectangle([106.6835, 10.7594, 106.7121, 10.7941], null, false);
var img = ee.ImageCollection('GOOGLE/Research/open-buildings-temporal/v1')
  .filterBounds(aoi)
  .filterDate('2023-01-01', '2024-01-01')
  .mosaic();

// building_presence is an uncalibrated score: 0.34 is a starting point, not an official cut-off
var height = img.select('building_height')
  .updateMask(img.select('building_presence').gt(0.34));

Map.centerObject(aoi, 15);
Map.addLayer(height.gte(8.25).add(height.gte(15)).add(height.gte(30)).add(height.gte(60)),
  {min: 0, max: 4, palette: ['FFF0A8', 'FDC741', 'F07F1B', 'DC2222', '6E0017']}, 'Floors 2023');

Export.image.toDrive({
  image: height.unmask(-9999).toFloat(),
  description: 'gee_heights_2023',
  region: aoi, crs: 'EPSG:32648', scale: 2, maxPixels: 1e9,
  formatOptions: {noData: -9999}
});

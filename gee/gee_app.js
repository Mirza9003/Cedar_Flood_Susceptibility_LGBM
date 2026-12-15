// SEES 3050 - Cedar River Basin Flood Susceptibility (Google Earth Engine app)
// Paste this whole script into the GEE Code Editor after uploading
// flood_susceptibility_lightgbm.tif as an Earth Engine asset.
// Then edit ONLY the next line with your asset ID, run, and publish via Apps.
var ASSET_ID = 'projects/REPLACE_WITH_YOUR_PROJECT/assets/flood_susceptibility_lightgbm'; // <<< REPLACE THIS LINE ONLY

var THRESHOLD = 0.0773; // Youden J threshold from spatial-block evaluation
var img = ee.Image(ASSET_ID).rename('susceptibility');
img = img.updateMask(img.gt(-9999)); // mask nodata

// Standing flood-susceptibility colours: very low -> very high (+ extreme)
var palette = ['006837', '8DC63F', 'ffff19', 'ff991d', 'ff1b1a', '8B0000'];
var vis = {min: 0, max: 1, palette: palette};

Map.setOptions('HYBRID');
Map.setCenter(-92.58, 42.73, 8); // Cedar River basin, Iowa
Map.addLayer(img, vis, 'Flood susceptibility score (0-1)');

// Toggleable layer: area at/above the Youden threshold (use the Layers checkbox)
var above = img.gte(THRESHOLD).selfMask();
Map.addLayer(above, {palette: ['ff1b1a'], opacity: 0.55},
             'At/above threshold (' + THRESHOLD.toFixed(3) + ')', false);

// Title / info panel
var info = ui.Panel({style: {position: 'top-left', padding: '8px', width: '340px'}});
info.add(ui.Label('Cedar River Basin Flood Susceptibility',
  {fontSize: '18px', fontWeight: 'bold'}));
info.add(ui.Label('SEES 3050 final project - LightGBM model, 30 m, ' +
  'spatial-block ROC-AUC 0.913.'));
info.add(ui.Label('This is a RELATIVE susceptibility score (0-1): higher means ' +
  'terrain more similar to observed flooded locations. It is NOT a flood ' +
  'probability, depth, or timing forecast.', {color: '8B0000'}));
info.add(ui.Label('Click the map to inspect the score at a location.'));
Map.add(info);

// Legend panel (score classes match flood_susceptibility_classified.tif)
var legend = ui.Panel({style: {position: 'bottom-left', padding: '8px'}});
legend.add(ui.Label('Susceptibility score', {fontWeight: 'bold'}));
var classes = [
  ['006837', 'Very low (< 0.10)'], ['8DC63F', 'Low (0.10-0.30)'],
  ['ffff19', 'Moderate (0.30-0.50)'], ['ff991d', 'High (0.50-0.70)'],
  ['ff1b1a', 'Very high (0.70-0.90)'], ['8B0000', 'Extreme (>= 0.90)']
];
classes.forEach(function(c) {
  var row = ui.Panel({layout: ui.Panel.Layout.flow('horizontal')});
  row.add(ui.Label('', {backgroundColor: '#' + c[0], padding: '8px', margin: '2px'}));
  row.add(ui.Label(c[1], {margin: '4px'}));
  legend.add(row);
});
Map.add(legend);

// Click to inspect
Map.onClick(function(coords) {
  var point = ee.Geometry.Point([coords.lon, coords.lat]);
  img.reduceRegion(ee.Reducer.first(), point, 30).evaluate(function(v) {
    print('Susceptibility score at clicked point:', v);
  });
});

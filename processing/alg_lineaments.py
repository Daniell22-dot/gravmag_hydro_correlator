from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterRasterLayer,
    QgsProcessingParameterVectorDestination,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsVectorFileWriter,
)
import numpy as np


class GradientLineamentsAlgorithm(QgsProcessingAlgorithm):
    INPUT_GRADIENT = "INPUT_GRADIENT"
    OUTPUT_LINEAMENTS = "OUTPUT_LINEAMENTS"

    def name(self):
        return "extract_gradient_lineaments"

    def displayName(self):
        return "2. Extract Geophysical Gradient Lineaments"

    def group(self):
        return "Feature Extraction"

    def groupId(self):
        return "extraction"

    def createInstance(self):
        return GradientLineamentsAlgorithm()

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterRasterLayer(
                self.INPUT_GRADIENT, "Input THD or Tilt Derivative Raster"
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorDestination(
                self.OUTPUT_LINEAMENTS, "Extracted Geophysical Lineaments"
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        from osgeo import gdal
        import numpy as np

        raster_layer = self.parameterAsRasterLayer(parameters, self.INPUT_GRADIENT, context)
        if raster_layer is None:
            raise Exception("Invalid input raster layer.")

        out_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_LINEAMENTS, context)

        ds = gdal.Open(raster_layer.source())
        band = ds.GetRasterBand(1)
        arr = band.ReadAsArray().astype(np.float64)
        gt = ds.GetGeoTransform()

        nodata = band.GetNoDataValue()
        if nodata is not None:
            arr[arr == nodata] = np.nan

        mask = ~np.isnan(arr)
        if not mask.any():
            feedback.pushInfo("No valid data found in input raster.")
            return {self.OUTPUT_LINEAMENTS: out_path}

        # Threshold at 90th percentile to find strong gradient ridges
        thresh = np.percentile(arr[mask], 90)
        binary = (arr > thresh) & mask

        # Trace ridge lines: for each row, find the column of maximum gradient
        ridge_polylines = []
        for r in range(arr.shape[0]):
            row = arr[r, :]
            row_mask = mask[r, :]
            if not row_mask.any():
                continue
            # Only consider columns where mask is True
            valid_vals = np.where(row_mask, row, -np.inf)
            c = valid_vals.argmax()
            x = gt[0] + c * gt[1] + r * gt[2]
            y = gt[4] + c * gt[5] + r * gt[6]
            ridge_polylines.append(QgsPointXY(x, y))

        if len(ridge_polylines) < 2:
            feedback.pushInfo("Insufficient ridge points traced.")
            # Write empty output
            driver = gdal.GetDriverByName("GeoJSON")
            out_ds = driver.Create(out_path, 0, 0, 0, gdal.GT_Unknown)
            out_ds = None
            return {self.OUTPUT_LINEAMENTS: out_path}

        # Build a single polyline through all ridge points (sorted by row)
        ridge_polylines.sort(key=lambda p: p.y())
        feat = QgsFeature()
        feat.setGeometry(QgsGeometry.fromPolylineXY(ridge_polylines))

        # Write to memory layer then export as GeoJSON
        mem_layer = QgsVectorLayer("LineString?crs=EPSG:32737", "lineaments", "memory")
        prov = mem_layer.dataProvider()
        prov.addFeatures([feat])
        mem_layer.updateExtents()

        options = QgsVectorFileWriter.WriteVectorOptions()
        options.driverName = "GeoJSON"
        options.crs = mem_layer.crs()
        result = QgsVectorFileWriter.writeAsVectorLayer(
            mem_layer, out_path, options.crs, "GeoJSON", options
        )
        if result != QgsVectorFileWriter.NoError:
            feedback.pushInfo(f"Write status: {result}")

        ds = None
        return {self.OUTPUT_LINEAMENTS: out_path}
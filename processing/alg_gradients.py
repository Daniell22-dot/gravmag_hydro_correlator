import numpy as np
from osgeo import gdal
from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterRasterLayer,
    QgsProcessingParameterRasterDestination,
    QgsProcessingException,
)
from ..core.grid_math import compute_thd_and_tilt


class PotentialFieldGradientsAlgorithm(QgsProcessingAlgorithm):
    INPUT_GRID = "INPUT_GRID"
    OUTPUT_THD = "OUTPUT_THD"
    OUTPUT_TILT = "OUTPUT_TILT"

    def name(self):
        return "potential_field_gradients"

    def displayName(self):
        return "1. Compute Potential-Field Gradients (THD & Tilt)"

    def group(self):
        return "Pre-Processing"

    def groupId(self):
        return "preprocessing"

    def createInstance(self):
        return PotentialFieldGradientsAlgorithm()

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterRasterLayer(
                self.INPUT_GRID, "Input Gravity or Magnetic Raster (Projected CRS)"
            )
        )
        self.addParameter(
            QgsProcessingParameterRasterDestination(
                self.OUTPUT_THD, "Output Total Horizontal Derivative (THD)"
            )
        )
        self.addParameter(
            QgsProcessingParameterRasterDestination(
                self.OUTPUT_TILT, "Output Tilt Derivative (Radians)"
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        raster_layer = self.parameterAsRasterLayer(parameters, self.INPUT_GRID, context)
        if raster_layer is None:
            raise QgsProcessingException("Invalid input raster layer.")

        if raster_layer.crs().isGeographic():
            raise QgsProcessingException(
                "Input raster must use a projected CRS (meters) for spatial derivatives."
            )

        thd_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_THD, context)
        tilt_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_TILT, context)

        ds = gdal.Open(raster_layer.source())
        band = ds.GetRasterBand(1)
        nodata = band.GetNoDataValue()
        arr = band.ReadAsArray().astype(np.float64)
        gt = ds.GetGeoTransform()
        dx, dy = abs(gt[1]), abs(gt[5])

        if nodata is not None:
            arr[arr == nodata] = np.nan

        thd, tilt = compute_thd_and_tilt(arr, dx, dy)

        self._write_geotiff(thd_path, thd, ds)
        self._write_geotiff(tilt_path, tilt, ds)
        ds = None

        return {self.OUTPUT_THD: thd_path, self.OUTPUT_TILT: tilt_path}

    @staticmethod
    def _write_geotiff(path, array, ref_ds):
        driver = gdal.GetDriverByName("GTiff")
        rows, cols = array.shape
        out_ds = driver.Create(path, cols, rows, 1, gdal.GDT_Float32)
        out_ds.SetGeoTransform(ref_ds.GetGeoTransform())
        out_ds.SetProjection(ref_ds.GetProjection())
        out_band = out_ds.GetRasterBand(1)
        out_band.SetNoDataValue(-9999.0)
        clean = np.where(np.isnan(array), -9999.0, array).astype(np.float32)
        out_band.WriteArray(clean)
        out_band.FlushCache()
        out_ds = None

from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterVectorLayer,
    QgsProcessingParameterNumber,
    QgsProcessingParameterVectorDestination,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsVectorLayer,
    QgsVectorFileWriter,
    QgsDistanceArea,
)
import numpy as np
from ..core.vector_metrices import line_azimuth_deg, azimuth_difference_deg


class HydroFaultCorrelatorAlgorithm(QgsProcessingAlgorithm):
    INPUT_LINEAMENTS = "INPUT_LINEAMENTS"
    INPUT_HYDRO_FAULTS = "INPUT_HYDRO_FAULTS"
    MAX_DISTANCE = "MAX_DISTANCE"
    MAX_ANGLE_DIFF = "MAX_ANGLE_DIFF"
    OUTPUT_CORRELATIONS = "OUTPUT_CORRELATIONS"

    def name(self):
        return "correlate_hydro_faults"

    def displayName(self):
        return "3. Correlate Lineaments with Drainage & Faults"

    def group(self):
        return "Correlation"

    def groupId(self):
        return "correlation"

    def createInstance(self):
        return HydroFaultCorrelatorAlgorithm()

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_LINEAMENTS, "Geophysical Gradient Lineaments"
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_HYDRO_FAULTS, "Stream Network or Mapped Faults"
            )
        )
        self.addParameter(
            QgsProcessingParameterNumber(
                self.MAX_DISTANCE,
                "Search Buffer Distance (meters)",
                type=QgsProcessingParameterNumber.Double,
                defaultValue=500.0,
            )
        )
        self.addParameter(
            QgsProcessingParameterNumber(
                self.MAX_ANGLE_DIFF,
                "Max Strike Azimuth Difference (degrees)",
                type=QgsProcessingParameterNumber.Double,
                defaultValue=15.0,
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorDestination(
                self.OUTPUT_CORRELATIONS, "Correlated Hydro-Structural Zones"
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        from osgeo import gdal
        import numpy as np

        lineaments_layer = self.parameterAsVectorLayer(parameters, self.INPUT_LINEAMENTS, context)
        hydro_faults_layer = self.parameterAsVectorLayer(parameters, self.INPUT_HYDRO_FAULTS, context)
        max_dist = self.parameterAsDouble(parameters, self.MAX_DISTANCE, context)
        max_angle = self.parameterAsDouble(parameters, self.MAX_ANGLE_DIFF, context)

        out_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_CORRELATIONS, context)

        da = QgsDistanceArea()
        da.setEllipsoid("WGS84")

        correlated_features = []

        # Iterate over lineaments
        for lfeat in lineaments_layer.getFeatures():
            geom = lfeat.geometry()
            if geom is None or geom.isEmpty():
                continue

            line_type = geom.wkbType()
            if line_type not in (QgsWkbTypes.LineString, QgsWkbTypes.LineString25D):
                continue

            # Get lineament azimuth (mean azimuth of the line)
            pts = geom.coords()
            if len(pts) < 2:
                continue

            # Compute mean azimuth of the lineament
            az_values = []
            for i in range(len(pts) - 1):
                az = line_azimuth_deg(pts[i].x(), pts[i].y(), pts[i+1].x(), pts[i+1].y())
                az_values.append(az)
            az1 = np.mean(az_values) if az_values else 0.0

            # Buffer the lineament
            buffered = geom.buffer(max_dist, segments=16)

            # Iterate over hydro/fault features
            for hfeat in hydro_faults_layer.getFeatures():
                h_geom = hfeat.geometry()
                if h_geom is None or h_geom.isEmpty():
                    continue

                # Check if within buffer
                if not buffered.contains(h_geom) and not h_geom.intersects(buffered):
                    continue

                # Check proximity - closest distance
                dist = da.distance(geom, h_geom)
                if dist > max_dist:
                    continue

                # Compute azimuth of hydro/fault segment
                h_pts = h_geom.coords()
                if len(h_pts) < 2:
                    continue

                az_values2 = []
                for i in range(len(h_pts) - 1):
                    az = line_azimuth_deg(h_pts[i].x(), h_pts[i].y(), h_pts[i+1].x(), h_pts[i+1].y())
                    az_values2.append(az)
                az2 = np.mean(az_values2) if az_values2 else 0.0

                # Check azimuth alignment
                diff = azimuth_difference_deg(az1, az2)
                if diff > max_angle:
                    continue

                # Create correlated zone feature
                # Use the intersection buffer area or the lineament segment
                intersect = geom.intersection(h_geom)
                if not intersect.isEmpty():
                    out_geom = intersect
                else:
                    # Create a point at the closest approach
                    closest = geom.closestPoint(h_geom)
                    out_geom = QgsGeometry.fromPointXY(closest)

                feat = QgsFeature()
                feat.setGeometry(out_geom)
                feat.setAttributes({
                    "lineament_id": lfeat.id(),
                    "hydro_fault_id": hfeat.id(),
                    "distance_m": round(dist, 2),
                    "azimuth_diff_deg": round(diff, 2),
                })
                correlated_features.append(feat)

        # Write output
        if correlated_features:
            mem_layer = QgsVectorLayer(
                "MultiPolygon?crs=EPSG:32737", "correlations", "memory"
            )
            prov = mem_layer.dataProvider()
            prov.addFeatures(correlated_features)
            mem_layer.updateExtents()

            options = QgsVectorFileWriter.WriteVectorOptions()
            options.driverName = "GeoJSON"
            options.crs = mem_layer.crs()
            result = QgsVectorFileWriter.writeAsVectorLayer(
                mem_layer, out_path, options.crs, "GeoJSON", options
            )
            if result != QgsVectorFileWriter.NoError:
                feedback.pushInfo(f"Write error: {result}")
        else:
            driver = gdal.GetDriverByName("GeoJSON")
            out_ds = driver.Create(out_path, 0, 0, 0, gdal.GT_Unknown)
            out_ds = None

        return {self.OUTPUT_CORRELATIONS: out_path}
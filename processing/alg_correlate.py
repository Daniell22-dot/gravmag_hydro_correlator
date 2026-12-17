from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterVectorLayer,
    QgsProcessingParameterNumber,
    QgsProcessingParameterVectorDestination,
)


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
        out_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_CORRELATIONS, context)
        feedback.pushInfo("Stub ready: implement spatial buffer & azimuth scoring here.")
        return {self.OUTPUT_CORRELATIONS: out_path}

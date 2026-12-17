from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterRasterLayer,
    QgsProcessingParameterVectorDestination,
)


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
        out_path = self.parameterAsOutputLayer(parameters, self.OUTPUT_LINEAMENTS, context)
        feedback.pushInfo("Stub ready: implement ridge thinning / zero-contour tracing here.")
        return {self.OUTPUT_LINEAMENTS: out_path}

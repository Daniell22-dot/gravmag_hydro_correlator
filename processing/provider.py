from qgis.core import QgsProcessingProvider
from .alg_gradients import PotentialFieldGradientsAlgorithm
from .alg_lineaments import GradientLineamentsAlgorithm
from .alg_correlate import HydroFaultCorrelatorAlgorithm


class GravMagHydroProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(PotentialFieldGradientsAlgorithm())
        self.addAlgorithm(GradientLineamentsAlgorithm())
        self.addAlgorithm(HydroFaultCorrelatorAlgorithm())

    def id(self):
        return "gravmag_hydro"

    def name(self):
        return "GravMag Hydro-Structural"

    def longName(self):
        return "Gravity & Magnetic Hydro-Structural Correlator"

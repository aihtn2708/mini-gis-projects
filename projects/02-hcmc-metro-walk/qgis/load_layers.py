"""In QGIS: Plugins > Python Console > Show Editor > open this file > Run, then pick data/processed/hcmc_metro.gpkg."""
from qgis.core import (QgsCategorizedSymbolRenderer, QgsProject, QgsRendererCategory, QgsSymbol, QgsVectorLayer)
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QFileDialog

COLOURS = {"operating": "#1D9E75", "construction": "#D85A30", "planned": "#7F77DD"}
gpkg, _ = QFileDialog.getOpenFileName(None, "Choose hcmc_metro.gpkg", "", "GeoPackage (*.gpkg)")
if gpkg:
    for name, opacity in [("circles_1km", .15), ("walk_areas", .4), ("walk_streets", .8), ("metro_lines", 1),
                          ("stations", 1)]:
        layer = QgsVectorLayer(f"{gpkg}|layername={name}", name, "ogr")
        if not layer.isValid():
            print("could not load", name)
            continue
        categories = []
        for status, colour in COLOURS.items():
            symbol = QgsSymbol.defaultSymbol(layer.geometryType())
            symbol.setColor(QColor(colour))
            symbol.setOpacity(opacity)
            categories.append(QgsRendererCategory(status, symbol, status))
        layer.setRenderer(QgsCategorizedSymbolRenderer("status", categories))
        QgsProject.instance().addMapLayer(layer)

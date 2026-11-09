"""Conversion des coordonnées GPS (WGS84, EPSG:4326) en Lambert 93 (EPSG:2154).

On utilise pyproj, qui s'appuie sur PROJ, la bibliothèque de référence
utilisée aussi par QGIS. Pas de formule recodée à la main.
"""
from pyproj import Transformer

# always_xy=True : on donne toujours (longitude, latitude), dans cet ordre.
# Sans ce réglage, EPSG:4326 attend (latitude, longitude) : piège classique.
_transformateur = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True)


def vers_lambert93(lat, lon, decimales=0):
    """Renvoie (X, Y) en mètres, arrondis selon la configuration."""
    x, y = _transformateur.transform(lon, lat)
    if decimales == 0:
        return int(round(x)), int(round(y))
    return round(x, decimales), round(y, decimales)

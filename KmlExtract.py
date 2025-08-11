import os
import fiona
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
fiona.supported_drivers['KML'] = 'rw'

def ExtractPoligonKML(file_kml):
    """
    Extrae y une todas las geometrías de tipo polígono de un archivo KML.

    Args:
        file_kml (str): Ruta al archivo KML.

    Returns:
        dict: Geometría unificada en formato GeoJSON (dict compatible con ee.Geometry).
    
    Raises:
        FileNotFoundError: Si el archivo no existe.
        ValueError: Si no se encontraron geometrías válidas.
        Exception: Si ocurre otro error de lectura.
    """
    if not os.path.exists(file_kml):
        raise FileNotFoundError(f"El archivo no existe: {file_kml}")

    try:
        with fiona.open(file_kml, driver='KML') as src:
            geometrias = [shape(feat['geometry']) for feat in src if feat['geometry'] is not None]
            if not geometrias:
                raise ValueError("No se encontraron geometrías válidas en el archivo.")
            union = unary_union(geometrias)
            return mapping(union)
    except Exception as e:
        raise Exception(f"Error al leer el archivo KML: {e}")

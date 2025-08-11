import io
import ee
import os
import Rutas
import requests
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.colors import ListedColormap, BoundaryNorm
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from paletas_colores import paleta_satelite
from KmlExtract import ExtractPoligonKML
def PersepcionRemota(nombre):

    ##################################
    # Seccion de sincronizacion de GEE
    ##################################

    # Inicializare servicio de Google Earth Engine
    try:
        ee.Initialize(project='eejcesar1990')
    except Exception as e:
        ee.Authenticate()
        ee.Initialize(project='eejcesar1990')
    
    ##################
    # Rutas y archivos
    ##################
    
    KML_ruta = os.path.join(Rutas.DirPoligonos, f'{nombre}.kml')
    print(f'Trabajando con el polígono: {KML_ruta}')
    try:
        geometria = ExtractPoligonKML(KML_ruta)
        print('Geometria obtenida')
    except:
        print('Error') 
    Salida = f'{os.path.join(Rutas.DirSalidas)}'

    ###########################
    # Generacion de imagen NDVI
    ###########################

    # Importamos la paleta de colores NDVI
    valores = paleta_satelite['valores']
    colores_ndvi = paleta_satelite['colores_ndvi']
    # Se llaman los valores y colores de la paleta
    cmap_ndvi = ListedColormap(colores_ndvi)
    norm = BoundaryNorm(valores, cmap_ndvi.N)

    # Realizamos una iteracion para obtener las imagenes NDVI de los ultimos 3 meses, una por mes
    # Iterar sobre los últimos 6 meses (de más antiguo a más reciente)
    for i in range(3, 0, -1):
        hoy = datetime.today()
        fecha_inicio = hoy - relativedelta(months=i)
        anio = fecha_inicio.year
        mes = fecha_inicio.month

        # Buscar desde 10 días antes del primer día del mes
        fecha_ini = (datetime(anio, mes, 1) - timedelta(days=10)).strftime('%Y-%m-%d')
        fecha_fin = (datetime(anio, mes + 1, 1) if mes < 12 else datetime(anio + 1, 1, 1)).strftime('%Y-%m-%d')

        coleccion_base = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
            .filterDate(fecha_ini, fecha_fin) \
            .filterBounds(ee.Geometry(geometria))
        # Busqueda de imagenes con filto, posteriormente proceso de bandas para producto NDVI con Copernicus - centinel
        coleccion = coleccion_base.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20)) \
            .map(lambda img: img.addBands(img.normalizedDifference(['B8', 'B4']).rename('NDVI')))
        # Calculando numero de imagenes en la colección 
        tam = coleccion.size().getInfo()
        if tam == 0:
            coleccion = coleccion_base.map(lambda img: img.addBands(img.normalizedDifference(['B8', 'B4']).rename('NDVI')))
            tam = coleccion.size().getInfo()

        if tam == 0:
            print(f"No hay imágenes para {nombre} en {mes:02d}/{anio}")
            continue

        lista = coleccion.sort("CLOUDY_PIXEL_PERCENTAGE").toList(tam)
        imagen = ee.Image(lista.get(0))
        fecha_img = ee.Date(imagen.get("system:time_start")).format("YYYY-MM-dd").getInfo()
        ndvi = imagen.select("NDVI")

        try:
            ndvi_medio = ndvi.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=ee.Geometry(geometria),
                scale=10,
                maxPixels=1e13
            ).get("NDVI").getInfo()
        except Exception as e:
            print('Error, se procede a delimitar ndvi_medio como None')
            print(f'Clave de error: {e}')
            ndvi_medio = None
        # Dando color al producto NDVI
        visual = ndvi.visualize(min=-1, max=1, palette=colores_ndvi)
        visual = visual.blend(ee.Image().paint(ee.Geometry(geometria), 1, 2).visualize(palette=['red']))
        url = visual.getThumbURL({
            'region': ee.Geometry(geometria).buffer(500).bounds(),
            'dimensions': [1600, 1200],
            'format': 'png'
        })
        # Obteniendo imagen del servidor
        respuesta = requests.get(url)
        imagen_png = Image.open(io.BytesIO(respuesta.content))

        fig, ax = plt.subplots(figsize=(5.35 / 2.54, 4.25 / 2.54), dpi=300)
        ax.imshow(imagen_png)
        ax.axis('off')
        ax.text(0.98, 0.02, f'{fecha_img}', fontsize=5.5, color='white',
                ha='right', va='bottom', transform=ax.transAxes,
                bbox=dict(facecolor='black', alpha=0.6, pad=1))
        # Agregando escala
        barra = fig.colorbar(
            plt.cm.ScalarMappable(norm=norm, cmap=cmap_ndvi),
            ax=ax,
            orientation='vertical',
            fraction=0.03,
            pad=0.01,
            ticks=[(valores[i] + valores[i + 1]) / 2 for i in range(len(valores) - 1)]
        )
        barra.set_ticklabels([f"{valores[i+1]:.2f}" for i in range(len(valores) - 1)])
        barra.ax.tick_params(labelsize=4)
        barra.ax.text(6.0, 1.02, "NDVI", transform=barra.ax.transAxes,
                    fontsize=6, fontweight='bold', ha='right')
        # Guardando imagen NDVI en formato png
        nombre_archivo = os.path.join(Salida, f"{nombre}_{anio}_{mes:02d}_ndvi.png")
        plt.savefig(nombre_archivo, dpi=300, bbox_inches='tight', pad_inches=0)
        plt.close(fig)

        print(f"Imagen generada: {nombre_archivo} | NDVI medio: {ndvi_medio:.3f} | Fecha: {fecha_img}")
        
        ######################
        ### Seccion de NDWI###
        ######################

        # Importamos la paleta de colores NDWI
        valores = paleta_satelite['valores']
        colores_ndwi = paleta_satelite['colores_ndwi']
        # Se llaman los valores y colores de la paleta
        cmap_ndwi = ListedColormap(colores_ndwi)
        norm = BoundaryNorm(valores, cmap_ndwi.N)
        # Busqueda de imagenes con filto, posteriormente proceso de bandas para producto NDVI con Copernicus - centinel
        coleccion = coleccion_base.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20)) \
            .map(lambda img: img.addBands(img.normalizedDifference(['B3', 'B11']).rename('NDWI')))
        # Calculando numero de imagenes en la colección 
        tam = coleccion.size().getInfo()
        if tam == 0:
            coleccion = coleccion_base.map(lambda img: img.addBands(img.normalizedDifference(['B3', 'B8']).rename('NDWI')))
            tam = coleccion.size().getInfo()

        if tam == 0:
            print(f"No hay imágenes para {nombre} en {mes:02d}/{anio}")
            continue

        lista = coleccion.sort("CLOUDY_PIXEL_PERCENTAGE").toList(tam)
        imagen = ee.Image(lista.get(0))
        fecha_img = ee.Date(imagen.get("system:time_start")).format("YYYY-MM-dd").getInfo()
        ndwi = imagen.select("NDWI")

        try:
            ndwi_medio = ndwi.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=ee.Geometry(geometria),
                scale=10,
                maxPixels=1e13
            ).get("NDWI").getInfo()
        except Exception as e:
            print('Error, se procede a delimitar ndwi_medio como None')
            print(f'Clave de error: {e}')
            ndwi_medio = None
        # Dando color al producto NDVI
        visual = ndwi.visualize(min=-1, max=1, palette=colores_ndwi)
        visual = visual.blend(ee.Image().paint(ee.Geometry(geometria), 1, 2).visualize(palette=['red']))
        url = visual.getThumbURL({
            'region': ee.Geometry(geometria).buffer(500).bounds(),
            'dimensions': [1600, 1200],
            'format': 'png'
        })
        # Obteniendo imagen del servidor
        respuesta = requests.get(url)
        imagen_png = Image.open(io.BytesIO(respuesta.content))

        fig, ax = plt.subplots(figsize=(5.35 / 2.54, 4.25 / 2.54), dpi=300)
        ax.imshow(imagen_png)
        ax.axis('off')
        ax.text(0.98, 0.02, f'{fecha_img}', fontsize=5.5, color='white',
                ha='right', va='bottom', transform=ax.transAxes,
                bbox=dict(facecolor='black', alpha=0.6, pad=1))
        # Agregando escala
        barra = fig.colorbar(
            plt.cm.ScalarMappable(norm=norm, cmap=cmap_ndwi),
            ax=ax,
            orientation='vertical',
            fraction=0.03,
            pad=0.01,
            ticks=[(valores[i] + valores[i + 1]) / 2 for i in range(len(valores) - 1)]
        )
        barra.set_ticklabels([f"{valores[i+1]:.2f}" for i in range(len(valores) - 1)])
        barra.ax.tick_params(labelsize=4)
        barra.ax.text(6.0, 1.02, "NDWI", transform=barra.ax.transAxes,
                    fontsize=6, fontweight='bold', ha='right')
        # Guardando imagen NDWI en formato png
        nombre_archivo = os.path.join(Salida, f"{nombre}_{anio}_{mes:02d}_ndwi.png")
        plt.savefig(nombre_archivo, dpi=300, bbox_inches='tight', pad_inches=0)
        plt.close(fig)

        print(f"Imagen generada: {nombre_archivo} | NDWI medio: {ndvi_medio:.3f} | Fecha: {fecha_img}")

        #################################
        # Seccion para generar imagen RGB
        #################################

        # Proceso para generar imagen RGB
        # Seleccionando banda para generar imagen rgb
        rgb = imagen.select(['B4', 'B3', 'B2'])  # Rojo, Verde, Azul
        # Ajustando valores y coloreando imagen rgb
        visual_rgb = rgb.visualize(min=0, max=3000)  # Puedes ajustar los valores si se ve muy oscura o clara
        visual_rgb = visual_rgb.blend(ee.Image().paint(ee.Geometry(geometria), 1, 2).visualize(palette=['red']))
        # Obteniendo imagen
        url_rgb = visual_rgb.getThumbURL({
            'region': ee.Geometry(geometria).buffer(500).bounds(),
            'dimensions': [1600, 1200],
            'format': 'png'
        })

        respuesta_rgb = requests.get(url_rgb)
        imagen_rgb = Image.open(io.BytesIO(respuesta_rgb.content))
        # Ploteando
        fig_rgb, ax_rgb = plt.subplots(figsize=(5.35 / 2.54, 4.25 / 2.54), dpi=300)
        ax_rgb.imshow(imagen_rgb)
        ax_rgb.axis('off')
        ax_rgb.text(0.98, 0.02, f'{fecha_img}', fontsize=5.5, color='white',
                    ha='right', va='bottom', transform=ax_rgb.transAxes,
                    bbox=dict(facecolor='black', alpha=0.6, pad=1))
        # Guardando imagen rgb resuntante
        nombre_rgb = os.path.join(Salida, f"{nombre}_{anio}_{mes:02d}_rgb.png")
        plt.savefig(nombre_rgb, dpi=300, bbox_inches='tight', pad_inches=0)
        plt.close(fig_rgb)

        print(f"Imagen RGB generada: {nombre_rgb}")

#PersepcionRemota('Jorge Perez')
#PersepcionRemota('Maria González')
PersepcionRemota('LagunaGrande')
#PersepcionRemota('PuebloValsequillo')

import os


root = os.getcwd() # Directorio actual
parent_root = os.path.dirname(root) # Directorio padre
print(parent_root)
workSpace = os.path.join(parent_root,'Satelital_Images')
DirPlantillas = os.path.join(workSpace,'Plantillas')
PlantillaWord = os.path.join(DirPlantillas,'relatorio_modelo_preenchivel.docx')
DirSalidas = os.path.join(workSpace,'Salidas')
DirPronosticoEstacional = os.path.join(workSpace,'Pronostico_Estacional')
DirPoligonos = os.path.join(workSpace,'Poligonos')
print(DirPoligonos)


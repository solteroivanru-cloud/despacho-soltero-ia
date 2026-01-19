from PyPDF2 import PdfReader
import os

def cargar_documentos(ruta="documentos"):
    texto_total = ""

    if not os.path.exists(ruta):
        return ""

    for archivo in os.listdir(ruta):
        if archivo.lower().endswith(".pdf"):
            lector = PdfReader(os.path.join(ruta, archivo))
            for pagina in lector.pages:
                texto = pagina.extract_text()
                if texto:
                    texto_total += texto + "\n"

    return texto_total


def listar_documentos(ruta="documentos"):
    """
    Devuelve una lista con los nombres de los documentos PDF cargados
    """
    if not os.path.exists(ruta):
        return []

    documentos = []
    for archivo in os.listdir(ruta):
        if archivo.lower().endswith(".pdf"):
            documentos.append(archivo)

    return documentos

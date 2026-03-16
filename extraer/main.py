import json
import pdfplumber
import re
import requests
from flask import Flask, jsonify
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()
app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
def classify_with_openai(text):
    prompt = f"""
    Clasifica el siguiente texto en un solo sector.
    Si no sabes, devuelve 'N/A'.
    Texto: {text[:2000]}
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un experto en clasificacificación de sectores de convocatorias de ayudas y subvenciones para poder hacer match con empresas de diferentes sectores."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=50,
            temperature=0.5,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error OpenAI: {e}")
        return "N/A"

# extraer los BDNS de cada convocatoria del PDF

def extract_bdns_codes(pdf_path):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"

    codes = re.findall(r"\b\d{6}\b", text)

    # eliminar duplicados
    codes = list(set(codes))

    return codes

# consultar la API de BDNS para cada código y obtener los datos de la convocatoria

def get_convocatoria_from_api(code):

    url = f"https://www.infosubvenciones.es/bdnstrans/api/convocatorias?numConv={code}&vpd=GE"
    try:

        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return None

        data = response.json()

        convocatoria = {
            "id": data.get("id", "N/A"),
            "codigoBDNS": data.get("codigoBDNS", "N/A"),
            "tipoConvocatoria": data.get("tipoConvocatoria", "N/A"),
            #"instrumentos": [i.get("descripcion", "N/A") for i in data.get("instrumentos", [])],
            "presupuestoTotal": data.get("presupuestoTotal", "N/A"),
            #"abierto": data.get("abierto", "N/A"),
            "fechaInicioSolicitud": data.get("fechaInicioSolicitud", "N/A"),
            "fechaFinSolicitud": data.get("fechaFinSolicitud", "N/A"),
            #"sePublicaDiarioOficial": data.get("sePublicaDiarioOficial", "N/A"),
            
            #"organo_nivel1": data.get("organo", {}).get("nivel1", "N/A"),
            #"organo_nivel2": data.get("organo", {}).get("nivel2", "N/A"),
            #"organo_nivel3": data.get("organo", {}).get("nivel3", "N/A"),
            
            "regiones": [r.get("descripcion", "N/A") for r in data.get("regiones", [])],
            
            "descripcion": data.get("descripcion", "N/A"),
            #"descripcionLeng": data.get("descripcionLeng", "N/A"),
            #"finalidad": data.get("descripcionFinalidad", "N/A"),
            #"basesReguladoras": data.get("descripcionBasesReguladoras", "N/A"),
            #"urlBasesReguladoras": data.get("urlBasesReguladoras", "N/A"),
            
            "tiposBeneficiarios": [b.get("descripcion", "N/A") for b in data.get("tiposBeneficiarios", [])],
            "sectores": [s.get("descripcion", "N/A") for s in data.get("sectores", [])],
            
            #"documentos": [
            #    {
            #        "nombre": doc.get("nombreFic", "N/A"),
            #        "descripcion": doc.get("descripcion", "N/A"),
            #        "tamano": doc.get("long", "N/A"),
            #        "fechaModificacion": doc.get("datMod", "N/A"),
            #        "fechaPublicacion": doc.get("datPublicacion", "N/A")
            #    }
            #    for doc in data.get("documentos", [])
            #],
            
            #"advertencia": data.get("advertencia", "N/A"),
            "sectorAi": classify_with_openai(data.get("descripcion", "")),
            "url": url
        }

        return convocatoria

    except Exception as e:
        print("API error:", e)
        return None

def extract_data_from_pdf(pdf_path):

    codes = extract_bdns_codes(pdf_path)

    convocatorias = {}

    for code, i in zip(codes, range(len(codes))):

        print(f"Procesando {i+1}/{len(codes)}")
        print("Consultando BDNS:", code)

        data = get_convocatoria_from_api(code)

        if data:
            convocatorias[f"convocatoria_{code}"] = data

    return {
        "total_convocatorias": len(convocatorias),
        "convocatorias": convocatorias,
        "metadata": {
            "archivo": pdf_path,
            "fuente": "BDNS",
            "pais": "España",
            "ano": 2026
        }
    }

@app.route("/extract", methods=["GET"])
def extract():

    data = extract_data_from_pdf(os.getenv("PDF_PATH"))

    # Guardar localmente en un archivo JSON
    with open("docs/convocatoriasExtraidas.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)
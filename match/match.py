import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()  # Carga variables de entorno desde .env
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
app = FastAPI(title="Clasificador de Convocatorias")

CONVOCATORIA_TEXTO = """
Programa de ayudas para proyectos de innovación en el sector agroalimentario.
Se financiarán iniciativas que incorporen tecnología digital para la mejora
de procesos productivos, trazabilidad, reducción de residuos o sostenibilidad
en la cadena de valor del sector primario y la industria alimentaria.
Presupuesto máximo por proyecto: 150.000€. Las entidades beneficiarias deben
ser PYMEs con actividad en el territorio nacional y al menos 2 años de
antigüedad. El plazo de presentación finaliza el 30 de junio de 2025.
"""

PERFIL_CLIENTE = """
Nombre: FreshTech Solutions S.L.
Sector: Desarrollo de software para gestión logística
Empleados: 12
Antigüedad: 5 años
Descripción: Empresa tecnológica especializada en software de trazabilidad
y gestión de cadena de suministro. Actualmente trabaja con clientes del
sector retail y distribución. Está explorando el mercado agroalimentario
como nueva vertical.
"""

myinput = {
  "texto_convocatoria": "Programa de ayudas para proyectos de innovación en el sector agroalimentario. Se financiarán iniciativas que incorporen tecnología digital para la mejora de procesos productivos, trazabilidad, reducción de residuos o sostenibilidad en la cadena de valor del sector primario y la industria alimentaria. Presupuesto máximo por proyecto: 150.000€. Las entidades beneficiarias deben ser PYMEs con actividad en el territorio nacional y al menos 2 años de antigüedad. El plazo de presentación finaliza el 30 de junio de 2025.",
  "perfil_cliente": "Nombre: FreshTech Solutions S.L. Sector: Desarrollo de software para gestión logística. Empleados: 12. Antigüedad: 5 años. Descripción: Empresa tecnológica especializada en software de trazabilidad y gestión de cadena de suministro. Actualmente trabaja con clientes del sector retail y distribución. Está explorando el mercado agroalimentario como nueva vertical."
}

SECTORES = [
    "Agroalimentario",
    "Tecnología e Innovación Digital",
    "Industria y Manufactura",
    "Energía y Sostenibilidad",
    "Salud y Biotecnología",
    "Turismo y Cultura",
    "Educación y Formación",
    "Construcción e Infraestructura",
    "Comercio y Retail",
    "Otro",
]

class ClasificacionRequest(BaseModel):
    texto_convocatoria: str
    perfil_cliente: str

class ClasificacionResponse(BaseModel):
    sector: str
    aplica: bool
    confianza: str          # "alta" | "media" | "baja"
    justificacion: str
    requisitos_clave: list[str]

def clasificar_convocatoria(texto_convocatoria: str, perfil_cliente: str) -> dict:
    """
    Usa OpenAI para clasificar el sector de una convocatoria
    y determinar si aplica al perfil del cliente dado.

    Returns:
        dict con:
            - sector: str
            - aplica: bool
            - confianza: "alta" | "media" | "baja"
            - justificacion: str
            - requisitos_clave: list[str]
    """

    system_prompt = """
    Eres un experto en convocatorias de subvenciones y financiación pública en España.
    Tu tarea es analizar el texto de una convocatoria y el perfil de un cliente,
    y devolver un análisis estructurado.

    IMPORTANTE: Responde ÚNICAMENTE con un objeto JSON válido, sin texto adicional,
    sin explicaciones, sin bloques de código markdown. Solo el JSON.

    El JSON debe tener exactamente esta estructura:
    {
        "sector": "<sector principal de la convocatoria>",
        "aplica": <true o false>,
        "confianza": "<alta | media | baja>",
        "justificacion": "<explicación de 2-3 frases de por qué aplica o no>",
        "requisitos_clave": ["<requisito 1>", "<requisito 2>", "..."]
    }
    """

    user_prompt = f"""
    Analiza la siguiente convocatoria y determina si aplica al cliente descrito.

    SECTORES DISPONIBLES PARA CLASIFICAR:
    {json.dumps(SECTORES, ensure_ascii=False)}

    TEXTO DE LA CONVOCATORIA:
    {texto_convocatoria}

    PERFIL DEL CLIENTE:
    {perfil_cliente}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",  # rápido y económico para pruebas
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},  # fuerza JSON válido
        temperature=0.1,  # baja temperatura = respuestas más consistentes
    )

    raw = response.choices[0].message.content.strip()
    resultado = json.loads(raw)

    return resultado

def mostrar_resultado(resultado: dict) -> None:

    sector = resultado.get("sector", "—")
    aplica = resultado.get("aplica", False)
    confianza = resultado.get("confianza", "—")
    justificacion = resultado.get("justificacion", "—")
    requisitos = resultado.get("requisitos_clave", [])

    print(f"\nSector:      {sector}")
    print(f"\nAplica:      {'SÍ' if aplica else 'NO'}")
    print(f"\nConfianza:   {confianza.upper()}")
    print(f"\nJustificación:\n    {justificacion}")

    if requisitos:
        print("\n📌  Requisitos clave detectados:")
        for r in requisitos:
            print(f"    • {r}")

    print("\n" + "="*50)

@app.post("/clasificar", response_model=ClasificacionResponse)
async def clasificar(request: ClasificacionRequest):
    resultado = clasificar_convocatoria(request.texto_convocatoria, request.perfil_cliente)
    return ClasificacionResponse(**resultado)

@app.get("/health")
def health():
    return {"status": "ok"}
# innovalaus_tests

Repositorio de practica tecnica para flujos de convocatorias de subvenciones: extraccion desde PDF y analisis de encaje con perfil de cliente usando OpenAI.

## Objetivo del repositorio

Este workspace agrupa ejercicios orientados a un escenario real:

1. Extraer convocatorias desde documentos oficiales (PDF).
2. Enriquecer datos con API publica BDNS.
3. Clasificar y hacer match de convocatoria vs. cliente.

## Estructura del proyecto

```
innovalaus_tests/
|- entorno/
|  |- subject.md
|
|- extraer/
|  |- main.py
|  |- requirements.txt
|  |- DOC.md
|  |- subject.md
|  `- docs/
|     `- convocatoriasExtraidas.json
|
|- match/
|  |- match.py
|  |- requirements.txt
|  |- DOC.md
|  |- subject.md
|  `- resultado_clasificacion.json
|
`- README.md
```

## Modulos

### 1) entorno/

Guia minima para crear y activar un entorno virtual Python.

### 2) extraer/

Servicio Flask que:

- extrae codigos BDNS (6 digitos) desde un PDF
- consulta la API publica BDNS por cada codigo
- clasifica el sector con OpenAI
- devuelve y guarda un JSON de convocatorias

Endpoint principal:

- `GET /extract`

Documentacion detallada:

- `extraer/DOC.md`

### 3) match/

Servicio FastAPI que:

- recibe texto de convocatoria y perfil de cliente
- clasifica el sector
- determina si aplica o no
- devuelve confianza, justificacion y requisitos clave

Endpoints:

- `POST /clasificar`
- `GET /health`

Documentacion detallada:

- `match/DOC.md`

## Requisitos generales

- Python 3.10+ recomendado
- Cuenta y API key de OpenAI
- Conexion a internet para llamadas a BDNS y OpenAI

## Configuracion rapida

Desde la raiz del repositorio:

```bash
python3 -m venv venv
source venv/bin/activate
```

Instalar dependencias por modulo:

```bash
pip install -r extraer/requirements.txt
pip install -r match/requirements.txt
```

Crear archivo `.env` (en la raiz, o en cada modulo segun tu flujo):

```env
OPENAI_API_KEY=sk-...
PDF_PATH=ruta/al/archivo_convocatorias.pdf
```

Notas:

- `PDF_PATH` lo usa `extraer/main.py`.
- `match/match.py` solo requiere `OPENAI_API_KEY`.

## Como ejecutar cada servicio

### Ejecutar extraer (Flask)

```bash
cd extraer
python main.py
```

Prueba:

```bash
curl http://127.0.0.1:5000/extract
```

Salida generada:

- `extraer/docs/convocatoriasExtraidas.json`

### Ejecutar match (FastAPI)

En otra terminal:

```bash
cd match
uvicorn match:app --reload --host 127.0.0.1 --port 8000
```

Healthcheck:

```bash
curl http://127.0.0.1:8000/health
```

Clasificacion de ejemplo:

```bash
curl -X POST "http://127.0.0.1:8000/clasificar" \
	-H "Content-Type: application/json" \
	-d '{
		"texto_convocatoria": "Programa de ayudas para innovacion agroalimentaria para PYMEs...",
		"perfil_cliente": "Empresa de software de trazabilidad con 5 anos de actividad..."
	}'
```

## Flujo recomendado end-to-end

1. Ejecutar `extraer` para obtener convocatorias estructuradas desde PDF.
2. Tomar `descripcion` (u otros campos) de cada convocatoria extraida.
3. Enviar ese texto a `match` junto al perfil de cliente.
4. Priorizar convocatorias con `aplica=true` y mayor nivel de `confianza`.

## Archivos de referencia

- `extraer/docs/convocatoriasExtraidas.json`: salida real del extractor.
- `match/resultado_clasificacion.json`: ejemplo de respuesta estructurada de match.

## Estado actual

Repositorio orientado a pruebas tecnicas y prototipado rapido. Los modulos estan listos para ejecucion local y pueden evolucionar hacia una API unificada.

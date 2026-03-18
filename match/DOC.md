# Documentacion - Servicio de Match de Convocatorias

## Descripcion general

Servicio API en FastAPI que analiza una convocatoria de ayudas/subvenciones y evalua si encaja con el perfil de un cliente.

El servicio utiliza OpenAI para devolver un resultado estructurado con:

- sector principal de la convocatoria
- si aplica o no al cliente
- nivel de confianza
- justificacion breve
- requisitos clave detectados

---

## Tecnologias y dependencias

| Paquete | Version | Uso |
|---|---|---|
| `fastapi` | sin fijar | API REST |
| `uvicorn` | sin fijar | Servidor ASGI para ejecutar FastAPI |
| `openai` | 1.30.0 | Clasificacion y analisis con LLM |
| `python-dotenv` | 1.0.0 | Carga de variables de entorno |
| `pydantic` | sin fijar | Validacion de esquemas de entrada/salida |

Instalar dependencias:

```bash
pip install -r requirements.txt
```

---

## Variables de entorno

Crea un archivo `.env` en la raiz del proyecto con:

```env
OPENAI_API_KEY=sk-...
```

Sin esta variable, las llamadas a OpenAI fallaran.

---

## Estructura del proyecto

```
match/
|- match.py                     # API y logica de clasificacion
|- requirements.txt             # Dependencias Python
|- DOC.md                       # Esta documentacion
|- resultado_clasificacion.json # Ejemplo de salida
|- subject.md                   # Enunciado del ejercicio
```

---

## Flujo de ejecucion

```
POST /clasificar
		|
		v
clasificar_convocatoria(texto_convocatoria, perfil_cliente)
		|
		v
OpenAI Chat Completions (modelo: gpt-4o-mini)
		|
		v
Respuesta JSON estructurada
		|
		v
Respuesta HTTP validada con Pydantic
```

---

## Modelos de datos

### Entrada - `ClasificacionRequest`

| Campo | Tipo | Descripcion |
|---|---|---|
| `texto_convocatoria` | `str` | Texto completo o resumido de la convocatoria |
| `perfil_cliente` | `str` | Descripcion del cliente (sector, tamano, antiguedad, etc.) |

### Salida - `ClasificacionResponse`

| Campo | Tipo | Descripcion |
|---|---|---|
| `sector` | `str` | Sector detectado para la convocatoria |
| `aplica` | `bool` | `true` si la convocatoria encaja con el perfil |
| `confianza` | `str` | Nivel estimado: `alta`, `media` o `baja` |
| `justificacion` | `str` | Explicacion breve de la decision |
| `requisitos_clave` | `list[str]` | Lista de requisitos extraidos |

---

## Funciones principales

### `clasificar_convocatoria(texto_convocatoria, perfil_cliente)`

Construye prompts de sistema/usuario, llama a OpenAI y exige respuesta en formato JSON.

Detalles relevantes:

- Define una lista cerrada de sectores (`SECTORES`) para guiar la clasificacion.
- Usa `response_format={"type": "json_object"}` para forzar un objeto JSON valido.
- Ajusta `temperature=0.1` para respuestas mas consistentes.

Retorna:

- `dict` con `sector`, `aplica`, `confianza`, `justificacion`, `requisitos_clave`.

### `mostrar_resultado(resultado)`

Funcion auxiliar para imprimir por consola el resultado de forma legible.

Nota: en el estado actual del codigo, esta funcion no se invoca desde los endpoints.

---

## Endpoints

### `POST /clasificar`

Analiza la convocatoria frente al perfil del cliente.

Ejemplo de request:

```json
{
	"texto_convocatoria": "Programa de ayudas para proyectos de innovacion...",
	"perfil_cliente": "Empresa PYME de software con 5 anos de antiguedad..."
}
```

Ejemplo de response `200 OK`:

```json
{
	"sector": "Agroalimentario",
	"aplica": true,
	"confianza": "media",
	"justificacion": "La empresa cumple los requisitos de tamano y antiguedad...",
	"requisitos_clave": [
		"PYME",
		"2 anos de antiguedad",
		"proyectos de innovacion en el sector agroalimentario"
	]
}
```

### `GET /health`

Endpoint de salud del servicio.

Respuesta esperada:

```json
{
	"status": "ok"
}
```

---

## Ejecucion

Desde la carpeta `match/`:

```bash
uvicorn match:app --reload --host 127.0.0.1 --port 8000
```

Prueba del endpoint principal:

```bash
curl -X POST "http://127.0.0.1:8000/clasificar" \
	-H "Content-Type: application/json" \
	-d '{
		"texto_convocatoria": "Programa de ayudas para innovacion agroalimentaria dirigido a PYMEs...",
		"perfil_cliente": "Empresa de software de trazabilidad con 5 anos de actividad..."
	}'
```

---

## Archivo de resultado de ejemplo

`resultado_clasificacion.json` contiene una salida de referencia con la estructura esperada del analisis.

Este archivo no se actualiza automaticamente por el endpoint en la version actual; se mantiene como ejemplo/documentacion de formato.

---

## Consideraciones y mejoras sugeridas

- Manejar errores de OpenAI con `try/except` y devolver `HTTPException` controlada.
- Validar que `confianza` pertenezca explicitamente a `{alta, media, baja}`.
- Anadir trazas y metricas basicas (latencia por llamada, numero de tokens, errores).
- Incluir tests unitarios para parsing de respuesta y contrato del endpoint.

# Documentación — Extractor de Convocatorias BDNS

## Descripción general

Servicio Flask que extrae automáticamente convocatorias de ayudas y subvenciones del BOE (o cualquier PDF oficial) y las enriquece consultando la API pública de la Base de Datos Nacional de Subvenciones (BDNS). Cada convocatoria es además clasificada por sector económico mediante la API de OpenAI.

El resultado se expone como endpoint REST y se persiste en un archivo JSON local.

---

## Tecnologías y dependencias

| Paquete | Versión | Uso |
|---|---|---|
| `pdfplumber` | 0.9.0 | Extracción de texto de PDFs |
| `requests` | 2.31.0 | Consultas a la API de BDNS |
| `Flask` | 2.3.3 | Servidor web / API REST |
| `python-dotenv` | 1.0.0 | Gestión de variables de entorno |
| `openai` | 1.30.0 | Clasificación de sector con GPT-3.5 |

Instalar dependencias:
```bash
pip install -r requirements.txt
```

---

## Variables de entorno

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
OPENAI_API_KEY=sk-...      # API key de OpenAI
PDF_PATH=ruta/al/boe.pdf   # Ruta absoluta o relativa al PDF de entrada
```

---

## Estructura del proyecto

```
extraer/
├── main.py              # Código principal
├── requirements.txt     # Dependencias Python
├── DOC.md               # Esta documentación
└── docs/
    ├── convocatoriasExtraidas.json   # Salida generada tras llamar al endpoint
    └── ultimasConvocatorias.pdf # pdf con convocatorias actuales
```

---

## Flujo de ejecución

```
PDF de entrada
     │
     ▼
extract_bdns_codes()        ← Extrae todos los códigos BDNS de 6 dígitos del PDF
     │
     ▼
get_convocatoria_from_api() ← Consulta la API de BDNS por cada código
     │
     ▼
classify_with_openai()      ← Clasifica el sector económico con GPT-3.5-turbo
     │
     ▼
convocatorias.json          ← JSON resultado guardado localmente
     │
     ▼
GET /extract                ← También devuelto como respuesta HTTP
```

---

## Funciones

### `classify_with_openai(text)`

Clasifica un texto libre en un sector económico usando GPT-3.5-turbo.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `text` | `str` | Descripción de la convocatoria (se usan los primeros 2000 caracteres) |

**Retorna:** `str` — nombre del sector, o `"N/A"` si falla.

---

### `extract_bdns_codes(pdf_path)`

Abre un PDF con `pdfplumber`, extrae todo el texto página a página y busca todos los números de 6 dígitos (códigos BDNS) mediante expresión regular. Elimina duplicados.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `pdf_path` | `str` | Ruta al archivo PDF |

**Retorna:** `list[str]` — lista de códigos BDNS únicos encontrados.

---

### `get_convocatoria_from_api(code)`

Consulta el endpoint público de BDNS:
```
GET https://www.infosubvenciones.es/bdnstrans/api/convocatorias?numConv={code}&vpd=GE
```

Construye un diccionario con los campos más relevantes de la convocatoria y llama a `classify_with_openai()` para añadir el campo `sectorAi`.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `code` | `str` | Código BDNS de 6 dígitos |

**Retorna:** `dict` con los siguientes campos, o `None` si la petición falla.

| Campo | Descripción |
|---|---|
| `id` | Identificador interno BDNS |
| `codigoBDNS` | Código numérico de la convocatoria |
| `tipoConvocatoria` | Tipo (subvención, préstamo, etc.) |
| `presupuestoTotal` | Importe total de la convocatoria |
| `fechaInicioSolicitud` | Fecha de apertura del plazo |
| `fechaFinSolicitud` | Fecha de cierre del plazo |
| `regiones` | Lista de regiones a las que aplica |
| `descripcion` | Texto descriptivo de la convocatoria |
| `tiposBeneficiarios` | Tipos de beneficiarios admitidos |
| `sectores` | Sectores según BDNS |
| `sectorAi` | Sector clasificado por OpenAI |
| `url` | URL de la petición realizada a la API |

---

### `extract_data_from_pdf(pdf_path)`

Orquesta el proceso completo: extrae códigos del PDF, consulta la API para cada uno e imprime el progreso por consola.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `pdf_path` | `str` | Ruta al archivo PDF |

**Retorna:** `dict` con la estructura:

```json
{
  "total_convocatorias": 42,
  "convocatorias": {
    "convocatoria_123456": { ... },
    "convocatoria_789012": { ... }
  },
  "metadata": {
    "archivo": "ruta/al/boe.pdf",
    "fuente": "BDNS",
    "pais": "España",
    "ano": 2026
  }
}
```

---

## API REST

### `GET /extract`

Ejecuta la extracción completa sobre el PDF indicado en `PDF_PATH`, guarda el resultado en `convocatorias.json` y devuelve el JSON en la respuesta.

**Respuesta exitosa `200 OK`:**
```json
{
  "total_convocatorias": 42,
  "convocatorias": { ... },
  "metadata": { ... }
}
```

---

## Ejecución

```bash
python main.py
```

El servidor arranca en modo debug en `http://127.0.0.1:5000`.

Para lanzar la extracción:
```bash
curl http://127.0.0.1:5000/extract
```

---

## Salida — `convocatorias.json`

Archivo JSON codificado en UTF-8 con indentación de 4 espacios. Se sobreescribe en cada llamada al endpoint.

Ejemplo de una convocatoria dentro del JSON:

```json
{
  "total_convocatorias": 1,
  "convocatorias": {
    "convocatoria_123456": {
      "id": "123456",
      "codigoBDNS": "123456",
      "tipoConvocatoria": "Subvención",
      "presupuestoTotal": 500000,
      "fechaInicioSolicitud": "2026-01-15",
      "fechaFinSolicitud": "2026-03-31",
      "regiones": ["Comunidad de Madrid"],
      "descripcion": "Ayudas para digitalización de pymes...",
      "tiposBeneficiarios": ["Pequeñas y medianas empresas"],
      "sectores": ["Industria manufacturera"],
      "sectorAi": "Tecnología e innovación",
      "url": "https://www.infosubvenciones.es/bdnstrans/api/convocatorias?numConv=123456&vpd=GE"
    }
  },
  "metadata": {
    "archivo": "boe_2026.pdf",
    "fuente": "BDNS",
    "pais": "España",
    "ano": 2026
  }
}
```

---

## Notas

- Los campos comentados en `get_convocatoria_from_api()` (instrumentos, organo, documentos, etc.) están disponibles en la API de BDNS pero han sido omitidos intencionalmente para mantener el JSON ligero. Se pueden descomentar si se necesitan.
- `classify_with_openai()` trunca el texto a 2000 caracteres para reducir el consumo de tokens.
- El timeout de las peticiones a BDNS es de 10 segundos por convocatoria.

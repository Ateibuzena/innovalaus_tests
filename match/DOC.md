
## Example Usage
uvicorn api:app --reload

```python
python match.py
```

This script analyzes a funding call (`CONVOCATORIA_TEXTO`) against a client profile (`PERFIL_CLIENTE`) and determines sector classification and eligibility.

### Output

The script generates:
- Console output with sector, eligibility status, confidence level, and key requirements
- `resultado_clasificacion.json` file with the structured analysis result

### Environment Setup

Create a `.env` file with your OpenAI API key:
```
OPENAI_API_KEY=your_key_here
```

### Dependencies

- `openai`
- `python-dotenv`

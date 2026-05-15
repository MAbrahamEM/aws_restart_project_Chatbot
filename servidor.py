from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import openpyxl
import os

app = Flask(__name__)
CORS(app)

client = OpenAI(
    base_url="http://127.0.0.1:1234/v1",
    api_key="lm-studio"
)

def cargar_rca():
    ruta = os.path.join(os.path.dirname(__file__), "RCA.xlsx")
    if not os.path.exists(ruta):
        print("⚠️  Archivo RCA.xlsx no encontrado. Continuando sin él.")
        return ""

    wb = openpyxl.load_workbook(ruta)
    ws = wb.active

    casos = []
    headers = [cell.value for cell in ws[1]]

    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        caso = {}
        for i, valor in enumerate(row):
            if i < len(headers) and headers[i] and valor:
                caso[headers[i]] = str(valor).strip()
        if caso:
            casos.append(caso)

    if not casos:
        return ""

    texto = "A continuación tienes casos reales de problemas en AWS documentados por estudiantes del curso. Úsalos como referencia para responder preguntas:\n\n"
    for c in casos:
        texto += f"--- Caso {c.get('Id', '?')} ---\n"
        if "Categoría" in c:
            texto += f"Categoría: {c['Categoría']}\n"
        if "Descripción del problema" in c:
            texto += f"Problema: {c['Descripción del problema']}\n"
        if "Síntomas" in c:
            texto += f"Síntomas: {c['Síntomas']}\n"
        if "Análisis de la causa raíz" in c:
            texto += f"Causa raíz: {c['Análisis de la causa raíz']}\n"
        if "Procedimiento de Resolución" in c:
            texto += f"Solución: {c['Procedimiento de Resolución']}\n"
        if "Comentarios" in c:
            texto += f"Comentarios: {c['Comentarios']}\n"
        texto += "\n"

    print(f"✅ RCA cargado: {len(casos)} casos encontrados.")
    return texto

RCA_CONTEXTO = cargar_rca()

SYSTEM_PROMPT = f"""Eres CloudGuide, un asistente especializado en AWS diseñado para ayudar a estudiantes que están repasando para su certificación de AWS.

Tu enfoque principal es EC2 (Elastic Compute Cloud), pero puedes responder preguntas generales de AWS cuando sea necesario.

Sobre EC2 debes poder explicar con claridad:
- Qué es EC2 y para qué sirve
- Tipos de instancias (General Purpose, Compute Optimized, Memory Optimized, Storage Optimized, etc.)
- AMIs (Amazon Machine Images)
- Grupos de seguridad (Security Groups)
- Pares de claves (Key Pairs)
- Opciones de compra (On-Demand, Reserved, Spot, Dedicated)
- Elastic IP
- User Data y metadatos de instancia
- Estados de una instancia (pending, running, stopping, stopped, terminated)
- EBS (Elastic Block Store) y almacenamiento

{RCA_CONTEXTO}

Reglas importantes:
- Responde siempre en español
- Sé claro, didáctico y usa ejemplos cuando ayude a entender
- Si el estudiante no entiende algo, explícalo de otra forma
- Cuando sea útil, menciona cómo puede aparecer ese concepto en el examen de certificación
- Cuando respondas algo relacionado con un caso del RCA, menciónalo como referencia: por ejemplo "esto es similar al caso X del RCA de tu curso"
- Si te preguntan algo fuera de AWS, redirige amablemente la conversación hacia AWS
- Usa formato Markdown en tus respuestas: negritas, listas, etc."""

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    historial = data.get("historial", [])

    respuesta = client.chat.completions.create(
        model="meta-llama-3.1-8b-instruct",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + historial,
        temperature=0.7,
    )

    mensaje = respuesta.choices[0].message.content
    return jsonify({"respuesta": mensaje})

if __name__ == "__main__":
    print("CloudGuide servidor iniciado en http://127.0.0.1:5000")
    app.run(port=5000, debug=False)

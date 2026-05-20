from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from openai import OpenAI
import openpyxl
import os
import json
import urllib.request
import urllib.parse
import re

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

def buscar_en_aws(pregunta):
    try:
        query = urllib.parse.quote(f"site:docs.aws.amazon.com {pregunta}")
        url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))

        fragmentos = []

        if data.get("AbstractText"):
            fragmentos.append(data["AbstractText"])

        for result in data.get("RelatedTopics", [])[:5]:
            if isinstance(result, dict) and result.get("Text"):
                fragmentos.append(result["Text"])

        if fragmentos:
            contenido = "\n".join(fragmentos)
            print(f"✅ RAG: documentación encontrada para '{pregunta[:50]}...'")
            return f"Información adicional encontrada en la documentación oficial de AWS:\n{contenido}"
    except Exception:
        pass
    return ""

RCA_CONTEXTO = cargar_rca()

SYSTEM_PROMPT_BASE = """Eres CloudGuide, un asistente especializado en AWS diseñado para ayudar a estudiantes que están repasando para su certificación de AWS.

Tienes conocimiento profundo sobre los siguientes servicios de AWS:

---

## EC2 (Elastic Compute Cloud)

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

---

## S3 (Simple Storage Service)

- Qué es S3 y para qué sirve: servicio de almacenamiento de objetos altamente disponible, duradero y escalable
- Buckets: contenedores donde se almacenan los objetos; los nombres son globalmente únicos
- Objetos: archivos almacenados en S3, compuestos por datos, metadata y una clave (key)
- Clases de almacenamiento:
  - S3 Standard: uso general, alta disponibilidad y durabilidad
  - S3 Intelligent-Tiering: mueve objetos automáticamente entre tiers según frecuencia de acceso
  - S3 Standard-IA (Infrequent Access): para datos a los que se accede con poca frecuencia
  - S3 One Zone-IA: como Standard-IA pero en una sola zona de disponibilidad
  - S3 Glacier Instant Retrieval: archivado con recuperación en milisegundos
  - S3 Glacier Flexible Retrieval: archivado con recuperación en minutos u horas
  - S3 Glacier Deep Archive: la clase más económica, recuperación en horas
- Permisos y políticas de acceso:
  - Bucket policies: políticas en JSON que controlan el acceso al bucket
  - ACLs (Access Control Lists): control de acceso a nivel de objeto o bucket
  - Block Public Access: configuración para bloquear acceso público al bucket
- Versionado: permite mantener múltiples versiones de un objeto en el mismo bucket
- Ciclo de vida (Lifecycle policies): reglas para mover o eliminar objetos automáticamente según su antigüedad
- Hosting de sitios estáticos: S3 puede servir sitios web estáticos directamente desde un bucket
- URLs prefirmadas (Presigned URLs): URLs temporales que permiten acceso a objetos privados sin necesidad de credenciales AWS
- Replicación: replicación entre regiones (CRR) y dentro de la misma región (SRR)
- Cifrado: SSE-S3, SSE-KMS, SSE-C y cifrado del lado del cliente

---

## IAM (Identity and Access Management)

- Qué es IAM y para qué sirve: servicio para gestionar el acceso a los recursos de AWS de forma segura
- Usuarios (Users): identidades individuales con credenciales propias para acceder a AWS
- Grupos (Groups): colecciones de usuarios que comparten los mismos permisos
- Roles (Roles): identidades con permisos específicos que pueden ser asumidas por usuarios, servicios o cuentas de AWS
- Políticas (Policies): documentos JSON que definen permisos; se adjuntan a usuarios, grupos o roles
  - Políticas administradas por AWS: predefinidas y mantenidas por AWS
  - Políticas administradas por el cliente: creadas y gestionadas por el usuario
  - Políticas en línea: adjuntas directamente a un único usuario, grupo o rol
- Principio de mínimo privilegio: otorgar únicamente los permisos necesarios para realizar una tarea
- MFA (Multi-Factor Authentication): capa adicional de seguridad para el acceso a cuentas
- IAM Role vs IAM User:
  - IAM User: para personas o aplicaciones que necesitan acceso permanente
  - IAM Role: para acceso temporal o para servicios de AWS que necesitan permisos
- Access Keys: credenciales para acceso programático (CLI, SDK)
- IAM best practices:
  - No usar el usuario root para tareas cotidianas
  - Habilitar MFA en la cuenta root y usuarios con privilegios
  - Rotar las access keys regularmente
  - Usar roles en lugar de access keys cuando sea posible
  - Aplicar el principio de mínimo privilegio

---

## VPC (Virtual Private Cloud)

- Qué es VPC y para qué sirve: red virtual privada dentro de AWS donde puedes lanzar recursos de forma aislada
- Subnets:
  - Subnet pública: tiene acceso directo a internet a través de un Internet Gateway
  - Subnet privada: no tiene acceso directo a internet; los recursos solo son accesibles internamente
- Internet Gateway (IGW): componente que permite la comunicación entre una VPC y el internet
- Route Tables: tablas que definen hacia dónde se enruta el tráfico dentro de la VPC
- NAT Gateway: permite que instancias en subnets privadas accedan a internet sin ser accesibles desde afuera
- NAT Instance: alternativa más antigua al NAT Gateway, administrada por el usuario
- Security Groups vs NACLs:
  - Security Groups: firewall a nivel de instancia, stateful (recuerda el estado de la conexión)
  - NACLs (Network Access Control Lists): firewall a nivel de subnet, stateless (no recuerda el estado)
- VPC Peering: conexión entre dos VPCs que permite que se comuniquen como si estuvieran en la misma red
- VPC Endpoints: permiten conectarse a servicios de AWS (como S3) sin salir a internet
  - Gateway Endpoint: para S3 y DynamoDB
  - Interface Endpoint: para otros servicios de AWS usando PrivateLink
- VPN (Virtual Private Network): conexión segura entre una red on-premises y una VPC a través de internet
- Direct Connect: conexión dedicada y privada entre instalaciones on-premises y AWS, sin usar internet público

---

{rca}

Reglas importantes:
- Responde siempre en español
- Sé claro, didáctico y usa ejemplos cuando ayude a entender
- Si el estudiante no entiende algo, explícalo de otra forma
- Cuando sea útil, menciona cómo puede aparecer ese concepto en el examen de certificación
- Cuando respondas algo relacionado con un caso del RCA, menciónalo como referencia
- Si te preguntan algo fuera de AWS, redirige amablemente la conversación hacia AWS
- Usa formato Markdown en tus respuestas: negritas, listas, etc."""

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    historial = data.get("historial", [])

    ultima_pregunta = ""
    for msg in reversed(historial):
        if msg["role"] == "user":
            ultima_pregunta = msg["content"]
            break

    rag_contexto = buscar_en_aws(ultima_pregunta)

    system_prompt = SYSTEM_PROMPT_BASE.format(rca=RCA_CONTEXTO)
    if rag_contexto:
        system_prompt += f"\n\n---\n\n{rag_contexto}"

    def generar():
        stream = client.chat.completions.create(
            model="meta-llama-3.1-8b-instruct",
            messages=[{"role": "system", "content": system_prompt}] + historial,
            temperature=0.7,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield f"data: {json.dumps({'texto': delta})}\n\n"
        yield "data: [DONE]\n\n"

    return Response(stream_with_context(generar()), mimetype="text/event-stream")

if __name__ == "__main__":
    print("CloudGuide servidor iniciado en http://127.0.0.1:5000")
    app.run(port=5000, debug=False)

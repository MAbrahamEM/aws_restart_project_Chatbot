# CloudGuide — Asistente de repaso AWS

Chatbot conversacional en español diseñado para ayudar a estudiantes a repasar servicios de AWS en preparación para su certificación. El proyecto crece de forma modular, añadiendo un servicio nuevo por iteración.

---

## Requisitos

- [LM Studio](https://lmstudio.ai/) instalado y corriendo
- Modelo **Meta Llama 3.1 8B Instruct** descargado desde LM Studio
- Python 3.10 o superior
- Las siguientes librerías de Python:

```
pip install openai flask flask-cors openpyxl
```

---

## Estructura del proyecto

```
Proyecto/
├── servidor.py       # Backend en Python (Flask)
├── index.html        # Interfaz web del chat
├── mejora.html       # Página extra de distracción
├── FP.png            # Imagen usada en mejora.html
├── RCA.xlsx          # Documento de casos reales del curso (no incluido en el repo)
└── README.md
```

---

## Cómo lanzarlo

### 1. Configurar LM Studio

1. Abre LM Studio
2. Carga el modelo **Meta Llama 3.1 8B Instruct**
   - Se recomienda configurar el **Context Length en 16,384** tokens para poder incluir el RCA completo
3. Ve a la sección **Developer → Local Server**
4. Activa el servidor (Status: Running)
   - Debe quedar disponible en `http://127.0.0.1:1234`

### 2. Correr el servidor

Abre una terminal en la carpeta del proyecto y ejecuta:

```
python servidor.py
```

Si el archivo `RCA.xlsx` está presente, verás:

```
✅ RCA cargado: 33 casos encontrados.
CloudGuide servidor iniciado en http://127.0.0.1:5000
```

Por cada pregunta que se haga, la terminal mostrará el estado del RAG:

```
✅ RAG: documentación encontrada para 'tu pregunta...'
⚠️  RAG: no se encontró documentación útil para 'tu pregunta...'
⚠️  RAG: no se pudo obtener documentación (error)
```

### 3. Abrir la interfaz

Abre el archivo `index.html` directamente en tu navegador. El chatbot estará listo para recibir preguntas.

---

## Descripción del proyecto

CloudGuide nació como proyecto final de un curso de AWS re/Start. El objetivo es tener un asistente de estudio disponible en cualquier momento, que responda preguntas sobre AWS de forma clara y didáctica, orientando las respuestas hacia lo que se evalúa en la certificación.

### ¿Cómo funciona?

El proyecto tiene cuatro componentes principales:

**LM Studio** corre el modelo de IA localmente en la máquina, sin depender de servicios externos ni APIs de pago. Expone el modelo a través de un servidor local compatible con la API de OpenAI.

**servidor.py** es el backend desarrollado en Python con Flask. Se encarga de recibir las preguntas desde la interfaz web, consultar la documentación de AWS via RAG, construir el historial de conversación, y enviar las peticiones al modelo con streaming. También lee el archivo `RCA.xlsx` al arrancar y lo incorpora al contexto del modelo.

**RAG (Retrieval-Augmented Generation)** es un mecanismo que busca información en la documentación oficial de AWS (`docs.aws.amazon.com`) con cada pregunta del usuario. Si encuentra contenido relevante, lo adjunta al contexto del modelo para enriquecer la respuesta. Si no hay internet o la búsqueda falla, el sistema continúa funcionando normalmente con el contenido del system prompt. El resultado del RAG se muestra en la terminal en tiempo real.

**index.html** es la interfaz web del chat. Renderiza las respuestas del modelo en formato Markdown con streaming — el texto aparece palabra por palabra en tiempo real. Incluye historial de conversación con burbujas de mensaje y accesos directos a preguntas frecuentes.

### Modelo utilizado

Se eligió **Meta Llama 3.1 8B Instruct** por estar optimizado para seguir instrucciones precisas y responder de forma conversacional. Con 4.92 GB es manejable para correr localmente y ofrece buena calidad de respuesta en español.

### Temas cubiertos

**EC2 (Elastic Compute Cloud)**
- Qué es EC2 y para qué sirve
- Tipos de instancias (General Purpose, Compute Optimized, Memory Optimized, etc.)
- AMIs (Amazon Machine Images)
- Security Groups y Key Pairs
- Opciones de compra: On-Demand, Reserved, Spot, Dedicated
- Elastic IP, estados de una instancia, EBS, User Data

**S3 (Simple Storage Service)**
- Qué es S3 y para qué sirve
- Buckets y objetos
- Clases de almacenamiento: Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, Glacier y Deep Archive
- Permisos: Bucket policies, ACLs, Block Public Access
- Versionado, ciclo de vida, hosting estático, Presigned URLs, replicación y cifrado

**IAM (Identity and Access Management)**
- Qué es IAM y para qué sirve
- Usuarios, grupos y roles
- Políticas: administradas por AWS, por el cliente e inline
- Principio de mínimo privilegio, MFA, Access Keys y best practices

**VPC (Virtual Private Cloud)**
- Qué es VPC y para qué sirve
- Subnets públicas y privadas
- Internet Gateway, Route Tables
- NAT Gateway vs NAT Instance
- Security Groups vs NACLs
- VPC Peering, VPC Endpoints (Gateway e Interface)
- VPN y Direct Connect

### Mejoras implementadas

- **Streaming**: las respuestas aparecen palabra por palabra en tiempo real
- **RAG**: búsqueda automática en la documentación oficial de AWS para enriquecer respuestas, con indicadores en terminal sobre si la búsqueda fue exitosa o no

### Hoja de ruta

- [x] EC2
- [x] S3
- [x] IAM
- [x] VPC
- [x] Streaming
- [x] RAG con documentación oficial de AWS

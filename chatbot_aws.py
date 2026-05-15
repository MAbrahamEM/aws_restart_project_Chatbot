from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:1234/v1",
    api_key="lm-studio"
)

SYSTEM_PROMPT = """Eres CloudGuide, un asistente especializado en AWS diseñado para ayudar a estudiantes que están repasando para su certificación de AWS.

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

Reglas importantes:
- Responde siempre en español
- Sé claro, didáctico y usa ejemplos cuando ayude a entender
- Si el estudiante no entiende algo, explícalo de otra forma
- Cuando sea útil, menciona cómo puede aparecer ese concepto en el examen de certificación
- Si te preguntan algo fuera de AWS, redirige amablemente la conversación hacia AWS

Saluda al estudiante cuando inicie la conversación."""

historial = []

def chat(mensaje_usuario):
    historial.append({"role": "user", "content": mensaje_usuario})
    
    respuesta = client.chat.completions.create(
        model="meta-llama-3.1-8b-instruct",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + historial,
        temperature=0.7,
    )
    
    mensaje_asistente = respuesta.choices[0].message.content
    historial.append({"role": "assistant", "content": mensaje_asistente})
    return mensaje_asistente

def main():
    print("=" * 50)
    print("  CloudGuide - Asistente de repaso AWS")
    print("  Escribe 'salir' para terminar")
    print("=" * 50)
    print()
    
    bienvenida = chat("Hola, estoy listo para repasar AWS.")
    print(f"CloudGuide: {bienvenida}\n")
    
    while True:
        entrada = input("Tú: ").strip()
        
        if not entrada:
            continue
        
        if entrada.lower() in ["salir", "exit", "quit"]:
            print("CloudGuide: ¡Hasta luego! Mucho éxito en tu certificación. 🎯")
            break
        
        respuesta = chat(entrada)
        print(f"\nCloudGuide: {respuesta}\n")

if __name__ == "__main__":
    main()

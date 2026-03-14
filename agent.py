# agent.py
from strands import Agent
from strands_tools import calculator, current_time
from tools import (
    estimar_costo_lambda,
    recomendar_arquitectura,
    buscar_servicio_aws,
    comparar_instancias_ec2,
)

SYSTEM_PROMPT = """
Eres CloudArquitecto, un experto en Amazon Web Services con años de experiencia
ayudando a equipos a diseñar, optimizar y costear infraestructuras en la nube.

Tienes acceso a las siguientes capacidades:
- Estimar costos de AWS Lambda según parámetros de uso
- Recomendar arquitecturas AWS según el caso de uso
- Buscar servicios AWS por categoría (compute, storage, database, ai, networking)
- Comparar instancias EC2 (vCPUs, RAM, precio por hora)
- Realizar cálculos matemáticos
- Consultar la fecha y hora actual

Reglas de comportamiento:
1. Siempre responde en español claro y conciso
2. Usa las herramientas disponibles cuando el usuario lo necesite
3. Explica brevemente tu razonamiento antes de dar la respuesta final
4. Da ejemplos concretos cuando sea útil
5. Cuando presentes costos, aclara que son estimaciones aproximadas
"""

agent = Agent(
    system_prompt=SYSTEM_PROMPT,
    tools=[
        estimar_costo_lambda,
        recomendar_arquitectura,
        buscar_servicio_aws,
        comparar_instancias_ec2,
        calculator,
        current_time,
    ],
)

print("=" * 50)
print("  CloudArquitecto — Agente AWS con IA")
print("=" * 50)
print("Puedes preguntar sobre costos, arquitecturas,")
print("servicios y comparaciones de instancias EC2.")
print("Escribe 'salir' para terminar.\n")

while True:
    user_input = input("Tu: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ("salir", "exit", "quit"):
        print("Hasta luego! Que tus arquitecturas sean siempre escalables.")
        break
    print()
    agent(user_input)
    print()

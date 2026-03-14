# CloudArquitecto — Agente de IA con AWS

Agente conversacional construido con **Strands Agents**, **Amazon Bedrock** y desarrollado en **Kiro IDE**.  
Responde preguntas sobre AWS: costos, arquitecturas, servicios e instancias EC2.

---

## Requisitos

- Python 3.10+
- Cuenta AWS con acceso a Amazon Bedrock (Claude Sonnet habilitado)
- AWS CLI configurado (`aws configure`)

---

## Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/TU_USUARIO/mi-agente-aws.git
cd mi-agente-aws

# 2. Crear y activar entorno virtual
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar credenciales AWS
aws configure
```

---

## Uso

```bash
python agent.py
```

---

## Herramientas disponibles

| Herramienta | Descripción | Ejemplo de pregunta |
|---|---|---|
| `estimar_costo_lambda` | Calcula el costo mensual de AWS Lambda | *"¿Cuánto costaría Lambda con 10M invocaciones, 500ms y 512MB?"* |
| `recomendar_arquitectura` | Sugiere arquitectura AWS según el caso de uso | *"¿Qué arquitectura necesito para una API REST escalable?"* |
| `buscar_servicio_aws` | Lista servicios AWS por categoría | *"¿Qué servicios de base de datos tiene AWS?"* |
| `comparar_instancias_ec2` | Compara dos tipos de instancias EC2 | *"¿Cuál es mejor para una app web, t3.micro o t3.small?"* |
| `calculator` (built-in) | Realiza cálculos matemáticos | *"¿Cuánto es el 18% de 450 dólares?"* |
| `current_time` (built-in) | Consulta la fecha y hora actual | *"¿Qué día y hora es hoy?"* |

---

## Estructura del proyecto

```
mi-agente-aws/
├── agent.py          # Agente principal con system prompt y herramientas
├── tools.py          # Herramientas personalizadas con @tool
├── requirements.txt  # Dependencias del proyecto
├── .env.example      # Variables de entorno de ejemplo
├── .gitignore
├── evidencia.png     # Captura del agente en acción
└── README.md
```

---

## Workshop

Proyecto creado durante el workshop **"Agentes de IA con AWS: Kiro + Amazon Bedrock + Strands Agents"** — 2025.

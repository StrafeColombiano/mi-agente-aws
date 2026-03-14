# tools.py
from strands import tool
import json


@tool
def estimar_costo_lambda(
    invocaciones_mes: int,
    duracion_ms: int,
    memoria_mb: int,
) -> str:
    """
    Estima el costo mensual de AWS Lambda basado en parámetros de uso.

    El precio de Lambda se compone de dos partes: costo por solicitudes y
    costo por tiempo de cómputo (GB-segundos). El primer millón de
    invocaciones y los primeros 400,000 GB-segundos son gratuitos cada mes.

    Args:
        invocaciones_mes: Número total de invocaciones por mes.
        duracion_ms: Duración promedio de cada invocación en milisegundos.
        memoria_mb: Memoria asignada a la función Lambda en MB (128 a 10240).

    Returns:
        str: JSON con el desglose detallado del costo estimado en USD.
    """
    # Precios públicos de Lambda (us-east-1, sin capa gratuita en cómputo aquí)
    PRECIO_POR_SOLICITUD = 0.0000002       # USD por solicitud
    PRECIO_GB_SEG = 0.0000166667           # USD por GB-segundo
    SOLICITUDES_GRATUITAS = 1_000_000
    GB_SEG_GRATUITOS = 400_000

    gb_seg_total = (memoria_mb / 1024) * (duracion_ms / 1000) * invocaciones_mes

    gb_seg_facturables = max(0, gb_seg_total - GB_SEG_GRATUITOS)
    costo_computo = gb_seg_facturables * PRECIO_GB_SEG

    invocaciones_facturables = max(0, invocaciones_mes - SOLICITUDES_GRATUITAS)
    costo_solicitudes = invocaciones_facturables * PRECIO_POR_SOLICITUD

    total = costo_computo + costo_solicitudes

    return json.dumps(
        {
            "invocaciones_mes": invocaciones_mes,
            "duracion_ms": duracion_ms,
            "memoria_mb": memoria_mb,
            "gb_segundos_total": round(gb_seg_total, 2),
            "gb_segundos_facturables": round(gb_seg_facturables, 2),
            "costo_computo_usd": round(costo_computo, 4),
            "costo_solicitudes_usd": round(costo_solicitudes, 4),
            "total_estimado_usd": round(total, 4),
            "nota": (
                "Primer millón de solicitudes y 400,000 GB-segundos "
                "son gratuitos cada mes. Precios aproximados de us-east-1."
            ),
        },
        ensure_ascii=False,
        indent=2,
    )


@tool
def recomendar_arquitectura(caso_uso: str) -> str:
    """
    Recomienda una arquitectura AWS completa para un caso de uso específico.

    Analiza el tipo de aplicación y devuelve los servicios AWS recomendados,
    organizados por capa (frontend, backend, datos, seguridad).

    Args:
        caso_uso: Tipo de aplicación o sistema. Opciones válidas:
            - api_rest: API REST tradicional con autenticación
            - streaming: Procesamiento de datos en tiempo real
            - ml_inference: Inferencia de modelos de ML / IA generativa
            - static_web: Sitio web estático o SPA
            - batch: Procesamiento por lotes (ETL, reportes)
            - microservices: Arquitectura de microservicios en contenedores

    Returns:
        str: JSON con la arquitectura recomendada por capas y notas adicionales.
    """
    arquitecturas = {
        "api_rest": {
            "descripcion": "API REST escalable con autenticación y base de datos",
            "capas": {
                "entrada": "API Gateway (REST o HTTP API)",
                "computo": "AWS Lambda (funciones por endpoint) o ECS Fargate",
                "datos": "DynamoDB (NoSQL) o Aurora Serverless (SQL)",
                "autenticacion": "Amazon Cognito + JWT",
                "monitoreo": "CloudWatch + X-Ray",
            },
            "notas": "Usa HTTP API en API Gateway si no necesitas autorizadores Lambda; es 70% más barato que REST API.",
        },
        "streaming": {
            "descripcion": "Ingesta y procesamiento de eventos en tiempo real",
            "capas": {
                "ingesta": "Amazon Kinesis Data Streams o MSK (Kafka gestionado)",
                "procesamiento": "AWS Lambda (trigger Kinesis) o Kinesis Data Analytics",
                "almacenamiento_frio": "S3 + Kinesis Data Firehose",
                "consultas": "Amazon Athena + Glue Catalog",
                "visualizacion": "Amazon QuickSight",
            },
            "notas": "Para <1 MB/s usa Kinesis; para >1 MB/s evalúa MSK.",
        },
        "ml_inference": {
            "descripcion": "Servicio de inferencia de modelos ML o IA generativa",
            "capas": {
                "entrada": "API Gateway + Lambda (orquestación)",
                "inferencia_llm": "Amazon Bedrock (Claude, Titan, Llama)",
                "inferencia_custom": "SageMaker Endpoint (modelos propios)",
                "almacenamiento_modelos": "S3 + ECR (imágenes Docker)",
                "cache": "ElastiCache Redis (respuestas frecuentes)",
            },
            "notas": "Usa Bedrock para LLMs sin gestión de infraestructura; SageMaker para modelos propios.",
        },
        "static_web": {
            "descripcion": "Sitio web estático, SPA o landing page de alta disponibilidad",
            "capas": {
                "almacenamiento": "S3 (hosting estático)",
                "cdn": "CloudFront (distribución global, caché en edge)",
                "dns": "Route 53 (dominio y health checks)",
                "ssl": "AWS Certificate Manager (ACM) - certificado gratuito",
                "formularios": "Lambda + SES (para formularios de contacto)",
            },
            "notas": "Costo mensual típico para sitio pequeño: <1 USD. CloudFront tiene capa gratuita de 1 TB/mes.",
        },
        "batch": {
            "descripcion": "Procesamiento por lotes: ETL, reportes, transformación de datos",
            "capas": {
                "trigger": "S3 Event Notification o EventBridge Scheduler",
                "orquestacion": "AWS Step Functions (flujos complejos)",
                "computo": "AWS Batch (trabajos pesados) o Lambda (livianos)",
                "datos_entrada": "S3 o RDS",
                "datos_salida": "S3 + Athena o Redshift",
                "notificaciones": "SNS + SES",
            },
            "notas": "AWS Batch usa EC2 Spot para reducir costos hasta 90%.",
        },
        "microservices": {
            "descripcion": "Arquitectura de microservicios en contenedores",
            "capas": {
                "orquestacion": "Amazon EKS (Kubernetes gestionado) o ECS Fargate",
                "registro": "Amazon ECR (imágenes Docker)",
                "service_mesh": "AWS App Mesh o ECS Service Connect",
                "balanceo": "Application Load Balancer (ALB)",
                "secretos": "AWS Secrets Manager + Parameter Store",
                "ci_cd": "CodePipeline + CodeBuild + ECR",
            },
            "notas": "ECS Fargate elimina la gestión de nodos; EKS da más control con Kubernetes estándar.",
        },
    }

    clave = caso_uso.lower().replace(" ", "_").replace("-", "_")
    if clave in arquitecturas:
        return json.dumps(arquitecturas[clave], ensure_ascii=False, indent=2)

    return json.dumps(
        {
            "error": f"Caso de uso '{caso_uso}' no reconocido.",
            "casos_disponibles": list(arquitecturas.keys()),
        },
        ensure_ascii=False,
    )


@tool
def buscar_servicio_aws(categoria: str) -> str:
    """
    Lista los principales servicios de AWS agrupados por categoría.

    Útil para explorar qué opciones existen en un área específica antes
    de elegir la tecnología más adecuada para un proyecto.

    Args:
        categoria: Área de AWS a consultar. Opciones:
            compute, storage, database, ai, networking,
            security, devops, analytics, messaging.

    Returns:
        str: JSON con los servicios de la categoría y su descripción corta.
    """
    catalogo = {
        "compute": {
            "EC2": "Máquinas virtuales escalables (IaaS)",
            "Lambda": "Funciones serverless, pago por uso (FaaS)",
            "ECS": "Orquestación de contenedores Docker",
            "EKS": "Kubernetes gestionado",
            "Fargate": "Contenedores sin gestión de servidores",
            "Lightsail": "VPS sencillo, ideal para proyectos pequeños",
        },
        "storage": {
            "S3": "Almacenamiento de objetos ilimitado y duradero",
            "EBS": "Volúmenes de bloque para EC2 (SSD/HDD)",
            "EFS": "Sistema de archivos compartido NFS escalable",
            "Glacier": "Archivado de datos de largo plazo, muy económico",
            "FSx": "Sistemas de archivos gestionados (Windows, Lustre)",
        },
        "database": {
            "RDS": "Bases de datos relacionales gestionadas (MySQL, PostgreSQL, etc.)",
            "Aurora": "SQL compatible MySQL/PostgreSQL, serverless disponible",
            "DynamoDB": "NoSQL clave-valor, rendimiento de milisegundos a escala",
            "ElastiCache": "Caché en memoria Redis o Memcached",
            "Neptune": "Base de datos de grafos gestionada",
            "Timestream": "Base de datos de series temporales",
        },
        "ai": {
            "Bedrock": "Acceso a LLMs (Claude, Llama, Titan) sin infraestructura",
            "SageMaker": "Plataforma completa de ML: entrenamiento e inferencia",
            "Rekognition": "Análisis de imágenes y video con IA",
            "Comprehend": "NLP: sentimiento, entidades, clasificación de texto",
            "Textract": "Extracción de texto y datos de documentos y PDFs",
            "Polly": "Texto a voz con voces naturales",
            "Transcribe": "Transcripción automática de audio a texto",
        },
        "networking": {
            "VPC": "Red privada virtual aislada en AWS",
            "CloudFront": "CDN global con más de 400 puntos de presencia",
            "Route 53": "DNS escalable con health checks y routing inteligente",
            "ALB/NLB": "Balanceadores de carga de aplicación y red",
            "Direct Connect": "Conexión dedicada entre tu datacenter y AWS",
            "Transit Gateway": "Hub centralizado para conectar múltiples VPCs",
        },
        "security": {
            "IAM": "Gestión de identidades y permisos",
            "Cognito": "Autenticación de usuarios (OAuth2, SAML, OIDC)",
            "Secrets Manager": "Gestión segura de secretos y credenciales",
            "WAF": "Firewall de aplicaciones web",
            "Shield": "Protección DDoS (Standard gratuito, Advanced de pago)",
            "GuardDuty": "Detección de amenazas con ML",
        },
        "devops": {
            "CodePipeline": "CI/CD nativo de AWS",
            "CodeBuild": "Compilación y pruebas en la nube",
            "CodeDeploy": "Despliegues automatizados a EC2, Lambda, ECS",
            "ECR": "Registro privado de imágenes Docker",
            "CloudFormation": "Infraestructura como código (IaC) nativo de AWS",
            "CDK": "IaC con lenguajes de programación (Python, TypeScript, etc.)",
        },
        "analytics": {
            "Athena": "Consultas SQL sobre S3 sin infraestructura",
            "Redshift": "Data warehouse columnar a escala de petabytes",
            "Glue": "ETL serverless y catálogo de datos",
            "Kinesis": "Ingesta y procesamiento de streams en tiempo real",
            "QuickSight": "Business Intelligence y dashboards",
        },
        "messaging": {
            "SQS": "Cola de mensajes gestionada (desacoplamiento de servicios)",
            "SNS": "Notificaciones pub/sub (email, SMS, Lambda, HTTP)",
            "EventBridge": "Bus de eventos serverless para arquitecturas event-driven",
            "SES": "Envío de correos electrónicos a escala",
            "MSK": "Apache Kafka gestionado",
        },
    }

    cat = categoria.lower().strip()
    if cat not in catalogo:
        return json.dumps(
            {
                "error": f"Categoría '{categoria}' no encontrada.",
                "categorias_disponibles": list(catalogo.keys()),
            },
            ensure_ascii=False,
        )

    return json.dumps(
        {"categoria": cat, "servicios": catalogo[cat]},
        ensure_ascii=False,
        indent=2,
    )


@tool
def comparar_instancias_ec2(instancia_a: str, instancia_b: str) -> str:
    """
    Compara dos tipos de instancias EC2 mostrando sus características principales.

    Devuelve vCPUs, RAM, precio por hora (bajo demanda, us-east-1) y
    una recomendación de uso para cada instancia, facilitando la elección
    entre opciones similares.

    Args:
        instancia_a: Nombre del primer tipo de instancia EC2 (ej: t3.micro).
        instancia_b: Nombre del segundo tipo de instancia EC2 (ej: t3.small).

    Returns:
        str: JSON con la comparación detallada y una recomendación.
    """
    # Datos aproximados: vCPUs, RAM GB, precio On-Demand USD/hora (us-east-1, Linux)
    catalogo_ec2 = {
        # Familia T3 (Burstable)
        "t3.nano":    {"vcpus": 2,  "ram_gb": 0.5,  "precio_hr": 0.0052,  "familia": "Burstable", "uso": "Microservicios muy livianos, entornos de dev"},
        "t3.micro":   {"vcpus": 2,  "ram_gb": 1,    "precio_hr": 0.0104,  "familia": "Burstable", "uso": "Sitios web pequeños, entornos de desarrollo/testing"},
        "t3.small":   {"vcpus": 2,  "ram_gb": 2,    "precio_hr": 0.0208,  "familia": "Burstable", "uso": "Apps web pequeñas, blogs, bases de datos de desarrollo"},
        "t3.medium":  {"vcpus": 2,  "ram_gb": 4,    "precio_hr": 0.0416,  "familia": "Burstable", "uso": "Aplicaciones web de tráfico moderado"},
        "t3.large":   {"vcpus": 2,  "ram_gb": 8,    "precio_hr": 0.0832,  "familia": "Burstable", "uso": "Aplicaciones que requieren más RAM que CPU"},
        "t3.xlarge":  {"vcpus": 4,  "ram_gb": 16,   "precio_hr": 0.1664,  "familia": "Burstable", "uso": "Cargas de trabajo medianas con picos ocasionales"},
        "t3.2xlarge": {"vcpus": 8,  "ram_gb": 32,   "precio_hr": 0.3328,  "familia": "Burstable", "uso": "Cargas de trabajo grandes con picos ocasionales"},
        # Familia M6i (Propósito General)
        "m6i.large":   {"vcpus": 2,  "ram_gb": 8,   "precio_hr": 0.096,   "familia": "Propósito General", "uso": "Servidores de aplicaciones, backends de producción"},
        "m6i.xlarge":  {"vcpus": 4,  "ram_gb": 16,  "precio_hr": 0.192,   "familia": "Propósito General", "uso": "Aplicaciones empresariales, servidores de bases de datos medianos"},
        "m6i.2xlarge": {"vcpus": 8,  "ram_gb": 32,  "precio_hr": 0.384,   "familia": "Propósito General", "uso": "Aplicaciones de alto tráfico, servidores de caché"},
        "m6i.4xlarge": {"vcpus": 16, "ram_gb": 64,  "precio_hr": 0.768,   "familia": "Propósito General", "uso": "Bases de datos grandes, servidores de análisis"},
        # Familia C6i (Optimizada para Cómputo)
        "c6i.large":   {"vcpus": 2,  "ram_gb": 4,   "precio_hr": 0.085,   "familia": "Optimizada para cómputo", "uso": "Servidores web de alto rendimiento, procesamiento batch"},
        "c6i.xlarge":  {"vcpus": 4,  "ram_gb": 8,   "precio_hr": 0.17,    "familia": "Optimizada para cómputo", "uso": "Codificación de video, modelado científico"},
        "c6i.2xlarge": {"vcpus": 8,  "ram_gb": 16,  "precio_hr": 0.34,    "familia": "Optimizada para cómputo", "uso": "Gaming, HPC, análisis financiero"},
        # Familia R6i (Optimizada para Memoria)
        "r6i.large":   {"vcpus": 2,  "ram_gb": 16,  "precio_hr": 0.1512,  "familia": "Optimizada para memoria", "uso": "Bases de datos en memoria, SAP, Redis grande"},
        "r6i.xlarge":  {"vcpus": 4,  "ram_gb": 32,  "precio_hr": 0.3024,  "familia": "Optimizada para memoria", "uso": "Aplicaciones de análisis en memoria, SAP HANA"},
        "r6i.2xlarge": {"vcpus": 8,  "ram_gb": 64,  "precio_hr": 0.6048,  "familia": "Optimizada para memoria", "uso": "Bases de datos de alto rendimiento, Elasticsearch grande"},
    }

    a = instancia_a.lower().strip()
    b = instancia_b.lower().strip()

    errores = []
    if a not in catalogo_ec2:
        errores.append(f"Instancia '{instancia_a}' no encontrada en el catálogo.")
    if b not in catalogo_ec2:
        errores.append(f"Instancia '{instancia_b}' no encontrada en el catálogo.")
    if errores:
        return json.dumps(
            {
                "errores": errores,
                "instancias_disponibles": sorted(catalogo_ec2.keys()),
            },
            ensure_ascii=False,
        )

    info_a = catalogo_ec2[a]
    info_b = catalogo_ec2[b]

    costo_mes_a = round(info_a["precio_hr"] * 24 * 30, 2)
    costo_mes_b = round(info_b["precio_hr"] * 24 * 30, 2)

    # Recomendación simple basada en ratio precio/RAM
    ratio_a = info_a["precio_hr"] / info_a["ram_gb"]
    ratio_b = info_b["precio_hr"] / info_b["ram_gb"]
    mejor_precio_ram = a if ratio_a <= ratio_b else b

    return json.dumps(
        {
            instancia_a: {
                "vcpus": info_a["vcpus"],
                "ram_gb": info_a["ram_gb"],
                "familia": info_a["familia"],
                "precio_hora_usd": info_a["precio_hr"],
                "precio_mes_estimado_usd": costo_mes_a,
                "caso_de_uso": info_a["uso"],
            },
            instancia_b: {
                "vcpus": info_b["vcpus"],
                "ram_gb": info_b["ram_gb"],
                "familia": info_b["familia"],
                "precio_hora_usd": info_b["precio_hr"],
                "precio_mes_estimado_usd": costo_mes_b,
                "caso_de_uso": info_b["uso"],
            },
            "comparacion": {
                "diferencia_vcpus": info_b["vcpus"] - info_a["vcpus"],
                "diferencia_ram_gb": info_b["ram_gb"] - info_a["ram_gb"],
                "diferencia_precio_hora_usd": round(
                    info_b["precio_hr"] - info_a["precio_hr"], 4
                ),
                "mejor_relacion_precio_ram": mejor_precio_ram,
            },
            "nota": "Precios On-Demand Linux en us-east-1. Hasta 72% de ahorro con Savings Plans o instancias Spot.",
        },
        ensure_ascii=False,
        indent=2,
    )

"""Workflow de Auditoría Incremental de Pull Request (Paso 5b).

Inspecciona el PR de GitHub (metadatos, diff y contexto relevante), lanza en
paralelo a los auditores especializados y consolida con Sofía un dictamen listo
para publicarse como Review en el PR (Markdown + bloque JSON estructurado).

Args esperados:
- pr_number (int | str): Número del Pull Request en GitHub (obligatorio).
- repo (str): Repositorio en formato "owner/repo" (opcional si se ejecuta dentro del clone).
- fase_proyecto (str): Fase actual del proyecto (ej. "F0", "F1"). Default: "No especificada".
- incluir_pot (bool): Activa el módulo de auditoría POT/SIG (Camila). Default: True.
- ronda (int): Número de ronda de auditoría sobre este PR. Default: 1.
- max_rondas (int): Rondas máximas antes de recomendar escalar al PM. Default: 2.
- contexto_extra (str): Notas adicionales del PM.
"""

import json

pr_number = args.get("pr_number")
if not pr_number:
    raise ValueError("Debes pasar 'pr_number' en Args para ejecutar auditar_pr.py")

repo = args.get("repo", "")
fase_proyecto = args.get("fase_proyecto", "No especificada (leer CLAUDE.md del repo)")
incluir_pot = bool(args.get("incluir_pot", True))
ronda = int(args.get("ronda", 1))
max_rondas = int(args.get("max_rondas", 2))
contexto_extra = args.get("contexto_extra", "")
repo_flag = f"-R {repo}" if repo else ""

HALLAZGO_SCHEMA = {
    "type": "object",
    "required": [
        "id",
        "categoria",
        "severidad",
        "alcance",
        "fase_exigible",
        "norma_referencia",
        "ubicacion",
        "titulo",
        "problema",
        "impacto",
        "criterio_aceptacion",
    ],
    "properties": {
        "id": {"type": "string"},
        "categoria": {"type": "string", "enum": ["TI-SEGURIDAD", "POT-SIG", "JURIDICO"]},
        "severidad": {
            "type": "string",
            "enum": ["BLOQUEANTE", "CRITICO", "MAYOR", "MENOR", "OBSERVACION"],
        },
        "alcance": {
            "type": "string",
            "enum": ["EN_ALCANCE_PR", "FUERA_DE_ALCANCE_PR"],
        },
        "fase_exigible": {"type": "string"},
        "norma_referencia": {"type": "string"},
        "ubicacion": {"type": "string"},
        "titulo": {"type": "string"},
        "problema": {"type": "string"},
        "impacto": {"type": "string"},
        "criterio_aceptacion": {"type": "string"},
    },
}

PR_CONTEXT_SCHEMA = {
    "type": "object",
    "required": ["titulo", "autor", "rama", "archivos_modificados", "resumen_cambios", "diff_resumido"],
    "properties": {
        "titulo": {"type": "string"},
        "autor": {"type": "string"},
        "rama": {"type": "string"},
        "veredicto_qa_interno": {"type": "string"},
        "archivos_modificados": {"type": "array", "items": {"type": "string"}},
        "resumen_cambios": {"type": "string"},
        "diff_resumido": {"type": "string"},
    },
}

AUDITOR_RESULT_SCHEMA = {
    "type": "object",
    "required": ["auditor", "resumen", "hallazgos", "no_verificado"],
    "properties": {
        "auditor": {"type": "string"},
        "resumen": {"type": "string"},
        "hallazgos": {"type": "array", "items": HALLAZGO_SCHEMA},
        "no_verificado": {"type": "array", "items": {"type": "string"}},
    },
}

DICTAMEN_PR_SCHEMA = {
    "type": "object",
    "required": [
        "tipo_auditoria",
        "referencia",
        "fase_proyecto",
        "ronda",
        "veredicto",
        "etiqueta_sugerida",
        "resumen_ejecutivo",
        "conteo_severidades",
        "hallazgos",
        "no_verificado",
        "tareas_sugeridas_fuera_de_alcance",
        "comentario_pr_markdown",
    ],
    "properties": {
        "tipo_auditoria": {"type": "string", "enum": ["PULL_REQUEST"]},
        "referencia": {"type": "string"},
        "fase_proyecto": {"type": "string"},
        "ronda": {"type": "integer"},
        "veredicto": {
            "type": "string",
            "enum": ["APROBADO", "APROBADO CON OBSERVACIONES", "CAMBIOS REQUERIDOS"],
        },
        "etiqueta_sugerida": {
            "type": "string",
            "enum": [
                "auditoria: aprobada",
                "auditoria: cambios-requeridos",
                "auditoria: escalar-pm",
            ],
        },
        "resumen_ejecutivo": {"type": "string"},
        "conteo_severidades": {
            "type": "object",
            "required": ["BLOQUEANTE", "CRITICO", "MAYOR", "MENOR", "OBSERVACION"],
            "properties": {
                "BLOQUEANTE": {"type": "integer"},
                "CRITICO": {"type": "integer"},
                "MAYOR": {"type": "integer"},
                "MENOR": {"type": "integer"},
                "OBSERVACION": {"type": "integer"},
            },
        },
        "hallazgos": {"type": "array", "items": HALLAZGO_SCHEMA},
        "no_verificado": {"type": "array", "items": {"type": "string"}},
        "tareas_sugeridas_fuera_de_alcance": {"type": "array", "items": {"type": "string"}},
        "comentario_pr_markdown": {"type": "string"},
    },
}

phase(f"Recolección de contexto del PR #{pr_number}")
pr_ctx = await agent(
    f"""Inspecciona en SOLO LECTURA el Pull Request #{pr_number} usando `gh pr view {pr_number} {repo_flag}`
y `gh pr diff {pr_number} {repo_flag}` (sin modificar nada en el repositorio).
Extrae el título, rama, resumen de cambios, veredicto de QA interno si consta en la descripción o comentarios,
la lista exacta de archivos modificados y los fragmentos clave del diff para que el equipo auditor los evalúe.
No incluyas secretos, IPs ni correos personales.""",
    schema=PR_CONTEXT_SCHEMA,
    role=f"Recolector PR #{pr_number}",
    type_name="self",
)
log(f"PR #{pr_number}: {pr_ctx['titulo']} ({len(pr_ctx['archivos_modificados'])} archivo(s)).")

base_pr_instructions = f"""
REGLAS ESTRICTAS:
- Trabaja en SOLO LECTURA. No modifiques ningún archivo.
- Audita específicamente los cambios del PR #{pr_number} (ronda {ronda}/{max_rondas}) en contexto con CLAUDE.md y los archivos afectados.
- Fase vigente: {fase_proyecto}. Calibra severidades a esta fase.
- Marca cada hallazgo como EN_ALCANCE_PR si lo introduce o agrava este PR, o FUERA_DE_ALCANCE_PR si es deuda preexistente.
- No repitas chequeos básicos de lint/formato ya cubiertos por CI o QA interno; enfócate en criterios de auditoría de segunda línea.
- Nunca incluyas secretos, IPs, hosts internos ni correos personales.
- Contexto adicional del PM: {contexto_extra or "Ninguno"}.

Contexto del PR #{pr_number}:
{json.dumps(pr_ctx, ensure_ascii=False, indent=2)}
"""

auditores = [
    {
        "role": f"Andrés · TI/Seguridad (PR #{pr_number})",
        "prompt": (
            "Actúa como Andrés (habilidad auditor-ti-seguridad). Usa IDs AUD-TI-NNN y categoría TI-SEGURIDAD. "
            "Revisa seguridad (permisos, sesión, bitácora, archivos, inyecciones, secretos), arquitectura, "
            "migraciones, scripts de despliegue, CI, Gobierno Digital y accesibilidad en los cambios del PR.\n"
            + base_pr_instructions
        ),
    },
    {
        "role": f"Ricardo · Jurídico (PR #{pr_number})",
        "prompt": (
            "Actúa como Ricardo (habilidad auditor-juridico). Usa IDs AUD-JUR-NNN y categoría JURIDICO. "
            "Revisa transparencia (Ley 1712), datos personales (Ley 1581), validez probatoria (Ley 527), "
            "archivo/trazabilidad a largo plazo (Ley 594), control interno (Ley 87) y licencias en el PR.\n"
            + base_pr_instructions
        ),
    },
]

if incluir_pot:
    auditores.append(
        {
            "role": f"Camila · POT/SIG (PR #{pr_number})",
            "prompt": (
                "Actúa como Camila (habilidad auditor-pot-sig). Usa IDs AUD-POT-NNN y categoría POT-SIG. "
                "Revisa coherencia con Ley 388/1997, Decreto 1232/2020, Expediente Municipal, integridad "
                "de indicadores/reportes aprobados, preservación histórica a 12+ años, parametrización "
                "EOT/PBOT/POT y estándares SIG (EPSG:9377) en los cambios del PR.\n"
                + base_pr_instructions
            ),
        }
    )

phase(f"Auditoría paralela del PR #{pr_number}")
resultados = await parallel(
    auditores,
    lambda item: agent(
        item["prompt"],
        schema=AUDITOR_RESULT_SCHEMA,
        role=item["role"],
        type_name="research",
    ),
)

phase(f"Consolidación de dictamen (Sofía · PR #{pr_number})")
dictamen = await agent(
    f"""Actúa como Sofía, Coordinadora de Auditoría (habilidad flujo-de-auditoria).
Consolida los hallazgos del PR #{pr_number} (ronda {ronda} de máximo {max_rondas}, fase {fase_proyecto}).

Reglas:
1. Deduplica hallazgos repetidos.
2. Solo hallazgos EN_ALCANCE_PR con severidad BLOQUEANTE o CRITICO producen CAMBIOS REQUERIDOS.
   Hallazgos FUERA_DE_ALCANCE_PR pasan a tareas_sugeridas_fuera_de_alcance (salvo vulnerabilidad crítica agravada por el PR).
3. Etiqueta sugerida:
   - Si veredicto es APROBADO o APROBADO CON OBSERVACIONES -> "auditoria: aprobada"
   - Si veredicto es CAMBIOS REQUERIDOS y ronda < {max_rondas} -> "auditoria: cambios-requeridos"
   - Si veredicto es CAMBIOS REQUERIDOS y ronda >= {max_rondas} -> "auditoria: escalar-pm"
4. En comentario_pr_markdown genera un comentario limpio listo para publicar en GitHub con:
   - Encabezado con Veredicto, Fase y Ronda
   - Resumen ejecutivo breve
   - Tabla de hallazgos (si hay)
   - Qué no se pudo verificar
   - Tareas sugeridas fuera de alcance (si hay)
   - Bloque colapsable (<details>) con el JSON estructurado de hallazgos para el Tech Lead.
   Sin secretos, IPs ni correos personales.

Reportes recibidos:
{json.dumps(resultados, ensure_ascii=False, indent=2)}
""",
    schema=DICTAMEN_PR_SCHEMA,
    role=f"Sofía · Dictamen PR #{pr_number}",
    type_name="research",
)

log(
    f"PR #{pr_number} -> {dictamen['veredicto']} | Etiqueta: {dictamen['etiqueta_sugerida']} | "
    f"Conteo: {dictamen['conteo_severidades']}"
)
print(json.dumps(dictamen, ensure_ascii=False, indent=2))

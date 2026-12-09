"""Workflow de Auditoría #0 (Línea Base), Verificación de Puerta o Cierre de Fase.

Ejecuta en paralelo a los auditores especializados (Andrés · TI/Seguridad,
Camila · POT/SIG cuando aplica, y Ricardo · Jurídico) y consolida el dictamen
final con Sofía (Coordinadora de Auditoría).

Args esperados (opcionales):
- fase_proyecto (str): Fase actual del proyecto (ej. "F0", "F1"). Default: "No especificada (leer del repo)".
- incluir_pot (bool): Activa el módulo de auditoría POT/SIG (Camila). Default: True.
- tipo_auditoria (str): "LINEA_BASE", "VERIFICACION" o "CIERRE_FASE". Default: "LINEA_BASE".
- contexto_extra (str): Notas adicionales del Project Manager (ej. tareas abiertas, hallazgos previos a verificar o riesgos aceptados).
"""

import json

fase_proyecto = args.get("fase_proyecto", "No especificada (leer CLAUDE.md / docs del repo)")
incluir_pot = bool(args.get("incluir_pot", True))
tipo_auditoria = args.get("tipo_auditoria", "LINEA_BASE")
contexto_extra = args.get("contexto_extra", "")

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
            "enum": ["EN_ALCANCE_PR", "FUERA_DE_ALCANCE_PR", "LINEA_BASE"],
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

DICTAMEN_SCHEMA = {
    "type": "object",
    "required": [
        "tipo_auditoria",
        "fase_proyecto",
        "veredicto",
        "resumen_ejecutivo",
        "conteo_severidades",
        "hallazgos",
        "no_verificado",
        "tareas_sugeridas_fuera_de_alcance",
        "informe_markdown",
    ],
    "properties": {
        "tipo_auditoria": {"type": "string"},
        "fase_proyecto": {"type": "string"},
        "veredicto": {
            "type": "string",
            "enum": ["APROBADO", "APROBADO CON OBSERVACIONES", "CAMBIOS REQUERIDOS"],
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
        "informe_markdown": {"type": "string"},
    },
}

base_instructions = f"""
REGLAS ESTRICTAS:
- Trabaja en SOLO LECTURA. No modifiques ningún archivo del repositorio ni ejecutes comandos de escritura.
- Lee primero CLAUDE.md, CAMBIOS.md, AUDIT_CONTEXT.md (si existe) y la estructura del repositorio.
- Tipo de auditoría: {tipo_auditoria}.
- Fase vigente declarada: {fase_proyecto}. Calibra severidades según esta fase (controles de fases futuras van como OBSERVACION con fase_exigible indicada).
- Nunca incluyas secretos, IPs, hosts internos ni correos personales en tu salida.
- Contexto adicional del Project Manager: {contexto_extra or "Ninguno"}.
- Todo en español, citando archivo y línea exactos como evidencia.
"""

auditores = [
    {
        "role": "Andrés · Auditor TI y Seguridad",
        "prompt": (
            "Actúa como Andrés (habilidad auditor-ti-seguridad). "
            "Usa IDs AUD-TI-001, AUD-TI-002... y categoría TI-SEGURIDAD. "
            "Audita arquitectura y parametrización multi-entidad, control de acceso (RBAC/IDOR), "
            "sesión y autenticación, bitácora, manejo seguro de archivos, secretos, CI/CD, "
            "scripts de despliegue/respaldo, pruebas automatizadas, Gobierno Digital (Decreto 767/2022) "
            "y accesibilidad/datos abiertos (Resolución 1519/2020) calibrados a la fase actual.\n"
            + base_instructions
        ),
    },
    {
        "role": "Ricardo · Auditor Jurídico",
        "prompt": (
            "Actúa como Ricardo (habilidad auditor-juridico). "
            "Usa IDs AUD-JUR-001, AUD-JUR-002... y categoría JURIDICO. "
            "Audita cumplimiento de Ley 1712/2014 (transparencia y clasificación), Ley 1581/2012 "
            "(protección de datos personales), Ley 1273/2009, Ley 527/1999 (validez probatoria e "
            "integridad de reportes/soportes), Ley 594/2000 (conservación documental a largo plazo y TRD), "
            "Ley 87/1993 (control interno y segregación de funciones) y licencias/propiedad intelectual "
            "(Ley 23/1982) en package.json/dependencias.\n"
            + base_instructions
        ),
    },
]

if incluir_pot:
    auditores.append(
        {
            "role": "Camila · Auditora POT y SIG",
            "prompt": (
                "Actúa como Camila (habilidad auditor-pot-sig). "
                "Usa IDs AUD-POT-001, AUD-POT-002... y categoría POT-SIG. "
                "Audita el modelo de datos, cálculos, flujos de seguimiento y documentación frente a "
                "Ley 388/1997 (art. 112 Expediente Municipal), Decreto 1077/2015, Decreto 1232/2020 "
                "(seguimiento y evaluación, vigencias corto/mediano/largo plazo, programa de ejecución), "
                "Ley 152/1994, Ley 1523/2012, integridad histórica a 12+ años (borrados en cascada, "
                "inmutabilidad de reportes aprobados, trazabilidad al acuerdo), parametrización "
                "EOT/PBOT/POT y estándares cartográficos/SIG (Resolución 471/2020 IGAC · EPSG:9377) "
                "si existen o se proyectan.\n"
                + base_instructions
            ),
        }
    )

phase("Auditoría especializada en paralelo")
log(f"Iniciando {tipo_auditoria} (fase={fase_proyecto}, incluir_pot={incluir_pot}) con {len(auditores)} auditores.")

resultados = await parallel(
    auditores,
    lambda item: agent(
        item["prompt"],
        schema=AUDITOR_RESULT_SCHEMA,
        role=item["role"],
        type_name="research",
    ),
)

for r in resultados:
    log(f"{r['auditor']}: {len(r['hallazgos'])} hallazgo(s), {len(r['no_verificado'])} no verificado(s).")

phase("Consolidación y dictamen (Sofía)")
dictamen = await agent(
    f"""Actúa como Sofía, Coordinadora de Auditoría (habilidad flujo-de-auditoria).
Consolida los reportes de los auditores especializados en un único dictamen oficial de {tipo_auditoria}
para la fase {fase_proyecto}.

Reglas de consolidación:
1. Deduplica hallazgos que tengan la misma causa raíz, manteniendo todas las referencias normativas.
2. Verifica coherencia de severidades respecto a la fase {fase_proyecto}.
3. Calcula exactamente conteo_severidades y determina el veredicto:
   - CAMBIOS REQUERIDOS si hay >= 1 BLOQUEANTE o CRITICO.
   - APROBADO CON OBSERVACIONES si no hay BLOQUEANTE/CRITICO pero hay MAYOR/MENOR/OBSERVACION.
   - APROBADO si no hay hallazgos relevantes.
4. En informe_markdown redacta un informe limpio y completo en español listo para el Project Manager,
   incluyendo tabla resumen por severidad, detalle de hallazgos accionables, qué no se pudo verificar
   y lista de tareas sugeridas. Sin secretos, IPs ni datos personales.

Reportes recibidos (JSON):
{json.dumps(resultados, ensure_ascii=False, indent=2)}
""",
    schema=DICTAMEN_SCHEMA,
    role="Sofía · Coordinadora de Auditoría",
    type_name="research",
)

log(f"Veredicto final: {dictamen['veredicto']} | Conteo: {dictamen['conteo_severidades']}")
print(json.dumps(dictamen, ensure_ascii=False, indent=2))

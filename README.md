# Equipo de auditoría para el sector público

Plugin de **Google Antigravity (Gemini)** con un equipo independiente de auditoría de software
especializado en aplicaciones para entidades públicas colombianas, incluyendo un módulo de dominio
para **Planes de Ordenamiento Territorial (POT, PBOT y EOT)** y Expediente Municipal.

Está diseñado para operar como **segunda línea de defensa independiente** frente a un equipo de
desarrollo externo (por ejemplo, [equipo-dev-sector-publico](https://github.com/sangonzag/equipo-dev-sector-publico)),
usando **GitHub** como punto neutral de coordinación mediante Pull Requests, etiquetas y dictámenes
estructurados.

## Principio de diseño

Este repositorio **no guarda nada de ningún proyecto específico** (ni código de aplicaciones, ni
datos de entidades, ni secretos, ni enlaces de gestión). Al auditar un repositorio, el equipo lee el
contexto técnico del proyecto en su raíz (`CLAUDE.md`, `AGENTS.md`, `AUDIT_CONTEXT.md`, `CAMBIOS.md`,
`docs/`, esquemas y pruebas).

## Qué trae

| Perfil | Habilidad / Rol | Qué audita | Qué NO hace |
|---|---|---|---|
| **Sofía · Coordinadora** | `flujo-de-auditoria` | Orquesta revisiones, calibra por fase, deduplica hallazgos y emite el dictamen final | No edita código del proyecto |
| **Andrés · Auditor TI y Seguridad** | `auditor-ti-seguridad` | Arquitectura parametrizable, seguridad profunda (OWASP, RBAC, *logs*), Gobierno Digital (Dec. 767/2022), WCAG 2.1, CI/CD e infraestructura | No reemplaza el lint/build diario de QA interno |
| **Camila · Auditora POT y SIG** | `auditor-pot-sig` | Ley 388/1997, Decreto 1232/2020, Expediente Municipal, indicadores, integridad a 12+ años y cartografía (Res. 471/2020 IGAC · EPSG:9377) | No formula políticas territoriales ni altera líneas base |
| **Ricardo · Auditor Jurídico** | `auditor-juridico` | Ley 1712/2014 (transparencia), Ley 1581/2012 (datos), Ley 527/1999 (validez probatoria), Ley 594/2000 (archivo), Ley 87/1993 y licencias | No sustituye conceptos jurídicos vinculantes de la entidad |

## Estructura del repositorio

```text
equipo-auditoria-sector-publico/
├── plugin.json                         # Manifiesto del plugin de Antigravity
├── rules/
│   └── AGENTS.md                       # Reglas permanentes: solo lectura, severidades y matriz legal
├── skills/
│   ├── flujo-de-auditoria/SKILL.md     # Protocolo operativo (Línea Base, PR y Cierre de Fase)
│   ├── auditor-ti-seguridad/SKILL.md   # Criterios y lista de verificación técnica y de seguridad
│   ├── auditor-pot-sig/SKILL.md        # Criterios y lista de verificación territorial y geoespacial
│   └── auditor-juridico/SKILL.md       # Criterios y lista de verificación jurídica y documental
├── schemas/
│   └── dictamen.schema.json            # Esquema JSON estándar del dictamen y sus hallazgos
├── templates/
│   └── AUDIT_CONTEXT.ejemplo.md        # Plantilla opcional de contexto de auditoría para proyectos
└── workflows/
    ├── auditoria_linea_base.py         # Workflow paralelo de Auditoría #0 (Línea Base)
    └── auditar_pr.py                   # Workflow paralelo de auditoría incremental por Pull Request
```

## Cómo se instala en Antigravity

### Opción 1: Global para tu máquina (recomendado para auditar varios proyectos)

Clona este repositorio dentro de `~/.gemini/config/plugins/`:

```bash
mkdir -p ~/.gemini/config/plugins
git clone https://github.com/sangonzag/equipo-auditoria-sector-publico.git \
  ~/.gemini/config/plugins/equipo-auditoria-sector-publico
```

### Opción 2: Por proyecto (solo en un repositorio específico)

Clona o registra el plugin en `.agents/plugins/equipo-auditoria-sector-publico` o enlázalo desde
`.agents/plugins.json`.

## Cómo se integra con el equipo de desarrollo

En un flujo con revisión interna de QA y Seguridad (como `equipo-dev-sector-publico`), la auditoría
opera bajo **mínimo privilegio** (solo lectura, bajo demanda, sin claves de API en el CI del
repositorio auditado):

1. Desarrollo abre el **Pull Request** contra `main` una vez supera su revisión interna de QA.
2. Para PRs de riesgo (los que llevan en `CAMBIOS.md` marcas como `[Seguridad]`, `[Base]` o
   `[Infraestructura]`), el Project Manager marca el PR con la etiqueta `auditoria: pendiente`
   *(las etiquetas `auditoria: …` se usan únicamente en PRs, nunca en issues)*.
3. El equipo auditor ejecuta `workflows/auditar_pr.py` en **solo lectura** (en paralelo: Andrés,
   Camila y Ricardo; consolidación por Sofía) y entrega el dictamen en Markdown + JSON estructurado
   (`schemas/dictamen.schema.json`).
4. El Project Manager revisa el dictamen, lo publica en el PR (o autoriza su publicación) y actualiza
   la etiqueta a `auditoria: aprobada` o `auditoria: cambios-requeridos`.
5. Si hay hallazgos bloqueantes, el Tech Lead asigna las correcciones; **cada nueva ronda de
   auditoría la dispara el Project Manager** (sin bucles automáticos entre agentes).
6. El **Project Manager** conserva siempre la decisión final de *merge*, los despliegues y el
   resguardo de informes extensos en el repositorio de gestión.

Además del control puntual en PRs de riesgo, el protocolo contempla **auditorías de línea base
(`LINEA_BASE`)**, **auditorías de verificación (`VERIFICACION`)** antes de habilitar una nueva fase
y **revisiones tempranas de diseño** previas a migraciones de esquema complejas.

## Uso de los workflows

Desde Antigravity CLI (`agy`), parado en el repositorio que vas a auditar:

- **Auditoría #0 (Línea Base) o Auditoría de Verificación / Cierre de Fase:** pide al agente ejecutar
  `workflows/auditoria_linea_base.py` pasando en `Args` `tipo_auditoria` (`LINEA_BASE`, `VERIFICACION`
  o `CIERRE_FASE`), la fase actual del proyecto y si aplica el módulo territorial (`incluir_pot: true`).
- **Auditoría de Pull Request:** pide al agente ejecutar `workflows/auditar_pr.py` pasando en `Args`
  el número del PR (`pr_number`) y la fase actual del proyecto.
- **Publicación opcional en una segunda etapa:** una vez calibrado el criterio, si el PM desea
  automatizar los comentarios y etiquetas de PR, puede usar un *fine-grained token* con vencimiento
  corto limitado exclusivamente al repositorio auditado (`Contents: read`, `Metadata: read`,
  `Pull requests: read and write`), nunca con `Contents: write` ni acceso al repositorio de gestión.

## Licencia

MIT. Ver [LICENSE](LICENSE).

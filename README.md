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

En un flujo con revisión interna de QA y Seguridad (como `equipo-dev-sector-publico`):

1. Desarrollo abre el **Pull Request** contra `main` una vez supera su revisión interna de QA.
2. El Project Manager (o la automatización) agrega la etiqueta `auditoria: pendiente` al PR.
3. El equipo auditor ejecuta `workflows/auditar_pr.py` (en paralelo: Andrés, Camila y Ricardo;
   consolidación por Sofía).
4. Se publica el dictamen en el PR con resumen en Markdown y bloque JSON estructurado
   (`schemas/dictamen.schema.json`), actualizando la etiqueta a `auditoria: aprobada` o
   `auditoria: cambios-requeridos`.
5. Si hay hallazgos bloqueantes, el Tech Lead del equipo de desarrollo asigna las correcciones y se
   re-audita (máximo 2–3 rondas automáticas antes de marcar `auditoria: escalar-pm`).
6. El **Project Manager** conserva siempre la decisión final de *merge*.

## Uso de los workflows

Desde Antigravity CLI (`agy`), parado en el repositorio que vas a auditar:

- **Auditoría #0 (Línea Base):** pide al agente ejecutar `workflows/auditoria_linea_base.py` pasando
  en `Args` la fase actual del proyecto y si aplica el módulo territorial (`incluir_pot: true`).
- **Auditoría de Pull Request:** pide al agente ejecutar `workflows/auditar_pr.py` pasando en `Args`
  el número del PR (`pr_number`) y la fase actual del proyecto.
- **Vigilancia automática local:** puedes usar `/schedule` en Antigravity para revisar periódicamente
  PRs abiertos con etiqueta `auditoria: pendiente` vía `gh pr list` y correr `auditar_pr.py`.

## Licencia

MIT. Ver [LICENSE](LICENSE).

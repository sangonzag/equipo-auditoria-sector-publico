# Contexto de Auditoría del Proyecto (Plantilla)

> Opcional: copia este archivo como `AUDIT_CONTEXT.md` (en tu repositorio de gestión o donde indique
> el Project Manager; nunca incluyas secretos, IPs, credenciales ni correos personales).

## 1. Identificación del sistema

- **Tipo de aplicación:** *(ej. Seguimiento a POT/PBOT/EOT · Expediente Municipal / Portal de trámites / Contratación)*
- **Módulo territorial (`auditor-pot-sig`):** `APLICA` | `NO_APLICA`
- **Componente SIG / cartografía vectorial:** `IMPLEMENTADO` | `SOLO_DOCUMENTAL` | `PLANEADO` | `NO_APLICA`
- **Visión multi-entidad / multi-municipio:** *(ej. Piloto de 1 municipio en F0–F2; generalización en fase posterior)*

## 2. Fase vigente y calibración de severidades

- **Fase actual:** *(ej. `F0 - Endurecer` / `F1 - Usuarios internos` / `F2 - Formalizar` / `F3 - Consulta externa`)*
- **Usuarios autorizados actualmente:** *(ej. Solo administradores y equipo de planeación en red privada)*
- **Controles exigibles como bloqueantes en la fase actual:**
  - Permisos y mínimo privilegio en servidor
  - Integridad de sesiones, bitácora y migraciones
  - Protección de secretos y datos sensibles en git/documentación
- **Controles diferidos explícitamente a fases futuras (registrar solo como `OBSERVACION`):**
  - *(ej. Accesibilidad WCAG 2.1 pública, 2FA, PostgreSQL, portal ciudadano externo -> Fase 3)*

## 3. Decisiones y *trade-offs* aceptados

Listar decisiones ya aprobadas por el Project Manager para evitar falsos positivos repetitivos:

- *(ej. Motor SQLite aceptado durante F0–F2; migración a PostgreSQL planificada para F3.)*
- *(ej. Tareas abiertas `F0-1`, `F0-4`, `F0-5` ya tienen seguimiento activo en issues.)*

## 4. Convenciones de GitHub para Auditoría

- **Modo operativo:** bajo demanda en solo lectura (el PM publica dictámenes y dispara nuevas rondas)
- **PRs con auditoría bloqueante (Paso 5b):** PRs con marca `[Seguridad]`, `[Base]` o `[Infraestructura]` en `CAMBIOS.md`
- **Etiquetas de auditoría (solo en PRs):** `auditoria: pendiente`, `auditoria: aprobada`, `auditoria: cambios-requeridos`
- **Creación de issues:** el auditor solo propone hallazgos fuera de alcance; el Tech Lead y el PM deciden apertura e IDs
- **Destino de informes extensos:** *(ruta en el repositorio de gestión; cargados por el PM)*

# Prototipo: agente SOD (segregación de funciones)

Demo de clase para auditoría bancaria. Un agente con **Claude Agent SDK** (Anthropic) lee datos mock de IAM y detecta conflictos de roles en tesorería de un banco ficticio (**ChileBankCorp**).

**SOD** (*Segregation of Duties*): nadie debería poder iniciar y aprobar la misma operación sensible (por ejemplo crear una orden de pago y también autorizarla).

---

## Qué hace el agente

No hay pipeline Python que “ya sepa” los conflictos. El modelo **elige** qué herramientas llamar (agente puro):

1. Lista usuarios de tesorería.
2. Lee permisos de cada uno.
3. Cruza esos permisos con la matriz SOD (evaluación determinista en código).
4. Si hay conflicto, consulta actividad (90 días) y el change log.
5. Clasifica e interpreta:
   - **técnico**: el par conflictivo existe, pero en 90 días se usó como máximo un lado;
   - **real**: en 90 días se usaron ambos lados del par.
6. Resume origen del permiso (ticket, revisión de cumplimiento, grant manual, etc.).

Herramientas MCP in-process (`tools.py`):

| Tool | Fuente | Rol |
|------|--------|-----|
| `list_users` | `data/users.json` | Quién auditar |
| `get_permissions` | `data/permissions.json` | Qué puede hacer |
| `check_sod_matrix` | `data/sod_matrix.json` | ¿Hay par prohibido? |
| `get_activity` | `data/activity.json` | ¿Lo usó de verdad? |
| `get_change_log` | `data/change_log.json` | ¿Cómo llegó el permiso? |

La matriz y el cruce son **deterministas**. El LLM solo orquesta e interpreta.

---

## Los datos (`data/`)

Simulan fuentes de un banco. Son JSON editables; no hay base de datos. Cada archivo responde a una pregunta de auditoría distinta.

| Archivo | Equivalente en el banco | Pregunta que responde |
|---------|-------------------------|------------------------|
| `users.json` | Directorio / IAM (quién existe) | ¿Quiénes hay y en qué área? |
| `permissions.json` | Perfiles / roles IAM | ¿Qué puede hacer cada usuario? |
| `sod_matrix.json` | Política de segregación de funciones | ¿Qué pares de permisos están prohibidos? |
| `activity.json` | Logs de aplicación (90 días) | ¿Usó de verdad esos privilegios? |
| `change_log.json` | Auditoría de cambios de acceso + tickets | ¿Cómo y con qué justificación se asignó? |

### `users.json`

Lista de personas. Campos: `user_id`, `name`, `dept`.

El agente suele filtrar `dept=tesorería`. Luis (`11002`, crédito) existe para mostrar que el scan no mezcla áreas.

### `permissions.json`

Mapa `user_id` → lista de códigos de permiso (por ejemplo `CREATE_ORDER`).

Es el “perfil efectivo” del usuario. Sin este archivo no se puede detectar conflicto.

### `sod_matrix.json`

Reglas de negocio SOD. Cada fila es un par incompatible:

- `perm_a` / `perm_b`: permisos que no deben coincidir en la misma persona
- `risk`: `CRITICO` o `BAJO`
- `policy`: código de política (p. ej. `SOD-TES-01`)

La evaluación del cruce es **código determinista** (`conflicts_for` en `tools.py`), no invento del modelo.

| Par de permisos | Riesgo | Política |
|-----------------|--------|----------|
| `CREATE_ORDER` + `APPROVE_ORDER` | CRÍTICO | SOD-TES-01 |
| `CREATE_BENEFICIARY` + `PROCESS_PAYMENT` | CRÍTICO | SOD-TES-02 |
| `VIEW_TRANSACTIONS` + `CREATE_TRANSACTION` | BAJO | SOD-TES-03 |

### `activity.json`

Uso real por permiso en los últimos 90 días. Por usuario: lista de `{ permission, count_90d }`.

Sirve para clasificar:

- **técnico**: el par existe en IAM, pero como máximo un lado tiene `count_90d > 0`
- **real**: ambos lados del par tienen uso (`count_90d > 0`)

### `change_log.json`

Historial de cómo se otorgaron permisos. Por usuario: eventos con `date`, `event`, `perms_granted`, `ticket` (o `null`), `compliance_review` (`true`/`false`).

Sirve para el origen del hallazgo: promoción, grant manual, ticket IT, revisión de cumplimiento.

---

## Narrativas esperadas (casos de clase)

Cuatro usuarios; el scan típico mira tesorería.

**Juan García (`45892`) — violación técnica crítica**

- Permisos: crear y aprobar órdenes.
- Actividad: 45 creaciones, **0** aprobaciones en 90 días → **técnico**.
- Origen: promoción a supervisor (2026-07-01), ticket `IT-23451`, **sin** revisión de compliance.
- Mensaje de clase: el rol ya es peligroso; aún no se materializó el uso dual.

**María Pérez (`78234`) — violación real crítica**

- Permisos: crear beneficiario y procesar pago.
- Actividad: 3 y 2 usos → **real** (ambos lados).
- Origen: grant manual (2025-01-15), **sin ticket**, sin compliance.
- Mensaje de clase: caso grave; prioridad de remediación.

**Ana Soto (`11001`) — conflicto real de riesgo bajo**

- Permisos: ver y crear transacciones (SOD-TES-03, BAJO).
- Actividad: ambos lados usados → **real**, pero riesgo bajo.
- Origen: rol asignado con ticket `IT-10001` y compliance OK.
- Mensaje de clase: no todo conflicto exige la misma urgencia.

**Luis Mora (`11002`) — control limpio (otro depto)**

- Solo `VIEW_TRANSACTIONS`; sin par conflictivo.
- Sirve para mostrar el filtro por departamento.

En clase: edita un JSON, predice el resultado, vuelve a ejecutar el agente.

---

## Arquitectura (para auditores)

El sistema imita el trabajo de un auditor junior con acceso controlado a evidencias: formula la pregunta, consulta fuentes, cruza con la política SOD y entrega un informe.

```mermaid
flowchart TB
  subgraph entrada [Entrada]
    A[Auditor o docente<br/>hace una pregunta]
  end

  subgraph cerebro [Asistente de auditoría]
    B[Agente SOD<br/>decide qué consultar]
  end

  subgraph evidencias [Fuentes de evidencia mock]
    C1[Usuarios y roles]
    C2[Permisos IAM]
    C3[Matriz de conflictos SOD]
    C4[Actividad últimos 90 días]
    C5[Historial de cambios<br/>y tickets]
  end

  subgraph salida [Salida]
    D[Informe de hallazgos<br/>técnico vs real + origen]
  end

  A --> B
  B --> C1
  B --> C2
  B --> C3
  B --> C4
  B --> C5
  C1 --> B
  C2 --> B
  C3 --> B
  C4 --> B
  C5 --> B
  B --> D
```

**Lectura del diagrama**

1. **Entrada**: la pregunta (por ejemplo “detecta conflictos en tesorería”).
2. **Agente**: no tiene la respuesta memorizada; elige qué evidencia pedir y en qué orden.
3. **Evidencias**: equivalentes a IAM, matriz de políticas, logs de uso y change log (aquí son archivos JSON de demo).
4. **Informe**: conflicto, severidad, si es técnico o real, y de dónde salió el permiso.

Equivalencia con un proceso manual de auditoría:

| Paso humano | En este prototipo |
|-------------|-------------------|
| Abrir el listado de usuarios de tesorería | Consulta “usuarios y roles” |
| Revisar perfiles / permisos | Consulta “permisos IAM” |
| Comparar con la matriz SOD del área | Consulta “matriz de conflictos” |
| Ver si el usuario usó ambos privilegios | Consulta “actividad 90 días” |
| Revisar cómo se asignó el acceso | Consulta “historial y tickets” |
| Redactar el hallazgo | Informe en español |

Código: `agent.py` (instrucciones del asistente), `tools.py` (acceso a evidencias), `main.py` / `ui.py` (cómo se lanza la pregunta). Historias: `user-stories.md` (HU-001 y parte de HU-002). Fuera de alcance: HU-003 y HU-004.

---

## Setup

```bash
uv sync --python /opt/homebrew/bin/python3.12
cp .env.example .env   # ANTHROPIC_API_KEY=...
```

Opcional — trazas en [LangSmith](https://smith.langchain.com):

```
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=...
LANGSMITH_PROJECT=sod-agent-prototype
```

Con tracing activo, cada scan crea un run con costo (USD), latencia (ms) y herramientas usadas. Sin esas variables, el agente funciona igual.

## Ejecutar

```bash
uv run python main.py   # CLI: imprime el reporte
uv run python ui.py     # UI: http://127.0.0.1:7860
```

En la UI: dejar el prompt por defecto o pedir, por ejemplo, “Investiga solo a María Pérez”.

---

## Ideas para la clase

1. Abrir `data/*.json` y predecir el resultado antes de correr el agente.
2. Correr el scan y contrastar con las narrativas de arriba.
3. Cambiar la actividad de Juan (`APPROVE_ORDER` de 0 a 5) y volver a correr: debería pasar de técnico a real.
4. Subrayar: la inteligencia del agente está en **decidir** el orden de tools; la verdad del conflicto está en la matriz y en los conteos.

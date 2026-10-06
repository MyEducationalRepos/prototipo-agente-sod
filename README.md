# Agente SOD: revisión de accesos en tesorería

Demo de clase para auditores de instituciones financieras. Un asistente de IA (inteligencia artificial) revisa los accesos de tesorería de un banco ficticio, **ChileBankCorp**, detecta conflictos de segregación de funciones (SOD, *Segregation of Duties*) y entrega un borrador de hallazgo con evidencia.

No requiere programar. Todo ocurre en el navegador.

## Qué revisa

Las mismas preguntas de una revisión de accesos manual:

| Pregunta de auditoría | Evidencia que consulta el agente |
|-----------------------|----------------------------------|
| ¿Quiénes trabajan en tesorería? | Directorio de usuarios |
| ¿Qué puede hacer cada uno? | Permisos IAM (gestión de identidades y accesos) |
| ¿Tiene un par de permisos prohibido? | Matriz SOD |
| ¿Usó ambos permisos? | Actividad de los últimos 90 días |
| ¿Cómo obtuvo el acceso? | Historial de cambios y tickets |

El informe trae una tabla (usuario, permisos en conflicto, riesgo, política, tipo, origen y acción sugerida) y una prioridad de remediación. Al pie muestra la evidencia consultada, el tiempo y el costo de la revisión.

**Técnico o real.** Un conflicto es *técnico* si la persona tiene ambos permisos, pero en 90 días usó como máximo uno. Es *real* si usó ambos.

## Los cuatro casos

| Persona | Conflicto | Riesgo | Tipo esperado | Origen del acceso | Lección |
|---------|-----------|--------|---------------|-------------------|---------|
| Juan García | Crear y aprobar órdenes de pago | Crítico | Técnico: 45 creaciones, 0 aprobaciones | Promoción a supervisor, ticket IT-23451, sin revisión de compliance | El riesgo existe aunque aún no se materializa |
| María Pérez | Crear beneficiario y procesar pago | Crítico | Real: 3 y 2 usos | Asignación manual, sin ticket, sin compliance | Caso más grave: remediar primero |
| Ana Soto | Ver y crear transacciones | Bajo | Real | Ticket IT-10001 con revisión de compliance | No todo conflicto tiene la misma urgencia |
| Luis Mora | Ninguno | | | Área de crédito | Control: el agente revisa solo tesorería |

## Guion de clase

1. **Predecir.** Abra «Evidencias (datos de demo)». Con la matriz y la actividad, anote qué conflictos espera y cuál es más grave.
2. **Ejecutar.** Presione «Ejecutar» con la pregunta por defecto (tarda cerca de 30 segundos). Compare el informe con su predicción.
3. **Investigar.** Elija una pregunta de ejemplo o escriba la suya, por ejemplo sobre María Pérez.
4. **Cambiar la evidencia.** En «Actividad 90 días», cambie `APPROVE_ORDER` de Juan García de 0 a 5. Presione «Guardar actividad» y ejecute de nuevo. Juan debe pasar de técnico a real.
5. **Discutir.** ¿Qué decidió la IA y qué venía fijo en la evidencia?

## Qué decide la IA y qué no

| Fijo (cálculo en código o dato) | Decide la IA |
|---------------------------------|--------------|
| Los pares prohibidos de la matriz SOD | Qué evidencia consultar y en qué orden |
| El cruce de permisos contra la matriz | La clasificación técnico o real, a partir de los conteos |
| Permisos, conteos de uso, tickets | La redacción del hallazgo y la acción sugerida |

Mensaje central: el informe es un **borrador**. La evidencia y el juicio profesional siguen siendo del auditor. Verifique cada hallazgo contra las tablas de evidencia.

## Para el docente

Instalación y arranque:

```bash
uv sync --python /opt/homebrew/bin/python3.12
cp .env.example .env    # definir ANTHROPIC_API_KEY
uv run python ui.py     # abrir http://127.0.0.1:7860
```

Restaurar los datos después de la clase: `git checkout data/`.

Otros comandos: `uv run python main.py` imprime el informe en la terminal. `uv run pytest -q` ejecuta las pruebas sin IA. Para trazas opcionales en LangSmith, defina `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT` en `.env`.

Archivos: `ui.py` (pantalla), `agent.py` (instrucciones del agente), `tools.py` (acceso a la evidencia), `data/` (evidencia en JSON), `user-stories.md` (historias de usuario HU-001 y parte de HU-002).

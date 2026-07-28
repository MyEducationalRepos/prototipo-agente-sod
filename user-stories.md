# Agente de Auditoría de Segregación de Funciones
## Ejemplo: ChileBankCorp

### Contexto del Problema

ChileBankCorp es un banco regional chileno con ~500 usuarios en sistemas críticos de tesorería, crédito y operaciones. Históricamente, auditoría de segregación de funciones (SOD) era un proceso anual manual que tomaba 6-8 semanas. El equipo de cumplimiento necesita reducir riesgos y automatizar validaciones rutinarias.

---

## Historias de Usuario

### HU-001: Como auditor, quiero detectar automáticamente conflictos de rol en tesorería

**Descripción**

El sistema debe identificar usuarios que poseen combinaciones de permisos que violan políticas SOD en el módulo de tesorería, específicamente:
- Usuario que puede crear órdenes de pago + autorizar órdenes de pago
- Usuario que puede configurar beneficiarios + procesar pagos a ese beneficiario

**Criterios de Aceptación**

- El agente lista todos los usuarios en tesorería con sus permisos explícitos
- Identifica violaciones de SOD basadas en matriz de conflictos predefinida
- Para cada conflicto detectado, genera un reporte con: usuario, permisos conflictivos, riesgo asociado, política que se viola
- Distingue entre violaciones "técnicas" (roles permiten conflicto) vs "reales" (usuario realmente usó ambos permisos en últimas 90 días)

**Notas**

Matriz SOD de tesorería:
- Crear orden (CREATE_ORDER) vs Autorizar orden (APPROVE_ORDER): Nivel de riesgo CRÍTICO
- Crear beneficiario (CREATE_BENEFICIARY) vs Procesar pago (PROCESS_PAYMENT) a ese beneficiario: Nivel CRÍTICO
- Ver transacciones (VIEW_TRANSACTIONS) vs Crear transacción (CREATE_TRANSACTION): Nivel BAJO

---

### HU-002: Como analista de riesgos, quiero investigar por qué existe un conflicto específico

**Descripción**

Cuando se detecta un conflicto potencial, necesito entender su origen y si realmente representa un riesgo. El agente debe poder:
- Rastrear cuándo se asignaron los permisos conflictivos
- Buscar justificación en documentos de solicitud de acceso
- Analizar actividad real del usuario para verificar si realmente ejecutó ambas funciones
- Generar un análisis de riesgo contextualizado

**Criterios de Aceptación**

- El agente accede a tablas de auditoría de cambios de permisos (change_log)
- Busca tickets de solicitud de acceso (access_request table) relacionados
- Consulta logs de actividad del usuario (activity_log) para las funciones conflictivas
- Determina si el conflicto fue accidental, temporal o es una violación activa
- Propone acciones correctivas (revocar permiso A vs B, o requerir aprobación adicional)

**Notas**

Escenarios esperados:
- "Usuario fue promovido y recibió permisos de gerente sin revisar SOD"
- "Usuario solicitud legítima para ambos permisos con aprobación de jefe, pero genera riesgo"
- "Permiso conflictivo se asignó por error hace 2 años, nunca se usó"

---

### HU-003: Como jefe de cumplimiento, quiero un reporte ejecutivo semanal de riesgos SOD

**Descripción**

El agente debe ejecutarse automáticamente cada lunes y generar un resumen de estado de SOD que incluya:
- Total de violaciones detectadas (críticas, medias, bajas)
- Cambios desde la semana anterior
- Violaciones activas (realmente usadas) vs pasivas (teórica pero no usada)
- Usuarios con nuevas asignaciones de permiso que introdujeron conflictos
- Usuarios que se autoremedian (revocan permiso conflictivo)
- Próximas vencimientos de excepciones SOD aprobadas

**Criterios de Aceptación**

- Reporte en formato JSON con estructura consistente
- Incluye timestamp de última ejecución
- Flagea violaciones que se han detectado >2 semanas sin remediación
- Propone priorización automática (críticas primero, luego activas, luego pasivas)
- Detecta tendencias (ej: "departamento de crédito tiene 5 nuevas violaciones en últimas 2 semanas")

**Notas**

El agente debe iterar sobre:
- Snapshot de permisos actuales
- Cambios de permiso de los últimos 7 días
- Actividad real en funciones críticas
- Excepciones SOD previamente aprobadas y su estado de vigencia

---

### HU-004: Como usuario con conflicto de rol, quiero solicitar una excepción de SOD temporal

**Descripción**

En operaciones, a veces alguien legítimamente necesita ambos permisos temporalmente (ej: auditor externo investigando fraude). El agente debe permitir:
- Recibir una solicitud de excepción con justificación
- Validar que la solicitud incluya aprobación del jefe de área
- Evaluar si la justificación es razonable dentro de políticas
- Crear un registro de excepción con fecha de vencimiento
- Alertar cuando está próximo a vencer
- Validar que el usuario no usó privilegios más allá del scope justificado

**Criterios de Aceptación**

- El agente acepta solicitudes estructuradas (usuario, permisos, justificación, duración propuesta)
- Verifica aprobación de gerente directo y cumplimiento
- Registra la excepción con ID único
- Mantiene logs de cualquier uso de los permisos durante excepción
- Genera alerta a cumplimiento 5 días antes de vencimiento
- Automáticamente revoca excepciones vencidas (y documenta la acción)

**Notas**

Máximas duraciones por categoría:
- Investigación de fraude: 30 días
- Cobertura por ausencia: 7 días
- Migración de sistemas: 14 días

---

## Arquitectura del Agente

### Responsabilidades Principales

**Validación de SOD**: Mantiene matriz de conflictos, cruza con permisos de usuarios, identifica violaciones

**Investigación**: Consulta múltiples fuentes (IAM, activity logs, tickets) para contextualizar conflictos

**Iteración**: Cuando encuentra algo ambiguo, formulan hipótesis y buscan evidencia adicional

**Reportería**: Sintetiza hallazgos en formatos consumibles (JSON, markdown, alertas)

**Remediation Tracking**: Monitorea acciones correctivas y verifica su efectividad

### Fuentes de Datos Esperada



Base de datos IAM: usuarios, roles, permisos (source: internal_iam_db)
Logs de cambios de acceso: quién cambió qué permiso cuándo (source: access_change_log)
Tickets de solicitud: justificación de asignaciones (source: it_ticketing_system)
Logs de actividad: qué funciones usó cada usuario cuándo (source: application_audit_logs)
Excepciones aprobadas: conflictos permitidos temporalmente (source: sod_exceptions_registry)
Políticas SOD: matriz de conflictos y reglas (source: compliance_policies)



### Flujo Principal del Agente

1. **Inicialización**: Carga matriz SOD, snapshot de permisos actuales, estado de excepciones

2. **Scanning**: Itera sobre usuarios, identifica conflictos, clasifica por severidad

3. **Investigación Selectiva**: Para conflictos detectados, entra en bucle iterativo:
   - Hipótesis: "¿Por qué este usuario tiene estos dos permisos?"
   - Búsqueda: Consulta change_log, access_requests, activity_log
   - Evaluación: Determina si es activo o pasivo, accidental o intencional
   - Acción propuesta: Remediación automática o escalado a humano

4. **Reportería**: Agrega resultados por categoría, genera alertas, crea reporte semanal

5. **Seguimiento**: Monitorea remediation tasks abiertos, valida que se completaron

---

## Ejemplo de Ejecución (Narrativa)

### Caso 1: Violación Técnica que Se Autoremedió

El agente detecta que Juan García (usuario ID: 45892) en tesorería tiene permisos CREATE_ORDER y APPROVE_ORDER.

Entra en investigación:
- Consulta change_log: "Juan fue promovido a supervisor hace 3 semanas"
- Consulta access_requests: Ticket IT-23451 aprobado por gerente pero sin revisión de cumplimiento
- Consulta activity_log: En últimas 90 días, Juan creó 45 órdenes pero solo aprobó 2 (de otros usuarios)

Conclusión: "Violación técnica, pero baja probabilidad de riesgo. El rol de supervisor requiere ambos permisos para auditoría, pero Juan no está usándolo de forma conflictiva."

Acción propuesta: "Crear excepción SOD temporal por 60 días mientras se revisa design de roles de supervisor. Monitores actividad para detectar cambios de patrón."

---

### Caso 2: Violación Activa que Requiere Escala

El agente detecta que María Pérez (usuario ID: 78234) en crédito tiene CREATE_BENEFICIARY y PROCESS_PAYMENT.

Investigación:
- change_log: Hace 18 meses, sin justificación registrada
- access_requests: Ticket no encontrado, cambio de permiso fue manual
- activity_log: En últimas 30 días, María creó 3 beneficiarios nuevos y procesó pagos a 2 de ellos el mismo día

Conclusión: "Violación CRÍTICA activa. Usuario está ejecutando ambas funciones sin separación."

Acción: "Escala automática a jefe de cumplimiento con urgencia ALTA. Propone: revocar PROCESS_PAYMENT inmediatamente o crear segregación funcional (delegar procesamiento a usuario diferente)."

---

### Caso 3: Excepción Próxima a Vencer

El agente detecta que Carlos Ruiz (usuario ID: 34567) tiene excepción aprobada SOD_EXC-2024-089:
- Ambos permisos: AUDIT_REVIEW + DATA_EXPORT
- Justificación: "Auditoría interna trimestral de fraude"
- Vencimiento: 15 de marzo de 2024
- Estado: Activo

Hoy es 12 de marzo. El agente:
- Genera alerta a cumplimiento: "Excepción vence en 3 días"
- Verifica actividad de Carlos: Usó ambos permisos 5 veces en excepción
- Confirma que uso fue acorde a justificación
- Propone: "Revocar ambos permisos el 16 de marzo automáticamente" o "Solicitar renovación si auditoría continúa"

---

## Métricas de Éxito

- **Tiempo de detección**: De O(6 semanas) a O(1 minuto) para nuevas violaciones
- **Falsos positivos**: <5% (violaciones técnicas que no representan riesgo real)
- **Cobertura**: 100% de usuarios en sistemas críticos auditados
- **Velocidad de remediation**: Tiempo promedio de violación activa a remediación <7 días
- **Audit trail**: Trazabilidad completa de cómo se llegó a cada conclusión

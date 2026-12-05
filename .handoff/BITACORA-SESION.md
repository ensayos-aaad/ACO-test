# Bitácora de uso de la sesión (señal `uso N`)

Bloque G11 de `PLAN-MEJORAS.md`. El operador lee el uso del plan (en Claude Code, `/usage`; en Gemini, lo que
Antigravity muestre) y escribe **`uso N`** (N = porcentaje) a la IA con la que trabaja. Quien recibe la señal aplica
la regla y, **si es su turno**, agrega **una línea** al final de esta tabla con la hora tomada del reloj (`date`). Si no
es su turno, no escribe en el repositorio: lo dice en el chat, y quien tenga el turno siguiente anota la línea con la
hora en que se recibió la señal. La regla:

| Uso | Qué se hace |
|---|---|
| menos de 80 % | Normal |
| 80 a 89 % | Nada largo: se termina el paso en curso, sin empezar otro largo |
| 90 % o más | Cierre de emergencia: punto de guardado ("Para retomar" en `CLAUDE.md`, o la sección "INCOMPLETO" en el archivo de Gemini) y nada más |

Antes de una tarea larga (más de unos 10 minutos), la IA pide el número si no tiene uno reciente.
Ninguna IA hace commit por esta regla: el commit sigue necesitando la aprobación del operador.

| Fecha y hora | IA | Uso | Ventana | Paso en curso | Qué se decidió |
|---|---|---|---|---|---|
| 2026-12-05 09:01 -0500 | Gemini | 27 % | semanal (2 % en 5 h; captura del operador: queda 73 % semanal / 98 % en 5 h) | Ronda 010 (artefacto 16, NetLogo) | Normal (< 80 %); se arranca la auditoría completa |
| 2026-12-05 08:58 -0500 (señal recibida en turno de QA; anotada al volver el turno, 10:38) | Claude | 11 % | 5 h (semanal 5 %; captura del operador) | Turno de QA (ronda 010); Claude sin trabajo en el repositorio | Normal (< 80 %) |
| 2026-12-05 16:10 -0500 | Gemini | 29 % | semanal (3 % en 5 h; captura del operador: queda 71 % semanal / 97 % en 5 h) | Ronda 011 (correcciones H1–H4 del artefacto 16) | Normal (< 80 %); se arranca la auditoría completa |

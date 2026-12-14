# Changelog

## 0.3.29

- Sincroniza la clave de OpenRouter del add-on con la autenticación persistente de OpenCode al iniciar.

## 0.3.28

- Corrige la construcción fallida de ESPHome 2026.11.2 con Python 3.11. ESPHome utiliza ahora Python 3.13 gestionado en su entorno aislado.
- Verifica la versión de Python y el arranque de ESPHome durante la construcción.


## 0.3.27

- Salud por cámara, cobertura nocturna, revisión humana y seguimiento de avisos.
- Latido para supervisión externa desde Home Assistant. Añade la automatización de examples/homeassistant/codexon_watchdog.yaml a las automatizaciones del hogar. Tras cuatro minutos sin latido aparece una notificación persistente y se retira al recuperarse.


## 0.3.26

- Actualiza Node.js a 26.14.0 LTS y npm a 12.2.3, eliminando el error EBADENGINE de Node 20.
- Incluye Codex CLI 0.174.0, OpenCode 1.19.6, MCP Filesystem 2.4.2, MCP Memory 2.2.3 y ESPHome 2026.11.2, con versiones fijadas para construcciones reproducibles.
- Adapta la instalación de WhatsApp a las políticas de npm 12 para sus dependencias Git y scripts de instalación.
- Comprueba las CLI durante la construcción y conserva la migración existente de los datos persistentes, sin volver a copiar la aplicación sobre las personalizaciones instaladas.

## 0.3.25

Actualiza la copia persistente de la API web al instalar la pestaña de WhatsApp.

## 0.3.24

Pestaña de WhatsApp con chats, grupos, historial local y envío de texto.

## 0.3.23

Configuración por hogar, token compartido y acciones de Home Assistant publicadas como scripts.

## 0.3.22

Intercambio opcional entre dos instalaciones con buzón persistente, respuestas automáticas y API para AppDaemon.

## 0.3.21

- Añade análisis de imágenes, audio y vídeo en la consola, con procesamiento local mediante FFmpeg y registro de consumo.
- Permite usar la sesión de ChatGPT para análisis multimedia y revisiones de seguridad visual, sin recurrir automáticamente a una API de pago.
- Amplía la evidencia visual con la foto original del evento Frigate, su recorte y fotogramas próximos del mismo evento.
- Muestra también los episodios visuales inconclusos para que los errores de revisión no oculten las detecciones.
- Conserva fotos de evento en los avisos del ejemplo opcional de AppDaemon, evitando imágenes en directo posteriores a la detección.

## 0.3.20

- Un simple `codex` en la terminal web abre el workspace configurado con estos permisos, incluso si existe una configuración de proyecto antigua; los argumentos explícitos permiten cambiarlos.
- Configura Codex CLI con red habilitada en el sandbox `workspace-write`, para consultar Home Assistant y acceder a ESPHome desde la terminal.
- Habilita la solicitud de aprobación para operaciones que requieren permisos adicionales.
- Aplica estos ajustes al arrancar el complemento, tanto en instalaciones nuevas como al actualizar; las sesiones abiertas deben cerrarse y abrirse de nuevo.

## 0.3.19

- Añade botones Copiar, Pegar y Ver texto en la terminal web, con texto seleccionable para móviles y navegadores que bloquean el portapapeles.
- Pegar permite revisar el contenido antes de enviarlo a la terminal y conserva el pegado protegido de xterm.
- Añade atajos Ctrl+Shift+C y Ctrl+Shift+V sin modificar Ctrl+C para interrumpir procesos.

## 0.3.18

- Corrige el fallo `s6-overlay-suexec: fatal: can only run as pid 1` al compartir los procesos del host: arranca directamente el entrypoint de Codexon, sin heredar `/init` de S6.
- Conserva los servicios del complemento, el acceso al host y los datos persistentes.

## 0.3.17

- Perfil de ejemplo para instalaciones con solo electricidad; agua y cámaras opcionales y zona horaria independiente.
- Simulacro visual de dos minutos, avisos de voz por detección y resultado IA, sin acciones físicas.
- Desarmado con parada completa, cancelación manual y deduplicación de avisos Tapo/Frigate.
- Comparación de pruebas etiquetadas por luz y tiempo informado por HA; detalles colapsados e inconclusos ocultos.
- Conservación de imágenes configurable (15 días por defecto), consulta de dos días y respaldo Gemini ante retirada del modelo.
- Ejemplos opcionales de AppDaemon para conservar los cambios de seguridad sin instalarlos en otros hogares.

## 0.3.16

- Diagnóstico de cámaras, detectores y revisiones visible en Resumen; pestañas accesibles en móvil.
- Eventos y fotografías directos de Frigate, alternativa por movimiento y segunda revisión visual acotada.
- Evaluación por cámara y día/noche con etiquetas humanas; pruebas excluidas de métricas de detección.
- Aprendizaje de electricidad por circuito, hora y día con estadísticas de Recorder y escenarios cuantificados de ahorro.
- Vigilancia del contador real de agua: fugas pequeñas, flujo con relés apagados, caudal excesivo y aprendizaje de sesiones por zona.
- Observaciones periódicas agrupadas sin consultas repetidas a IA ni extracción automática de memorias.

## 0.3.15

- Añade supervisor visual de cámaras en modo observación, con episodios persistentes, capturas del evento Frigate o secuencias Tapo, respuesta validada, límites diarios, tiempos máximos y registro del uso del modelo visual configurado.
- Incorpora la pestaña Seguridad visual con imágenes, veredictos y etiquetas de revisión. El piloto conserva las alertas existentes y no ejecuta acciones físicas. Retención de imágenes de 7 días y episodios de 90 días.
- Admite entidades retiradas en el perfil local; las excluye de agua y presencia y rechaza servicios dirigidos explícitamente a ellas. El especialista de agua reconoce falta de cobertura y datos indisponibles.
- Actualiza la evidencia y caducidad de los especialistas aunque el resumen no cambie, manteniendo el historial sin duplicados.
- Las tareas de riego por litros no reabren válvulas detenidas externamente; interrumpen el riego ante contador inválido o retroceso.
- WhatsApp requiere remitentes autorizados explícitos; una lista vacía rechaza órdenes y los grupos no admiten órdenes.

## 0.3.14

- La pestaña Archivos y OpenCode habilita Bash y escritura por defecto; se puede desmarcar la casilla para una petición de solo lectura.
- Incorpora Pandoc, LaTeX, wkhtmltopdf con Xvfb, Poppler, qpdf y Ghostscript para crear, leer y transformar PDF. Añade el comando `html-to-pdf` para generar PDF desde HTML en modo sin pantalla.

## 0.3.13

- El explorador de OpenCode permite buscar y elegir un modelo del catálogo de OpenRouter.
- Muestra los tokens y el coste estimado por respuesta y por conversación; convierte el coste informado por OpenCode a euros con el cambio de referencia del BCE.

## 0.3.12

- Añade una pestaña de Archivos y OpenCode al portal: navegación entre carpetas permitidas, creación de carpetas, subida y descarga de archivos, adjuntos y conversación con OpenCode en la carpeta de trabajo elegida.
- Las ejecuciones muestran progreso, pueden cancelarse y continúan la sesión de OpenCode; la subida limita cada archivo a 100 MB.

## 0.3.11

- Incluye OpenCode CLI (`opencode`) en la imagen para usarlo desde la terminal web y SSH.

## 0.3.10

- Corrige la sintaxis de `model_routes.yaml` que impedía arrancar el servicio principal y el puente WhatsApp en la versión 0.3.9.
- Añade una prueba que valida el YAML completo para impedir que una configuración inválida vuelva a publicarse.

## 0.3.9

- Usa exclusivamente el modelo visual elegido; nunca cambia silenciosamente a otro modelo.
- Exige una seleccion visual concreta tanto en el portal como en WhatsApp.
- Identifica modelos gratuitos, de pago o con precio no verificado y pide confirmacion antes de seleccionar los dos ultimos.

## 0.3.8

- Excluye routers variables y modelos de moderación del selector visual.
- Detecta respuestas que contienen únicamente etiquetas `User Safety`/`Response Safety`.
- Reintenta automáticamente con el modelo visual predeterminado cuando el seleccionado no analiza la imagen.

## 0.3.7

- Mueve el perfil privado de la vivienda a `/addon_config/site.yaml`, persistente entre reconstrucciones.
- Migra automáticamente el perfil antiguo de `/data/codexon/site.yaml` sin sobrescribir uno existente.
- Resuelve los sensores de luminosidad interior y exterior mediante roles del perfil local.
- Incluye el perfil privado en los backups de Codexon, pero nunca en el repositorio público.

## 0.3.6

- Añade un quinto perfil de modelo independiente para análisis de imágenes.
- Filtra el catálogo visual para mostrar únicamente modelos con entrada de imagen.
- Aplica la selección visual persistente tanto al portal como a WhatsApp.

## 0.3.5

- Añade análisis multimodal de imágenes desde una pestaña propia del portal.
- Procesa fotos con preguntas prefijadas recibidas por WhatsApp.
- Evita persistir el contenido binario de las imágenes en el historial del canal.

## 0.3.4

- Publica los cambios del puente WhatsApp: no rechaza llamadas y mantiene el cliente vinculado fuera de línea para conservar las notificaciones del teléfono.
- `codexon-chat` incorpora `/codex <petición>`: registra el caso, abre Codex interactivamente para enseñar o modificar el agente y vuelve al chat al cerrar la sesión de mantenimiento.
- El prompt de mantenimiento conserva la petición original, revisa la nota y el contexto vivo, prioriza la fuente canónica, exige pruebas y no publica en GitHub sin una orden explícita.
- Las tareas simples ya derivan el dominio de servicio del `entity_id`: un `input_boolean.*` no se convierte erróneamente en `switch.turn_on/turn_off`.
- El control del AC Brokton exige además una verificación de potencia satisfactoria cuando `ha_call_service` devuelve ese resultado; cambiar solo el estado lógico no se considera éxito suficiente.
- La pestaña Agentes carga su inventario de forma independiente y explica para cada agente su finalidad, entradas, salida e historial persistente.
- Incorporados seis especialistas de solo lectura para presencia/seguridad, agua/riego, confort climático, estado técnico, verificación de acciones y aprendizaje del hogar.
- Todos producen el contrato común `codexon.agent_finding.v1`, con evidencia, confianza, entidades, fuentes externas, urgencia, caducidad y recomendación para la IA principal.
- Los hallazgos idénticos se deduplican mediante una firma persistente; los ciclos frecuentes no llenan la memoria con la misma conclusión.
- El núcleo relee `agent_config.json` y programa únicamente los especialistas activados desde la web; permanecen pausados por defecto y no realizan acciones físicas ni llamadas LLM.
- Las llamadas satisfactorias a servicios HA registran el estado esperado para que el especialista verificador compruebe después el resultado real.
- Los cinco monitores experimentales anteriores se conservan por compatibilidad, pero quedan retirados del inventario principal del panel.
- La pestaña Tareas carga su API de forma independiente con hasta 200 filas y muestra recuento o error propio; un fallo en cualquier otro panel ya no deja su tabla vacia.
- El portal e APIs envian cabeceras `no-store` para impedir que Ingress o Android reutilicen JavaScript obsoleto tras una actualizacion.
- El sufijo `$` en una palabra magica de WhatsApp (`casa$ ...`) activa un presupuesto previo sin llamadas LLM, con desglose por etapa/modelo, coste estimado en centimos USD y confirmacion `vamos`, `mas barato` o `cancelar`.
- Los presupuestos pendientes se guardan por chat y sobreviven a reinicios; la confirmacion no necesita repetir la palabra magica y la respuesta ejecutada muestra coste real frente al estimado.
- El modo economico reduce memoria, catalogo, resoluciones, observaciones y tareas recuperadas, y fuerza Gemini Flash-Lite en todas las etapas del encargo.
- Gemini Flash-Lite clasifica primero si una peticion es estadistica; GPT-4.1 Mini solo prepara el plan cuando la clasificacion lo justifica.
- Las estimaciones aprenden de hasta 40 llamadas reales recientes por etapa y modelo, usando precios del catalogo como respaldo y un umbral visible de 0,2 centimos USD.
- La distribucion automatica usa DeepSeek V4 Flash para conversacion, Home Assistant e interpretacion estadistica normal; Gemini Flash-Lite clasifica y GPT-4.1 Mini prepara los planes estructurados.
- GPT-4.1 deja de ejecutarse en toda consulta estadistica: queda como escalado interno excepcional cuando la primera interpretacion declara evidencia incompatible o una conclusion de alto impacto.
- El agregador historico calcula ahora en Python media, mediana, desviacion poblacional, tendencia lineal por dia, z-score y nivel de anomalia; los modelos interpretan resultados estructurados y no realizan las cuentas importantes.
- La recuperacion de memoria ya no rellena el contexto con recuerdos recientes no relacionados cuando una busqueda semantica no obtiene coincidencias.
- La pagina Modelos permite asignar independientemente cada modelo a cuatro perfiles: conversacion/HA/memoria, clasificacion, planificacion estadistica y razonamiento estadistico; cada perfil puede volver por separado al router automatico.
- Las preferencias de modelo se leen de forma persistente en cada llamada, por lo que los cambios hechos en la web surten efecto sin reiniciar y un perfil no contamina a los demas.
- Las consultas historicas construyen ahora un mapa de arquitectura relevante con sensores, actuadores, zonas, roles, unidades, aliases, controladores y relaciones aprendidas antes de elegir fuentes.
- Los medidores y actuadores del mismo sistema funcional se relacionan semanticamente, permitiendo deducir contadores compartidos sin reglas ligadas a frases o `entity_id` concretos.
- La planificacion y el razonamiento estadistico usan rutas de modelo orientadas a calidad; el modelo compara todas las fuentes aplicables y conserva las entidades concretas que haya deducido.
- Una invocacion fallida o sin total de `ha_measure_numeric_during_state` ya no satisface una consulta de consumo historico.
- Si el modelo omite el total obtenido y vuelve a responder solo con la entidad, Codexon le pide reinterpretar el resultado real y redactar de nuevo la respuesta con total, unidad, periodo y cobertura; no usa una plantilla de respuesta determinista.
- Reconocidas tambien las formas flexionadas como `litros consumidos`, `gastados`, `usados` o `registrados` en consultas atribuidas a un dispositivo.
- Las expresiones `ha regado`, `regado` y `regaron` tambien se interpretan como volumen historico cuando la pregunta incluye una unidad y un periodo.
- Corregida la validacion en ejecucion de totales numericos y cubierta con una prueba directa de resultados validos, nulos y errores de herramienta.
- La comprobacion de la respuesta acepta decimales con coma, redondeos razonables y unidades expresadas con simbolo o nombre, pero sigue rechazando respuestas que solo mencionen intervalos o entidades.
- `Esta semana` se valida como semana natural local, desde el lunes a las 00:00 hasta ahora; se rechazan intervalos moviles de siete dias o finales futuros para esa expresion.
- Las tareas explicitas de envio por WhatsApp se enrutan antes que los ejecutores domoticos: el texto citado no puede interpretarse como una orden de riego y el envio no genera una notificacion movil adicional.
- Las notificaciones telefonicas pasan a ser exclusivamente opt-in: criticidad, finalizacion y expresiones genericas como `avisame` ya no generan alertas moviles; el usuario debe mencionar explicitamente movil o telefono.
- Las preguntas ambientales historicas o estadisticas ya no se responden con estados actuales; maximos, minimos y medias sin intervalo deben pedir al usuario el periodo a analizar.
- Añadida una barrera general previa al modelo para que estadísticas numéricas sin periodo pidan aclaración y no conviertan estados actuales o recuerdos en máximos históricos.
- Incorporado un planificador estadistico semantico estructurado que separa magnitud, agregacion, zona, periodo y atribucion de actividad; la seleccion posterior usa roles, capacidades, unidades, aliases y relaciones del perfil en lugar de ampliar listas de frases.
- Las respuestas estadisticas deben ejecutar una herramienta historica y contener un valor real o declarar falta de datos; los atajos deterministas de consumo e historial quedan fuera cuando existe un plan semantico.
- El agregador admite ahora todo el intervalo (`group_by=period`), reutiliza la consulta semantica validada entre herramientas y resuelve primero colecciones del perfil antes del catalogo textual.
- La redaccion se rechaza y reintenta si menciona fechas fuera del intervalo historico realmente consultado.
- Ampliada la guia de razonamiento estadistico: distingue actividad y medicion, consulta relaciones semanticas del perfil y admite contadores compartidos entre varias ramas o dispositivos.

## 0.3.3

- Las preguntas de consumo historico atribuido a un dispositivo deben ejecutar la medicion cruzada entre su actividad y el contador numerico; resolver solamente el `entity_id` ya no se acepta como respuesta.
- Añadida una recuperacion generica para estas consultas, sin reglas ligadas a los bonsais ni a entidades concretas.

## 0.3.2

- Añadida una importación local de una sola vez desde `/share/codexon-migration` para trasladar sesiones Codex/GitHub, memoria, tareas, perfiles, enseñanzas, copias y WhatsApp al volumen del nuevo add-on.
- La importación no sustituye el código empaquetado de Codexon y deja un marcador persistente para impedir repeticiones accidentales.

## 0.3.1

- Codexon usa una red de contenedor aislada para poder convivir con instalaciones anteriores sin competir por el puerto Ingress interno `8099`.

## 0.3.0

- Trasladado el add-on y el núcleo Codexon al monorepo `Tecnogesfausti/codexon`.
- Unificada toda la identidad del producto como Codexon: add-on, slug, panel, comandos, módulos, rutas, variables, logs, base de datos, WhatsApp, documentación y pruebas.
- Los comandos de servicio son ahora `codexon-console`, `codexon-chat` y `codexon-teach`.
- El add-on arranca automáticamente y activa por defecto el núcleo Codexon y su panel web.
- Eliminado el manifiesto de add-on anidado y obsoleto para que Supervisor descubra únicamente Codexon 0.3.0.
- Codexon se copia desde el propio contexto de construcción; la imagen ya no clona ni depende de los repositorios antiguos.
- GitHub CLI (`gh`) queda instalado permanentemente para autenticar, revisar repositorios y publicar cambios desde Codex.

## 0.2.9

- Corregida la migración del núcleo Codexon persistente: cada revisión sincroniza todo el código empaquetado, incluidas herramientas, servicios e intents.
- Los archivos instalados que cambien se conservan antes en `/data/codexon/backups/runtime-0.2.9-previous`; memorias, sesiones de WhatsApp y demás datos quedan fuera de la sincronización.

## 0.2.8

- La barra `Ctrl`, `Esc`, `Tab` y flechas se muestra siempre dentro de Terminal, sin depender de cómo el WebView Android anuncie el puntero o el ancho.
- Añadido versionado de los scripts incrustados y cabeceras sin caché para evitar que Home Assistant Companion reutilice interfaces anteriores.
- Eliminadas las opciones redundantes para mensajes propios y grupos de WhatsApp; ambos tipos quedan aceptados internamente por defecto.

## 0.2.7

- Añadida a Estadísticas una pestaña de memorias recientes con fecha, tipo, tema, contenido, confianza y origen.
- El resumen de memorias se carga de forma independiente para que un fallo transitorio de otra API no deje el panel incompleto.
- Los errores de carga se muestran dentro de la sección afectada y permiten reintentar sin recargar toda la Ingress.

## 0.2.6

- Añadida una barra de teclas táctiles en la terminal para Android y otros dispositivos móviles.
- Incluidos `Esc`, `Tab`, flechas, un modificador `Ctrl` para la siguiente tecla y los atajos habituales `Ctrl+C`, `Ctrl+X`, `Ctrl+Z`, `Ctrl+L`, `Ctrl+D` y `Ctrl+R`.
- La barra sólo ocupa espacio en pantallas táctiles o estrechas y mantiene el foco en ttyd.

## 0.2.5

- Unificada la interfaz del add-on en una sola Ingress `8099`, con pestañas para estadísticas Codexon y terminal Codex.
- Codexon web y ttyd quedan accesibles sólo mediante el proxy interno, sin publicar un segundo puerto HTTP.
- La terminal conserva su sesión `ttyd + tmux`, el teclado interactivo y el portapapeles dentro del nuevo panel.
- `ingress_target` queda obsoleto y se mantiene sólo por compatibilidad con configuraciones existentes.

## 0.2.4

- Añadida la opción portable `codexon_whatsapp_wake_words` para configurar varias palabras de activación separadas por `|`.
- Sustituido el antiguo prefijo único de WhatsApp por palabras de activación configurables.

## 0.2.3

- Persistidos contactos y mensajes recientes del núcleo WhatsApp.
- Conservados nombres de contactos frente a actualizaciones con identificadores numéricos.
- Preparado el historial entrante y saliente para las nuevas herramientas de Codexon.

## 0.2.2

- Fijado Codexon a MCP 1.x para conservar la API `streamablehttp_client`.
- Añadida migración con copia de seguridad para actualizar los archivos de ejecución persistentes de Codexon.
- Corregido el arranque de la web y del adaptador WhatsApp tras actualizar desde una instalación existente.

## 0.2.1

- Integrado el núcleo Baileys de HAWhatsUp como servicio interno del add-on Codexon.
- La mensajería usa JSON Lines por stdin/stdout, sin MQTT, HTTP ni puertos adicionales.
- Añadida persistencia de sesión, reconexión automática y QR en el panel existente de Codexon.

## 0.2.0

- Codexon incorpora perfiles locales `site.yaml` para adaptar entidades, alias e instrucciones a cada instalación sin publicar datos privados.
- Añadido motor versionado de automatizaciones, planificación determinista, scheduler robusto y herramientas ampliadas de Home Assistant.
- Añadidos historial agregado, TTS y notificaciones, catálogo de memoria, contexto ambiental configurable y soporte opcional para Traccar.
- Eliminados valores locales de ubicación, coordenadas, dispositivos y contraseñas de los ejemplos distribuibles.

## 0.1.34

- Añadido `codexon-teach` para registrar errores/lecciones y preparar contexto de corrección para Codex.
- `codexon-console` guarda la última interacción, etiqueta errores (`ERROR_TIMEOUT`, `ERROR_TASK_FAILED`, `USER_TEACHING`) y añade `/ensenar` y `/corregir`.

## 0.1.33

- Añadido `codexon-chat`, wrapper seguro para abrir el `codexon.py` completo desde la terminal Codex.
- `codexon-chat` reutiliza memoria/MCP/OpenRouter, fuerza `--no-sensor-loop` y usa bloqueo para evitar sesiones duplicadas.

## 0.1.32

- `codexon-console` acepta texto libre en modo chat: crea una tarea inmediata, espera el resultado y lo muestra en el prompt.

## 0.1.31

- Añadido `codexon-console`, un prompt interactivo con historial para controlar el servicio Codexon desde la terminal Codex.
- Permite consultar estado, logs, tareas, agentes y crear tareas hablando con la API web local de Codexon.
- Añadido banner de bienvenida en la terminal con los comandos principales `codex` y `codexon-console`.

## 0.1.30

- Añadida opción `ingress_target` para alternar el botón Ingress entre terminal Codex y panel web Codexon tras reiniciar.
- Cuando `ingress_target: "codexon"`, Codexon web escucha en `8099` y la terminal Codex pasa a `8098`.

## 0.1.29

- Añadido Codexon como servicio opcional dentro del add-on Codex funcional.
- La terminal `ttyd + tmux` e Ingress `8099` se mantienen sin cambios.
- Codexon se inicializa en `/data/codexon/app` para que Codex pueda modificarlo de forma persistente.
- Añadido panel web opcional de Codexon en el puerto directo `8098`.

## 0.1.28

- La terminal web vuelve a adjuntar a una sesión persistente `tmux` llamada `codexon`.
- Al reconectar desde el panel lateral, se recupera la misma shell en vez de arrancar otra sesión.

## 0.1.27

- PlatformIO usa `/data/codex/platformio` como caché persistente para compilaciones ESPHome.
- Exportadas `PLATFORMIO_CORE_DIR` y `PLATFORMIO_PACKAGES_DIR` para evitar fallback a `/tmp`.

## 0.1.26

- Añadido ESPHome CLI al build del add-on mediante un entorno virtual en `/opt/esphome`.
- Añadido `esphome-version-check` para avisar al arrancar si PyPI publica una versión más nueva.

## 0.1.25

- Si `SUPERVISOR_TOKEN` no está disponible, `ha-api` usa la API directa de Home Assistant en `http://homeassistant:8123/api`.
- `remote-home-assistant` cae automáticamente a `http://homeassistant:8123/api/mcp` cuando no hay `SUPERVISOR_TOKEN`.

## 0.1.24

- `ha-api` y `remote-home-assistant` priorizan `SUPERVISOR_TOKEN` para el proxy interno `http://supervisor/core/api`.
- `home_assistant_token` queda como fallback, no como credencial principal para esas rutas.

## 0.1.23

- `ha-api` y el MCP remoto vuelven a priorizar el token largo de Home Assistant.
- `SUPERVISOR_TOKEN` queda solo como fallback final.

## 0.1.22

- `remote-home-assistant` y `ha-api` priorizan `SUPERVISOR_TOKEN` para acceso interno a Home Assistant.
- El token largo del usuario queda como override explícito, no como valor por defecto para rutas internas.

## 0.1.21

- `remote-home-assistant` ahora reutiliza `home_assistant_token` como fallback de autenticación.
- Evita tener que duplicar el mismo token en dos campos distintos.

## 0.1.20

- Cambiada la grabación del terminal web de `tee` a `script -f -a` para conservar un TTY real.
- `codex .` vuelve a ver `stdout` como terminal interactiva.

## 0.1.19

- La terminal web duplica la salida con `tee`, así se ve en pantalla y también queda en el log.

## 0.1.18

- Eliminadas opciones no soportadas por `ttyd 1.7.7` (`--reconnect`).
- Restaurado `--writable` para que la terminal web acepte entrada.

## 0.1.17

- El panel web escribe logs y runtime en `/share/codexon/` para poder leerlos desde File Browser o desde otro PC.

## 0.1.16

- Añadido `web-terminal.sh` con trazas a `/data/logs/web-terminal.log`.
- Redirigida la salida de `ttyd` a ese mismo log para diagnosticar pantallas en blanco.

## 0.1.15

- Bump de versión para publicar la terminal web directa con tema visible.

## 0.1.14

- Bump de versión para publicar la terminal web visible y directa.

## 0.1.13

- La terminal web vuelve a compartir sesión vía `tmux`, ahora con el patrón `ttyd tmux -u new -A -s codexon bash -l`.
- El panel lateral debería reconectar a la misma shell en vez de abrir una sesión vacía.

## 0.1.12

- Simplificada la terminal web para arrancar un login shell directo en `WORKSPACE`.
- Eliminado `tmux` de la ruta de arranque del panel web para evitar fallos `execvp`.

## 0.1.11

- `ttyd` ahora invoca `bash` directamente con el wrapper de terminal.
- `codexon-shell` usa `tmux new-session -A` para evitar fallos al adjuntar.

## 0.1.10

- El panel web usa `tmux` como backend para resistir desconexiones.
- `ttyd` arranca con `--reconnect 30` y `--ping-interval 2` para reducir cortes de websocket.

## 0.1.9

- Migrado el registro MCP al comando `codex mcp add`, que es lo que Codex CLI usa de verdad.
- Eliminadas opciones MCP muertas que no se estaban aplicando.

## 0.1.8

- Añadido paquete `bubblewrap` para que Codex use el sandbox del sistema sin avisos.

## 0.1.7

- Eliminado `build.yaml` obsoleto.
- Movidos los parámetros de build al Dockerfile.

## 0.1.6

- Corregida instalación de `ttyd`: Debian bookworm no lo publica como paquete apt, ahora se descarga el binario oficial `1.7.7` para `amd64`/`aarch64`.

## 0.1.5

- Corregido schema de `mcp_config` y `mcp_server_headers`: Home Assistant no acepta `dict?`, ahora se configuran como JSON en texto.
- Eliminadas arquitecturas antiguas para evitar avisos de Supervisor.

## 0.1.4

- Añadidas arquitecturas `armhf`, `armv7` e `i386` para que el Store no oculte el add-on en instalaciones de 32 bits.
- Actualizada etiqueta Docker `io.hass.type` al valor actual `app`.

## 0.1.3

- Añadido panel lateral por Home Assistant Ingress.
- Añadida terminal web `ttyd` en el puerto interno `8099`.
- Añadido wrapper `codexon-shell` para abrir la terminal en el workspace configurado.
- SSH queda como acceso alternativo opcional.

## 0.1.2

- Documentado flujo principal con inicio de sesión ChatGPT/Codex en vez de API key.
- Añadido helper `codex-login-chatgpt` para autenticación por código de dispositivo en entornos headless.
- Configurado almacenamiento de credenciales de Codex en fichero persistente bajo `/data/codex`.
- Evitado exportar `OPENAI_API_KEY` cuando la opción está vacía.

## 0.1.1

- Añadidas opciones explícitas `home_assistant_token`, `mcp_server_url`, `mcp_server_api_key` y `mcp_server_headers`.
- Añadidos helpers `ha-states`, `ha-services` y `ha-call-service`.
- Generado contexto `AGENTS.md` para orientar Codex hacia estados y servicios vivos de Home Assistant.
- Soporte para registrar un MCP remoto en `/data/codex/mcp-servers.json`.

## 0.1.0

- Scaffold inicial del add-on.
- Instalación de Codex CLI mediante `@openai/codex`.
- Montajes RW para configuración de Home Assistant, add-ons, backups, media, share y SSL.
- Acceso a Home Assistant API y Supervisor API.
- Servidores MCP filesystem/memory opcionales.
- SSH opcional mediante claves públicas.

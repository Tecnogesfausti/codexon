# Codexon

Codexon ejecuta Codex CLI dentro de Home Assistant como add-on con permisos amplios. Está orientado a administrar configuración, add-ons locales, carpetas compartidas y servicios accesibles mediante Supervisor.

## Panel lateral

El add-on usa Ingress y aparece en la barra lateral de Home Assistant como **Codexon**. El panel único ofrece dos pestañas: **Estadísticas** de Codexon y **Terminal** Codex.

La terminal continúa siendo `ttyd + tmux`: conserva la edición interactiva, las teclas especiales, el historial y la sesión al cambiar de pestaña o reconectar.

La pestaña **Archivos y OpenCode** permite navegar las rutas de `codexon_fs_roots`, crear carpetas, subir archivos de hasta 100 MB, descargar archivos y adjuntarlos a un prompt. Busca y selecciona un modelo de OpenRouter, escribe el prompt y pulsa **Enviar**. La página muestra tokens y coste estimado por respuesta y por conversación; el importe en euros usa el coste que informa OpenCode y el cambio de referencia EUR/USD del BCE. Si OpenCode no proporciona coste o no se puede consultar el cambio, aparece `—` en lugar de un importe inventado. OpenCode ejecuta cada petición desde la carpeta de trabajo mostrada; **Nueva conversación aquí** usa la carpeta que estás explorando. **Bash y escritura habilitados** viene marcado para que el agente pueda usar comandos y crear o modificar archivos; desmárcalo para limitar una petición a lectura y búsqueda. El panel se sirve por Ingress y necesita `codexon_web_enabled: true`.

La imagen incluye `pandoc`, `pdflatex`, `wkhtmltopdf`, `xvfb-run`, `pdftotext`, `pdfinfo`, `qpdf` y `gs`. Para HTML con archivos locales usa `html-to-pdf entrada.html salida.pdf`; el comando prepara Xvfb y permite leer imágenes y CSS de la misma carpeta. Desde la terminal también puedes ejecutar `opencode` directamente para usar las mismas herramientas.

Desde ese panel puedes ejecutar:

```sh
codex-login-chatgpt
codex /ha_config
ha-states
ha-services
host-shell
```

## Qué monta

- `/ha_config`: configuración de Home Assistant.
- `/addon_config`: configuración propia del add-on.
- `/all_addon_configs`: configuraciones de todos los add-ons.
- `/addons`: add-ons locales.
- `/share`, `/media`, `/backup`, `/ssl`: carpetas estándar de Home Assistant.

Todos estos montajes están en modo lectura/escritura.

## Tokens

Home Assistant inyecta `SUPERVISOR_TOKEN` automáticamente cuando `hassio_api` y `homeassistant_api` están activados. Este add-on también permite configurar `home_assistant_token` para llamadas directas o persistentes contra la API de Home Assistant. `ha_long_lived_token` se mantiene como alias compatible.

Usa un token dedicado:

1. En Home Assistant, abre tu perfil de usuario.
2. Crea un Long-Lived Access Token.
3. Pégalo en la opción `home_assistant_token`.
4. Revócalo si dejas de usar el agente.

Con ese token, Codex puede leer todos los estados y llamar servicios mediante:

```sh
ha-states
ha-services
ha-api GET /states
ha-api GET /services
ha-call-service homeassistant restart '{}'
```

## Codex

El contenedor instala Codex CLI con:

```sh
npm install -g @openai/codex
```

La forma recomendada es iniciar sesión con ChatGPT/Codex desde una terminal del contenedor:

```sh
codex-login-chatgpt
```

El comando usa autenticación por código de dispositivo. Abres el enlace en tu navegador, introduces el código y Codex guarda la sesión en `/data/codex/auth.json`. No hace falta `openai_api_key` para este modo.

Después puedes lanzar una sesión manual:

```sh
codex --model "$CODEX_MODEL" "$WORKSPACE"
```

Por defecto `WORKSPACE=/ha_config`.

`openai_api_key` solo es necesaria si prefieres usar facturación de OpenAI API por uso.

## GitHub

La imagen incluye GitHub CLI de forma permanente. Su configuración se guarda bajo `CODEX_HOME=/data/codex`, por lo que puede conservarse entre reinicios y actualizaciones del add-on:

```sh
gh auth login -h github.com
gh auth status
gh repo view Tecnogesfausti/codexon
```

No guardes tokens dentro del repositorio ni en ficheros del workspace. Usa siempre el almacén de credenciales de `gh`.

## MCP

Si `install_mcp_servers` está activo, el arranque registra servidores MCP con `codex mcp add`:

- `ha-config`: filesystem sobre `/ha_config`, `/addon_config`, `/all_addon_configs`, `/addons` y `/share`.
- `memory`: servidor de memoria local.
- `remote-home-assistant`: servidor remoto si configuras `mcp_server_url`.

`mcp_server_url` es la única opción MCP obligatoria para Home Assistant. Si rellenas `mcp_server_api_key`, se usa esa. Si no hay `SUPERVISOR_TOKEN` en la sesión, el add-on cae automáticamente a `http://homeassistant:8123/api/mcp` y usa `home_assistant_token`.

## Helpers

El add-on incluye estos comandos:

```sh
ha-api GET /config
ha-states
ha-services
ha-call-service light turn_on '{"entity_id":"light.example"}'
supervisor-api GET /addons
esphome version
esphome-version-check
host-shell
```

Ejemplos:

```sh
ha-api POST /services/homeassistant/restart '{}'
ha-states | grep '^sensor\.'
ha-services
supervisor-api GET /addons/core_configurator/info
esphome-version-check
esphome version
host-shell
```

`host-shell` usa `nsenter` contra el proceso 1 del host. Requiere que la instalación respete `host_pid: true` y los privilegios declarados por el add-on. Es la vía para inspección avanzada del sistema cuando los montajes estándar de Home Assistant no bastan.

El arranque del panel web escribe en `/share/codexon/web-terminal.log` y deja un resumen en `/share/codexon/runtime.txt`. Si la pantalla sale en blanco, ese archivo es el primer sitio donde mirar desde File Browser o desde otro PC.


## Codexon opcional

El add-on puede arrancar Codexon como servicio 24/7 sin tocar la terminal Codex. Su fuente vive en `codexon/codexon`, se empaqueta junto con Codexon y se sincroniza a `/data/codexon/app` mediante migraciones con copia de seguridad.

Cada vivienda debe mantener su contexto fuera del repositorio. Para iniciar un perfil local:

```sh
cp /data/codexon/app/site.example.yaml /data/codexon/site.yaml
nano /data/codexon/site.yaml
```

Define ahí los roles, alias y entidades relevantes de esa instalación. Codexon también puede descubrir entidades vivas, pero el perfil evita ambigüedades y conserva las decisiones del propietario. No copies perfiles, credenciales ni bases de memoria entre viviendas.

Opciones principales:

```yaml
openrouter_api_key: "sk-or-..."
codexon_enabled: true
codexon_web_enabled: true
codexon_poll_seconds: 300
codexon_fs_roots: "/ha_config,/addon_config,/share"
```

Logs:

```sh
tail -f /data/codexon/codexon-service.log
tail -f /data/codexon/codexon-runtime.log
```

El add-on expone un único servidor web por Ingress `8099`. Dentro del contenedor, el portal envía `/stats/` a Codexon, `/workspace/` a la nueva pestaña de archivos y OpenCode, y `/terminal/` a ttyd; los servicios internos sólo escuchan en `127.0.0.1` y no publican puertos adicionales. La opción antigua `ingress_target` se conserva únicamente para que las configuraciones instaladas sigan siendo válidas, pero ya no altera el panel ni los puertos.

Desde la terminal Codex puedes controlar el servicio real sin arrancar otro `codexon.py`:

```sh
codexon-console
```

La consola usa historial y flecha arriba. Si escribes texto libre, lo envía al servicio Codexon como una tarea inmediata y espera el resultado:

```text
busca retenciones cerca de casa
```

Comandos útiles dentro del prompt:

```text
/estado
/tareas
/crear Probar fichero | Escribe 100 veces no memarees en mareo.txt
/agentes
/logs 120
/salir
```

`codexon-console` habla con la API web local de Codexon en su puerto interno `8098`.

Para conversar con el Codexon completo, usando `codexon.py` real, memoria, MCP y herramientas:

```sh
codexon-chat
```

`codexon-chat` usa bloqueo para evitar dos sesiones simultáneas y siempre arranca con `--no-sensor-loop`, de modo que no duplica los observadores 24/7 del servicio.

Para enseñar o modificar Codexon desde ese mismo chat:

```text
/codex enséñame a apagar el aire acondicionado cuando suba el precio de la luz
```

El comando registra la petición, abre Codex interactivamente y vuelve a `codexon-chat` al salir. Codex revisa la nota generada, inspecciona la fuente canónica y verifica cualquier cambio. No publica en GitHub sin una petición explícita.


Al abrir la terminal aparece un banner con los dos caminos principales: `codex --model "$CODEX_MODEL" "$WORKSPACE"` para trabajar sobre código y `codexon-console` para operar el servicio.



### Enseñar y corregir Codexon con Codex

Cuando Codexon responda mal o use una herramienta de forma incorrecta, desde `codexon-console` puedes guardar la última interacción como lección:

```text
/ensenar Debe resolver nombres parciales de entidades HA antes de consultar historico
```

Si quieres abrir Codex directamente para corregir código:

```text
/corregir Debe resolver sensor ITORRE692 a sensor.itorre692_temperature
```

También puedes hacerlo desde la shell:

```sh
codexon-teach "Corrige la consulta historica de temperatura alrededor de una hora"
```

Esto crea:

```text
/data/codexon/teach/latest.md
/data/codexon/teach/lessons.jsonl
/data/codexon/CODEX_NOTES.md
```

Codex debe revisar `latest.md`, tocar `/data/codexon/app`, ejecutar pruebas si existen y explicar el cambio. Los fallos quedan etiquetados con clases como `ERROR_TIMEOUT`, `ERROR_TASK_FAILED` o `USER_TEACHING`.

## SSH opcional

El acceso principal es el panel lateral por Ingress. SSH queda como acceso alternativo: activa `ssh_enabled` y añade claves públicas en `ssh_public_keys`. El puerto interno es `2222/tcp`; asigna un puerto de host desde la pantalla del add-on si quieres entrar por SSH.

Una vez dentro:

```sh
codex-login-chatgpt
codex /ha_config
```

## Riesgos

Este add-on se declara con:

- `full_access: true`
- `protected: false`
- `apparmor: false`
- `host_pid`, `host_dbus`, `host_ipc`, `host_uts`
- `hassio_role: admin`
- montajes RW de configuración y add-ons

Eso permite cambiar o romper el sistema con facilidad. Úsalo solo en redes y máquinas de confianza.
# WhatsApp directo con Codexon

Codexon incorpora y mantiene el núcleo Baileys de HAWhatsUp dentro de su
propia imagen. No usa MQTT, HTTP, puertos ni autenticación entre componentes:
Codex entrega el transporte a la tarea interna de Codexon y ambos se comunican
por una tubería privada JSON Lines.

Activa `codexon_whatsapp_enabled` y reinicia el add-on. En el primer arranque,
abre el panel existente de Codexon y vincula WhatsApp con el QR de la sección
**WhatsApp**. La sesión queda persistida en `/data/codexon/whatsapp/auth`.

`codexon_whatsapp_allowed_senders` debe contener los números autorizados.
Vacío rechaza todas las órdenes; usa números internacionales sin necesidad
del signo `+`. `codexon_whatsapp_wake_words` permite exigir una
de varias palabras de activación separadas por `|`, por ejemplo
`casa|huerto|asistente|ia|robot`. No distingue mayúsculas ni acentos y elimina
la palabra antes de entregar la orden. Las órdenes de grupos se rechazan.
Los mensajes enviados por la propia cuenta requieren también un número
autorizado. Las palabras de activación siguen aplicándose antes
de entregar la orden a Codexon.

Para pedir un presupuesto LLM antes de ejecutar, añade `$` inmediatamente a
la palabra de activación: `casa$ cuando haga 25 grados avisa`. Codexon muestra
las etapas, modelos y coste estimado en céntimos USD sin llamar antes a ningún
modelo. El presupuesto queda persistido por chat. Responde `vamos`, `más
barato` o `cancelar`; no hace falta repetir la palabra de activación. El modo
económico reduce el contexto recuperado y usa Gemini Flash-Lite. Al terminar se
muestra el coste real frente al estimado.

## Instalación con solo electricidad

Usa [el perfil eléctrico de ejemplo](codexon/site.electricity.example.yaml) y adapta los sensores al nuevo HA. [Supervisión del hogar](codexon/docs/home-supervision.md) explica unidades, histórico y módulos opcionales. No se necesitan cámaras, sensores de agua ni AppDaemon para las tareas y el aprendizaje eléctrico.

## Error de arranque S6 / PID 1

Desde 0.3.18 la imagen arranca directamente `codexon-entrypoint`, que inicia los servicios y deja nginx en primer plano. El complemento usa `host_pid: true` y no puede utilizar `/init` de S6 como inicializador. Si aparece `s6-overlay-suexec: fatal: can only run as pid 1` tras actualizar, refresca el catálogo e instala 0.3.18 o posterior. No añadas `init` a las opciones del usuario: es una propiedad de la configuración del complemento.

## Intercambio entre dos Codexon

Cada instancia expone la API v1 de temperatura e histórico y la API v2 de mensajes en el puerto interno 18741 al activar `intercambio_enabled`. El proceso escucha independientemente de la pestaña web. Responde a saludos y consultas de temperatura exterior y presenta otros mensajes como notificaciones persistentes en HA. Los mensajes no ejecutan órdenes de sistema.

Configurar en cada complemento `/addon_config/intercambio/config.json`. Ejemplo para casa-a:

    {"site":"casa-a","peer":"casa-b","timezone":"Europe/Madrid","temperature_entity":"sensor.estacion_meteo_temperatura_exterior","peer_host":"homeassistant-1.tailf49ff4.ts.net","peer_ip":"100.97.55.37"}

Casa-b invierte site y peer, selecciona su sensor WH2650 real y utiliza el host e IP de casa-a. En el mismo directorio instalar token_entrante, token_saliente y token_appdaemon (tres secretos distintos, permisos 0600, mínimo 32 caracteres). El token saliente coincide con el entrante del par. Para migrar un buzón previo, parar su escucha, conservar una copia y migrar los mensajes con comprobación del esquema; el esquema de casa-a 2.1 es compatible. Redirigir Serve al puerto 18741 de Codexon después de comprobar las rutas internas.

AppDaemon usa el nombre interno del complemento (consultar hostname en Supervisor), con `Authorization: Bearer <token_appdaemon>`. Guardar el secreto en la configuración privada de AppDaemon. GET /intercambio/v2/messages?limit=100 devuelve recibidos; after acepta el UUID del último mensaje procesado. POST /intercambio/v2/messages envía al par. Ejemplo desde un callback de AppDaemon:

    import requests
    import uuid
    message_id = str(uuid.uuid4())
    payload = {"id": message_id, "thread_id": message_id, "body": "¿Qué temperatura exterior hay?"}
    response = requests.post(self.args["intercambio_url"] + "/intercambio/v2/messages",
                             json=payload, headers={"Authorization": "Bearer " + self.args["intercambio_token"]},
                             timeout=15)
    response.raise_for_status()

201/200 indican aceptación por el par y 202 indica guardado local pendiente de entrega. Conservar ambos UUID al reintentar. Las respuestas llevan el mismo thread_id.

Desde 0.3.23 se configura directamente en las opciones del complemento. Activar intercambio_enabled, indicar intercambio_site (nombre propio) y poner el mismo intercambio_token privado de al menos 32 caracteres en cada hogar participante. Para enviar respuestas automáticas configurar intercambio_peer e intercambio_peer_host con el nombre HTTPS del otro hogar; intercambio_peer_ip permite resolver fallos de DNS conservando el certificado. El sensor intercambio_temperature_entity y la lista intercambio_scripts son opcionales. Se conserva la lectura de config.json de instalaciones anteriores.

AppDaemon o cualquier cliente con conectividad al endpoint puede usar ese mismo Bearer para entregar mensajes al hogar destino. GET /intercambio/v2/manifest enumera actions. POST /intercambio/v2/actions/script.nombre solicita el arranque de ese script configurado en el hogar receptor y devuelve 202. Si se pierde la respuesta, comprobar la ejecución antes de repetir la petición. Cada titular del token puede solicitar todas las acciones anunciadas del hogar. La interfaz de mensajes distingue el cliente local mediante token_appdaemon para consultar recibidos o enviar desde el hogar. No usar tokens en URLs.


## Telegram

La pestaña Telegram muestra conversaciones y permite enviar mensajes. En esta instalación, CASA, la integración Telegram bot de Home Assistant, recibe los mensajes y realiza los envíos. Codexon escucha telegram_text y telegram_command mediante WebSocket, valida el bot, el chat y el usuario, y procesa las peticiones con su motor habitual. El envío se realiza mediante telegram_bot.send_message.

La configuración y las colas se guardan en /data/codexon/telegram. El transporte homeassistant utiliza el ID de la integración CASA y los IDs autorizados de chat y usuario. El token del bot permanece en Home Assistant. El canal conserva el transporte directo opcional para instalaciones con un bot dedicado.

Se aplican los permisos y confirmaciones de Codexon para ejecutar acciones. Los mensajes duplicados se descartan. Las acciones cuyo resultado quedó incierto al reiniciar requieren revisión antes de repetirlas. La pestaña permite desactivar el canal sin retirar la integración de Home Assistant.

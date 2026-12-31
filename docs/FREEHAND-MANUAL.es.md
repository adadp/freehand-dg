# Freehand DG: descripción general y manual

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Este manual se divide en cuatro partes: qué es Freehand DG, qué añade la edición para Windows, flujos de trabajo recomendados y una breve sección de solución de problemas. Abarca la versión upstream FreeHand v0.2.2 y Freehand DG 0.2.2-win.4. Para cambiar el idioma del manual, abre **Configuración → Apariencia → Idioma**, elige uno de los veinte idiomas y vuelve a abrir **Ayuda → Manual de Freehand DG** (F1).


> Deshacer y retroceder con restauración de archivos protegen los archivos ignorados preexistentes cuando cambian las reglas de Git o la rama. La vista de cambios predeterminada no expone su contenido. Los puntos de control históricos sin pruebas suficientes conservan los archivos ambiguos o rechazan la restauración; si falta el final registrado del turno, se rechaza. Haz una copia de seguridad y revisa los cambios propuestos antes de restaurar. Si faltan puntos de control necesarios o contenido guardado, la restauración de archivos se rechaza antes de modificar archivos o el historial del chat. Los puntos de control pueden depender de objetos Git del proyecto que podrían desaparecer al limpiar el repositorio; no sustituyen a una copia de seguridad. La espera de un punto de control en Windows está limitada a diez segundos. Los puntos de control completados y consumidos legítimamente en una restauración exitosa ya no impiden una acción de deshacer válida posterior. Si no se puede finalizar el historial de restauración, se rechaza cualquier restauración de archivos posterior; es posible que los archivos o el historial de conversación ya hayan cambiado. Revisa el espacio de trabajo y el historial antes de volver a deshacer; no repitas la restauración. Normalmente, un push apunta al nombre de la rama actual en el remoto seleccionado, aunque la rama siga otra con un nombre diferente. Se respetan las configuraciones explícitas upstream o tracking. Las confirmaciones de push y pull request muestran el destino exacto, y Pull muestra la rama seguida. Las instantáneas omiten descargas parciales comunes y archivos individuales superiores a 10 MiB. El presupuesto de contenido modificado es de 100 MiB por turno; poco espacio en disco puede impedir un punto de restauración. Historial limitado a 100 puntos por sesión y caducidad tras 30 días sin un nuevo límite registrado. DG conserva la admisión mediante identificadores de archivo verificados, la protección de rutas ignoradas y contra su divulgación, las comprobaciones históricas y la restauración desde contenido preparado. Un punto descartado o caducado no es un punto consumido correctamente; una cobertura insuficiente exige rechazar la restauración antes de modificar archivos o historial de conversación.

## Índice

1. [Qué es Freehand DG](#1-qué-es-freehand-dg)
2. [Freehand DG para Windows](#2-freehand-dg-para-windows-adadpfreehand-dg)
3. [Flujos de trabajo recomendados](#3-flujos-de-trabajo-recomendados)
4. [Solución de problemas](#4-solución-de-problemas)

---

## 1. Qué es Freehand DG

El logotipo se anima cuando se abre la ventana y cuando inicias un nuevo chat. Si has activado la reducción de movimiento en Windows, el logotipo permanece estático. Puedes comprobar este ajuste en «Configuración de Windows → Accesibilidad → Efectos visuales → Efectos de animación».

Freehand DG es una compilación comunitaria para Windows, mantenida por ADADP, de FreeHand, un entorno de agente (agent harness) de Microsoft Research. Ofrece a un modelo avanzado una breve descripción del entorno (unas 200 palabras), una única herramienta (`bash`) y el control sobre su propio contexto. Tú planteas una tarea y el modelo decide cómo resolverla: qué archivos leer, qué comandos ejecutar y qué conservar en memoria.

Hay tres formas de usar la aplicación de escritorio de DG, la interfaz web y la CLI integrada. Cuando se inician con el mismo directorio de datos de DG, comparten sesiones y configuración. Usa el `freehand.exe` integrado en DG si Microsoft FreeHand también está instalado en tu PATH:

- **Aplicación de escritorio:** una ventana con el chat junto a los paneles **Archivos (Files)**, **Cambios (Changes)**, **Git** y **Vista previa (Preview)**, además de un terminal desplegable.
- **Interfaz web:** ejecuta `freehand web` para abrir la misma interfaz en un navegador en `127.0.0.1`.
- **Interfaz de terminal:** ejecuta `freehand` dentro de una carpeta de proyecto. `freehand -p "task"` ejecuta una sola tarea de forma no interactiva.

### Cómo funciona un chat

```mermaid
flowchart TD
    U["Tú: escribes una tarea en el chat"] --> C["Freehand DG añade contexto: carpeta, SO,<br/>AGENTS.md, lista de skills, nombres de servidores MCP"]
    C --> M["Modelo"]
    M -- "ejecuta un comando bash" --> B["Shell: archivos, git, pruebas, compilaciones"]
    B -- "freehand mcp call" --> X["Servidores MCP"]
    B -- "lee SKILL.md" --> S["Skills"]
    X --> B
    S --> B
    B -- "salida" --> M
    M -- "respuesta" --> R["Resultado: respuesta, archivos editados, diff"]
    R --> U
```

- **Carpetas y proyectos.** La barra lateral muestra **Proyectos**, las carpetas en las que has trabajado, con sus sesiones debajo. **Chats** contiene las sesiones sin proyecto, que se ejecutan en una carpeta que Freehand DG crea bajo `~/.freehand-dg/workspaces/`. La primera vez que abres una carpeta, Freehand DG pregunta: *«¿Confías en los archivos de esta carpeta?»*. Responder sí o no solo controla si el `AGENTS.md` y las skills de proyecto de esa carpeta se entregan al modelo.
- **Modelos y servicios.** Puedes iniciar sesión con una suscripción de ChatGPT o usar una clave de API. Admite OpenAI, Anthropic, GitHub Copilot (experimental), Amazon Bedrock, Azure, Google Vertex AI y endpoints o gateways compatibles con OpenAI. Cambia de modelo con `/model` o mediante el selector de modelo junto al botón Enviar. Gestiona las conexiones guardadas en Configuración → **Modelos**.
- **Herramientas.** El modelo tiene una única herramienta, `bash`, y construye todo lo demás encima de ella. Invoca servidores MCP mediante `freehand mcp tools` y `freehand mcp call`.
- **Skills.** Una skill es una carpeta que contiene un archivo `SKILL.md`. El modelo ve el nombre, la descripción y la ruta de cada skill, y lee el archivo cuando una tarea coincide. Escribir `/NAME` pide al modelo que use esa skill.
- **AGENTS.md.** Tu `~/.freehand-dg/AGENTS.md` personal y los archivos `AGENTS.md` de una carpeta de confianza se añaden al primer mensaje.
- **Sin avisos de aprobación.** Freehand DG no tiene entorno aislado (sandbox) y nada pide permiso antes de ejecutar un comando. Los comandos se ejecutan con los privilegios de tu cuenta. Para código no confiable, aísla Freehand DG externamente, por ejemplo en un contenedor o una máquina virtual. Un hook `pre_bash` en `config.json` puede rechazar comandos, y deshacer (undo) puede restaurar archivos.

### Qué puede hacer

- Respuestas en streaming, interrupción con **Esc** y envío de un nuevo mensaje mientras el modelo está trabajando. Ese mensaje pasa al siguiente turno o redirige la respuesta actual en los modelos GPT-6 de OpenAI.
- Deshacer (Undo) y retroceder (rewind). Se guarda una instantánea de los archivos antes de cada mensaje tuyo, y **Deshacer estos (Undo these)** o `/undo` los restaura. La restauración requiere un punto de control válido y contenido guardado disponibles.
- Vista de diff de lo cambiado desde el último mensaje, con **Comentar / comentario (Comment / feedback)** en un archivo. El comentario se añade a tu borrador y no se envía directamente al modelo.
- Git integrado: estado, diff, preparación (stage), commits, ramas, fetch, pull, push y pull requests con `gh`.
- Worktrees, terminal integrado y vista previa para archivos y sitios locales.
- Sesiones: buscar, renombrar, fijar, archivar, exportar como página web y papelera con restauración.
- Novedades en v0.1.4: matemáticas mejoradas en las respuestas, navegación entre imágenes en la vista previa, y conservación de tus propias ediciones al deshacer o retroceder. Las sesiones ACP (`freehand acp`) permiten que editores y otras herramientas controlen Freehand DG con servidores MCP por sesión (disponible en la compilación de Windows desde win.2). La interfaz web ya no guarda el token de acceso en una cookie: la página lo elimina de la dirección y lo envía en una cabecera (upstream #289).

### Guardar un chat antes de enviar un mensaje

Haz clic en el título de un chat nuevo, pulsa **F2** o escribe `/rename` para nombrarlo antes de enviar nada. Se guarda localmente sin enviar ningún mensaje. Si está en cola un nuevo worktree de Git, borra primero esa selección antes de renombrar un chat no enviado.

Nombra un chat o fíjalo y aparecerá en su sección habitual de la barra lateral, en **Buscar (Search)** y en **Ir a cualquier lugar (Go anywhere)**. Un chat en blanco sin tocar no permanece en tu historial. Los chats archivados siguen apareciendo en la búsqueda. Un chat **Sin proyecto (No project)** conserva su carpeta de trabajo original cuando copias o mueves su contenido a un proyecto; puedes abrirla desde **Archivos → Acciones de carpeta → Abrir carpeta de trabajo (Open working folder)**.

### Secciones de Configuración

| Sección | Para qué sirve |
|---|---|
| General | Comportamiento de chats, editor para abrir archivos, notificaciones y, en la compilación de Windows, minimizar a la bandeja al cerrar, **Inicio (Startup)** (iniciar maximizado o en pantalla completa) y **Actualizaciones (Updates)** (comprobación y descarga automáticas) |
| Apariencia | Tema (Sistema, Claro, Oscuro y, en la compilación de Windows, CAB Parchment y Omarchy), fuente, densidad e idioma (veinte idiomas) |
| Atajos de teclado | Personaliza teclas para acciones frecuentes |
| Modelos | Modelo predeterminado, conexiones e inicios de sesión |
| Contexto | Resumen automático opcional de chats largos (desactivado por defecto) |
| Servidores MCP | Añade, prueba y elimina servidores MCP |
| Skills | Tus skills: instalar, importar, crear, editar y eliminar |
| GitHub | Compilación de Windows: gh, Git for Windows, inicio de sesión en GitHub y servidor MCP de GitHub |
| Uso | Coste estimado a partir del consumo de tokens |
| Espacios de trabajo (Workspaces) | Carpetas que Freehand DG crea para los chats sin proyecto |
| Papelera | Chats eliminados |
| Acerca de | Versión, estado del servicio y (en la compilación de Windows) **Novedades (What's new)** |
| Manual de Freehand DG | Compilación de Windows: abre este manual en su propia ventana |

### Atajos y comandos de barra

| Tecla (aplicación / navegador) | Acción |
|---|---|
| `Ctrl+N` | Nueva sesión |
| `Ctrl+O` (aplicación) | Abrir carpeta |
| `Ctrl+K` | Ir a cualquier lugar / buscar sesiones |
| `Ctrl+B` | Mostrar u ocultar la barra lateral |
| `Ctrl+,` | Configuración |
| `Ctrl+F`, `Ctrl+G` | Buscar en el chat, siguiente coincidencia |
| `Alt+1` … `Alt+3` (aplicación) | Paneles Archivos, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Enviar / nueva línea / encolar el siguiente mensaje |
| `Esc` | Detener el modelo |

| Comando de barra | Acción |
|---|---|
| `/new`, `/resume`, `/rename` | Iniciar, reanudar o renombrar una sesión |
| `/model`, `/effort` | Cambiar de modelo o de nivel de esfuerzo de razonamiento |
| `/diff`, `/undo` | Ver los cambios, restaurar archivos |
| `/mcp`, `/skills` | Abrir la configuración de Servidores MCP o Skills |
| `/login`, `/settings`, `/help` | Iniciar sesión, abrir Configuración, listar comandos |
| `/NAME` | Pedir al modelo que use la skill NAME |

La interfaz de terminal añade más teclas y comandos, incluidos `/init`, `/review` y `/export`; `?` y `/help` los muestran.

---


## 2. Freehand DG para Windows (adadp/freehand-dg)

> Freehand DG es una edición de FreeHand de Microsoft para Windows mantenida de forma independiente por ADADP AI LTD. ADADP no está afiliada a Microsoft. Microsoft no patrocina ni respalda esta edición.

Microsoft FreeHand es compatible con macOS y Linux. La [vista previa v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) también incluye un instalador nativo oficial de Windows x64, CLI e interfaz web; consulta la [guía de Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Compilar desde el código fuente es opcional.

Freehand DG 0.2.2-win.4 es una edición independiente para Windows basada en la versión upstream v0.2.2. Ambas ediciones nativas usan Git for Windows sin WSL. DG añade el Delivery Guard opcional, evidencias de entrega verificables y registros de aprobación humana, una interfaz en veinte idiomas con escritura de derecha a izquierda en hebreo y árabe, temas adicionales, manuales localizados y mejoras propias de escritorio y actualización en Windows. Informa de los errores específicos de DG en [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) y de los errores de Microsoft FreeHand en el repositorio upstream.

**Importante al actualizar:** Freehand DG 0.2.2-win.4 utiliza `%USERPROFILE%\.freehand-dg`, independiente de `%USERPROFILE%\.freehand` de Microsoft FreeHand. Actualizar desde compilaciones anteriores de DG comienza con un perfil de datos nuevo si el nuevo directorio principal aún no existe. Los chats anteriores, borradores, skills, ajustes e inicios de sesión no se migran ni se borran. Solo el idioma y el tema guardados del escritorio se transfieren a un directorio principal predeterminado de DG ausente; nunca se sobrescriben los ajustes existentes en el nuevo directorio ni perfiles anulados explícitamente. Una lista de chats vacía no indica pérdida de datos. Conserva tu carpeta anterior y tu copia de seguridad. Una variable `FREEHAND_HOME` explícita anula el valor predeterminado; no apuntes ambas ediciones a la misma carpeta de datos. El directorio compartido `~/.agents/skills`, el Administrador de credenciales de Windows y las credenciales externas de Git/GitHub no se aíslan mediante este directorio principal; los perfiles no predeterminados explícitos no detectan las skills compartidas.

**Antes de actualizar desde 0.1.6-win.4:** mientras sigas en tu instalación original de DG con su perfil de datos original, exporta a HTML los chats que necesites (incluidos los resúmenes de recibos del host). Para las evidencias selladas de Delivery Guard, utiliza también Evidence → Export para guardar el informe Markdown. Son copias de referencia, no perfiles importables ni registros completos de recibos; revísalas antes de compartirlas. Sal de ambas ediciones y haz una copia de seguridad privada de tu antigua carpeta de datos y de los ajustes de escritorio de DG. No copies `auth.json`, credenciales ni toda la carpeta antigua en el perfil nuevo, ni apuntes ambas ediciones al mismo directorio principal. Para revertir, cierra DG y reinstala el instalador anterior verificado en su ubicación original; conserva ambas carpetas de datos y usa la carpeta antigua solo después de confirmar que Microsoft FreeHand no la está utilizando. Si necesitas acceder a datos antiguos después de actualizar, conserva el original y prueba primero la recuperación en una copia separada. Los pasos de coexistencia y recuperación probados se documentan en las [comprobaciones de coexistencia y recuperación](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md).

### Instalación

1. **Git for Windows es obligatorio.** Instálalo mediante el paso opcional del instalador o sigue [Configuración de Git for Windows](#configuración-de-git-for-windows-obligatoria) más abajo.
2. **Descarga** `Freehand-DG-Windows-<version>-x64-Setup.exe` (las versiones anteriores a 0.1.6-win.4 usaban `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) y `SHA256SUMS.txt` desde la [última versión](https://github.com/adadp/freehand-dg/releases/latest).
3. **Verifica tu descarga:** ejecuta `Get-FileHash .\Freehand-*-Windows-*.exe` en PowerShell y compara el hash con la línea de ese archivo en `SHA256SUMS.txt`.
4. **Ejecuta el instalador tras verificarlo.** Incluso un instalador firmado digitalmente puede activar SmartScreen. Comprueba el editor, el estado de firma esperado y la suma de verificación en la página de la versión de GitHub. El instalador ofrece una instalación por usuario con selector de carpeta. En 0.2.2-win.4, una instalación nueva por usuario usa por defecto `%LOCALAPPDATA%\Programs\freehand-dg`. Una actualización conserva una carpeta DG válida e independiente. Nunca elijas la carpeta de Microsoft `freehand-desktop`. Si Setup detecta una instalación mixta o un registro antiguo sin resolver, detente y solicita instrucciones de recuperación; no borres ningún perfil. Termina el trabajo activo y sal de Freehand DG; el servicio en segundo plano puede seguir activo hasta quedar inactivo. La instalación y la desinstalación se detienen si la aplicación o el servicio DG están activos, sin forzar su cierre.
5. **Inicia Freehand DG** desde el menú Inicio cuando Git for Windows esté listo e inicia sesión. (Las actualizaciones pueden conservar un acceso directo administrado existente si el nuevo nombre ya está en uso.)

### Configuración de Git for Windows (obligatoria)

Freehand DG utiliza tanto **Git** como **Git Bash** para los repositorios, el seguimiento de cambios de archivos y los comandos de shell. Git for Windows es obligatorio para que Freehand DG funcione correctamente. En la página final del instalador aparece una casilla opcional y desmarcada por defecto para instalar Git en instalaciones nuevas cuando falta Git. Si la ves, termina el instalador de Freehand DG, completa el instalador propio de Git y luego inicia Freehand DG desde el menú Inicio. Utiliza el paquete WinGet `Git.Git` desde la fuente oficial `winget` de forma interactiva para que puedas revisar cada opción, sin actualizaciones automáticas. WinGet es un catálogo mantenido por Microsoft, no por el proyecto Git for Windows. Si WinGet no está disponible, usa la [descarga oficial de Git for Windows](https://git-scm.com/download/win). Cancelar, estar sin conexión u omitirlo no deshace la instalación de Freehand DG. Instala Git antes de usar Freehand DG. Si Git está configurado solo parcialmente, sigue la guía siguiente en lugar de reinstalar a ciegas.

Cuando el instalador de Git muestre sus opciones, usa estas recomendaciones. Los textos exactos pueden variar ligeramente según la versión del instalador; consulta la [referencia oficial de opciones de la interfaz](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Página del instalador | Opción recomendada | Motivo |
|---|---|---|
| Ubicación / componentes | Conserva la ubicación estándar de Git for Windows y los componentes predeterminados, incluido Git Bash. Accesos directos, Git GUI, asociaciones de archivos y Git LFS quedan a tu elección. | La detección estándar funciona; bash de WSL no es un sustituto. |
| Editor predeterminado | Nano o Visual Studio Code / tu editor preferido si ya está instalado. | Elige un editor en el que te resulte cómodo escribir mensajes de commit; Vim no es obligatorio. |
| Nombre de la rama inicial | Cambiar a `main`. | Solo afecta a los repositorios nuevos; las ramas existentes no cambian. |
| PATH | **Git from the command line and also from 3rd-party software** (la opción intermedia; obligatoria para que Freehand DG funcione de forma fiable). | Freehand DG necesita `git.exe` en el PATH; evita reemplazar globalmente los comandos del sistema de Windows con herramientas Unix. |
| Ejecutable SSH | OpenSSH integrado (Bundled OpenSSH). | Funciona sin una configuración SSH separada. Elige OpenSSH externo solo si ya tienes una configuración SSH administrada. |
| Transporte HTTPS | Biblioteca nativa Windows Secure Channel (Schannel); OpenSSL también es compatible. | Usa el almacén de certificados de confianza de Windows, lo cual es especialmente útil en equipos corporativos. Nunca desactives la validación TLS. |
| Finales de línea | Checkout as-is, commit Unix-style line endings (recomendado para código multiplataforma). | Evita conversiones inesperadas; respeta siempre el archivo `.gitattributes` del repositorio y las normas del proyecto. |
| Terminal de Git Bash | MinTTY (predeterminado) o la consola de Windows, según tu preferencia. | Solo afecta a tu ventana interactiva de Git Bash, no al terminal integrado de Freehand DG. |
| Comportamiento predeterminado de `git pull` | Only ever fast-forward (recomendado). | Cuando las ramas divergen, Git se detiene y te deja decidir en lugar de hacer merge o rebase silenciosamente. |
| Asistente de credenciales | Git Credential Manager. | Inicio de sesión seguro mediante navegador cuando sea necesario. GitHub CLI es independiente y opcional; nunca pegues secretos en el chat. |
| Opciones extra / experimentales | Activa el almacenamiento en caché del sistema de archivos; deja los enlaces simbólicos desactivados salvo que un proyecto los exija explícitamente y el host los admita. Mantén las opciones experimentales en sus valores predeterminados. | Evita cambios innecesarios en Windows y requisitos adicionales de permisos. |

Cierra y vuelve a abrir tu terminal tras instalar Git. En una **nueva ventana de PowerShell**, comprueba:

```powershell
git --version
where.exe git
```

Después abre **Git Bash** desde el menú Inicio y ejecuta:

```bash
bash --version
git --version
```

Ambas comprobaciones deben imprimir números de versión. Si PowerShell no encuentra Git, vuelve a ejecutar el instalador de Git y elige la opción intermedia de PATH, o consulta a tu administrador. Si falta Git Bash, instala la distribución estándar de Git for Windows. Reinicia Freehand DG y comprueba **Configuración → GitHub → Herramientas**. Sigue las políticas de instalación y seguridad aprobadas por tu organización. El instalador y el desinstalador de Freehand DG nunca modifican ni eliminan configuraciones de Git, repositorios, credenciales ni instalaciones de Git existentes.

### Cómo llegan las actualizaciones

La comprobación automática de nuevas versiones de Microsoft (`watch-upstream`) está actualmente desactivada. Cuando ADADP publica una versión de DG en GitHub, la aplicación de escritorio puede comprobarla y descargarla según tus ajustes.

```mermaid
flowchart TD
    RL["ADADP publica la versión de Freehand DG en GitHub"]
    RL --> A["La app comprueba en silencio 15 s tras el inicio<br/>y cada hora (si el interruptor está activo),<br/>o mediante Ayuda → Buscar actualizaciones…"]
    A --> Q{"¿Hay una versión<br/>más reciente?"}
    Q -- "no" --> Z["No se muestra nada<br/>(la ventana de actualización indica: Estás al día)"]
    Q -- "sí" --> D{"¿Descarga en segundo<br/>plano activada?"}
    D -- "no" --> AV["Aviso: Actualización disponible.<br/>Descargar"]
    AV --> V
    D -- "sí" --> V["Descarga silenciosa, verificación SHA-512<br/>con latest.yml"]
    V --> RS["Aviso: Actualización lista.<br/>Reiniciar para actualizar"]
    RS --> IN["Se instala al reiniciar o al salir<br/>cuando el servicio en segundo plano puede detenerse"]
    IN --> WN["Primer inicio de la nueva versión:<br/>Novedades se abre una vez"]
```

La aplicación lee únicamente las versiones de adadp/freehand-dg y nunca consulta las fuentes de versiones de Microsoft. Desde 0.1.5-win.3 se actualiza como las aplicaciones de escritorio habituales: comprueba y descarga en silencio y muestra un aviso discreto sobre el pie de la barra lateral cuando la actualización está lista; **Reiniciar para actualizar** la instala, y también puede instalarse al salir de Freehand DG. Configuración → **General** → **Actualizaciones** ofrece dos interruptores (**Buscar actualizaciones automáticamente**, **Descargar actualizaciones automáticamente en segundo plano**), ambos activados por defecto. **Ayuda → Buscar actualizaciones…** abre una ventana propia que muestra la comprobación, la nueva versión y sus notas, el progreso de descarga y **Reiniciar para actualizar**.

Si desactivas la descarga automática, el aviso indica **Actualización disponible** con **Descargar**. En la ventana de actualización, **Más tarde** conserva la actualización descargada hasta el próximo reinicio o salida. Tras una actualización, **Novedades (What's new)** se abre automáticamente una vez: es la misma ventana que **Ayuda → Novedades**, con todas las versiones listadas a la izquierda y la más reciente seleccionada (ver la tabla siguiente).

### Cerrar Freehand DG y actualizar de forma segura

- **Minimizar** (`–`) mantiene Freehand DG en la barra de tareas. **Cerrar** (`X`) oculta la ventana en la bandeja del sistema por defecto. Haz clic en el icono de la bandeja para mostrarla de nuevo. Si desactivas **Minimizar a la bandeja al cerrar** en Configuración → **General**, cerrar la última ventana sale de la aplicación de escritorio.
- **Archivo → Salir completamente de Freehand** (Ctrl+Q) o la misma opción de la bandeja guarda borradores y detiene el servicio inactivo. Termina primero las tareas activas y cierra los terminales integrados, que impiden la salida completa.
- El servicio se detiene por defecto tras **10 minutos de inactividad**. No está inactivo mientras se ejecuta una tarea de chat, hay un terminal abierto o una página de Freehand DG está escuchando actualizaciones, incluida otra pestaña del navegador. Cerrar la ventana de la aplicación no inicia un temporizador fijo de 10 minutos.
- Antes de actualizar, termina las tareas activas, guarda tus borradores y tu trabajo en el terminal y cierra terminales u otras páginas de Freehand DG que no necesites. Para actualizar desde la app, usa **Reiniciar para actualizar**; una actualización descargada también puede instalarse al salir. Freehand DG pospone la instalación si el servicio está ocupado o no puede detenerse con seguridad.
- Para una actualización manual, utiliza **Archivo → Salir completamente de Freehand** o la misma opción de la bandeja antes de ejecutar el instalador. Aplaza la actualización si el servicio sigue activo y no fuerces el cierre para evitar la advertencia.
- **Actualización a la edición basada en 0.2.0:** lee el aviso sobre el directorio principal separado al principio de esta sección antes de actualizar. Tu perfil de datos anterior no se migra automáticamente.
- **Instalaciones más antiguas.** El nombre del instalador cambió en 0.1.6-win.4. Si ejecutas 0.1.6-win.2 o anterior, haz primero una copia de seguridad de tu perfil antiguo y luego descarga, verifica y ejecuta manualmente el último instalador de DG.

### Qué diferencia a esta adaptación nativa

- **Git Bash.** Los comandos del modelo, los `!commands` y los hooks se ejecutan en `bash.exe` de Git for Windows. Nunca se utiliza `bash.exe` de WSL. Dentro de esa shell, las rutas de Windows tienen la forma `/c/...`.
- **ConPTY.** El terminal integrado utiliza el ConPTY nativo de Windows procedente de upstream, sin pywinpty. Respeta `FREEHAND_TERMINAL_SHELL`, luego un `SHELL` compatible, Git Bash, PowerShell y por último cmd. Este terminal del usuario es independiente de la herramienta Git Bash del agente.
- **ACP.** `freehand acp` funciona en Windows igual que en Linux y macOS: JSON-RPC sobre stdin y stdout. Como las tuberías de Windows no admiten polling, un hilo en segundo plano lee stdin y las escrituras son bloqueantes. Python en Windows no tiene sockets Unix, por lo que el broker que usan los comandos `freehand mcp` del modelo para comunicarse con los servidores MCP de la sesión escucha en un puerto loopback y cada solicitud lleva un secreto de la carpeta de la sesión. Esos servidores se inician ocultos en su propio grupo de procesos y se detienen con `taskkill /T`.
- **Consolas ocultas.** Los procesos en segundo plano (git, bash, hooks, servidores MCP) se inician sin consola para que no parpadeen ventanas. Desde win.2, el lanzador de escritorio tampoco abre ninguna consola.

### Funciones añadidas en la compilación de Windows

| Función | Dónde está | Qué hace |
|---|---|---|
| GitHub | Configuración → **GitHub** | **Herramientas:** muestra si gh y Git for Windows están instalados con sus versiones y ofrece **Instalar con winget…** tras mostrar el comando y pedir confirmación.<br/>**Cuenta:** **Iniciar sesión con GitHub** ejecuta `gh auth login --web --git-protocol https`. Muestra un código de un solo uso con **Copiar código** y abre github.com/login/device. Una vez iniciada la sesión ofrece **Configurar credenciales de Git** (`gh auth setup-git`) y **Cerrar sesión…**.<br/>**MCP:** un interruptor para **Añadir servidor MCP de GitHub** registra `https://api.githubcopilot.com/mcp/`. Su cabecera es `Bearer ${gh:token}`, de modo que Freehand DG solicita el token a gh cada vez y nunca lo almacena. |
| Instalador MCP | Configuración → **Servidores MCP** → **Añadir desde registro / repositorio** | Busca en el MCP Registry oficial o acepta una URL de repositorio de GitHub. Admite npm (`npx`), PyPI (`uvx`), imágenes Docker y servidores remotos (streamable HTTP, SSE). Nada se ejecuta hasta que lo confirmas. |
| Instalador de skills | Configuración → **Skills** → **Instalar…** | Lee un repositorio de GitHub, una carpeta `tree/<branch>/<path>` o un archivo `.zip`. Muestra la lista de skills encontradas, valida su front matter e instala cada una completa en tu carpeta de skills al pulsar **Instalar**. |
| Importar… | Configuración → **Skills** → **Importar…** | Para un único `SKILL.md`. Desde win.3, elegir un `.zip` aquí abre la vista previa de Instalar…. Otros archivos no textuales se rechazan con un mensaje. El nombre procede del front matter o de una versión normalizada (slug) del nombre de archivo. |
| Minimizar a la bandeja al cerrar  |  Configuración → **General** | De forma predeterminada, cerrar oculta la ventana en la bandeja. Pulsa el icono para recuperarla; el menú permite mostrar y salir completamente, guardando borradores y deteniendo el servicio inactivo. |
| Acerca de | **Ayuda → Acerca de Freehand DG** | Una ventana propia con la versión de la compilación, la versión y el commit upstream, el aviso de compilación no oficial, derechos de autor y enlaces al repositorio, la licencia y avisos de terceros. Sigue el tema y el idioma, y se cierra con `Esc` o con el botón de cierre de la barra de título. |
| Actualizaciones | Automáticas; **Ayuda → Buscar actualizaciones…**; Configuración → **General** → **Actualizaciones** | Comprueba en silencio 15 segundos después del inicio y cada hora mientras está abierta (y al reanudar tras suspensión), descarga en segundo plano y muestra **Actualización lista → Reiniciar para actualizar** en la barra lateral; también puede instalarse al salir. **Buscar actualizaciones…** abre la ventana de actualización (comprobando, al día, nueva versión y notas, progreso, reiniciar o error). Dos interruptores, ambos activados por defecto: comprobación automática y descarga automática. |
| Inicio | Configuración → **General** → **Inicio** | Dos interruptores, ambos **desactivados por defecto**: **Iniciar Freehand DG maximizado** e **Iniciar Freehand DG en pantalla completa**. Se aplican en el próximo arranque; la ventana se abre oculta en el color del tema y se muestra ya maximizada o en pantalla completa sin destellos. Son mutuamente excluyentes: activar uno desactiva el otro (si el archivo de configuración tiene ambos activos, prevalece pantalla completa). `F11` sale de pantalla completa. Recuerda la última posición normal y restablece cualquier posición en una pantalla desconectada. |
| Novedades (What's new) | Se abre sola en el primer inicio tras actualizar; **Ayuda → Novedades**; Configuración → **Acerca de** → **Novedades** | Ventana con el mismo estilo que Acerca de y la ventana de actualización (con tema, RTL en hebreo, sin destello, se cierra con `Esc` o barra de título). Lista todas las versiones a la izquierda, la más reciente arriba y seleccionada; para la versión elegida muestra dos secciones: **cambios del FreeHand original** (en la primera versión basada en cada versión upstream) y **cambios de esta compilación de Windows** (añadido, cambiado, corregido). Se ve y funciona igual tanto al abrirse automáticamente tras actualizar como desde los menús. **Mostrar de nuevo en el próximo inicio** está siempre desmarcado al abrir; cerrar de cualquier modo marca las notas como vistas y solo vuelven a aparecer si marcas la casilla. Una instalación nueva no muestra nada. |
| Manual de Freehand DG | **Ayuda → Manual de Freehand DG** (`F1`) o Configuración → **Manual de Freehand DG** → **Abrir manual** | Abre este manual en su propia ventana. Funciona sin conexión: el visor Markdown y los diagramas Mermaid están integrados en la aplicación y no se descarga nada de internet. El índice lateral y los enlaces `#` desplazan la página, los enlaces web se abren en el navegador predeterminado y los colores siguen el tema de la aplicación (sin destello blanco). |
| Hebreo | Configuración → **Apariencia** → **Idioma** → **עברית** | Traduce la interfaz (barra lateral, configuración, paneles, botones y ayudas). Nombres como Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` y `AGENTS.md` permanecen en inglés. Los menús de la app (File, Edit, View, Window, Help), el menú de la bandeja, los diálogos de actualización y recuperación y la ventana **Acerca de Freehand DG** también siguen el idioma y se reconstruyen al instante. Desde 0.1.5-win.2 toda la página fluye de derecha a izquierda, con la barra lateral a la derecha y cambio instantáneo. Código, rutas, terminales y diagramas siguen de izquierda a derecha, y cada mensaje de chat sigue su propio texto. El manual se abre en hebreo (`FREEHAND-MANUAL.he.md`), de derecha a izquierda, recurriendo al inglés si falta. En el selector de modelos y en el chip junto a Enviar, el icono de marca del modelo mantiene un espacio antes del nombre tanto en hebreo como en inglés. |
| Temas | Configuración → **Apariencia** → **Tema** | Además de Sistema, Claro y Oscuro: **CAB Parchment** (un tema cálido color papel) y **Omarchy (Tokyo Night)** (un tema azul oscuro), ambos en los colores de la aplicación ADADP CAB. Aplican estilo a la página, Configuración, menús desplegables, el manual y sus diagramas y Acerca de. |

```mermaid
flowchart TD
    S["Configuración → Servidores MCP →<br/>Añadir desde registro / repositorio"] --> Q["Buscar en MCP Registry<br/>o pegar URL de repositorio GitHub"]
    Q --> C["Elegir un servidor"]
    C --> W["Elegir cómo ejecutarlo:<br/>npx, uvx, docker o remoto"]
    W --> F["Rellenar ajustes; los secretos<br/>van en campos de contraseña"]
    F --> P{"¿Entorno instalado?<br/>Node.js, uv, Docker"}
    P -- "no" --> WI["Instalar con winget…<br/>(tras confirmación)"]
    WI --> RV
    P -- "sí" --> RV["Revisar y añadir…: comando exacto,<br/>origen y dónde se guardan los secretos"]
    RV -- "cancelar" --> S
    RV -- "Añadir y probar" --> ST["Secretos guardados en el Administrador<br/>de credenciales de Windows como Freehand/NAME"]
    ST --> CF["Servidor escrito en config.json;<br/>solo se nombran los secretos"]
    CF --> TT["Prueba: listar las herramientas del servidor"]
```

### Actualización opcional de caché de Anthropic

En Windows, la actualización de caché de pago está desactivada por defecto. En una sesión normal de Anthropic, renovar una caché de prompt durante un comando largo puede generar cargos del proveedor aunque no aparezca ninguna respuesta. El total de la sesión incluye esos costes y los contabiliza por separado. Delivery Guard desactiva siempre esta renovación.

Para activarla, añade `"cache_keepalive_s": 240` dentro del objeto JSON existente de `config.json`. Elige un intervalo mayor que cero y menor que 300 segundos. Usa `0` o `null` para desactivarla. Una sesión guardada puede conservar un intervalo explícito.

Ejemplo de configuración con la actualización de caché desactivada:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Empiece aquí.** Elija **Probar Delivery Guard** para ver simulaciones guiadas y claramente identificadas de código modificado y de un valor esperado modificado en una prueba. Estos ejemplos no crean llamadas al modelo, archivos ni decisiones de entrega. Para una revisión real, seleccione **Revisar mis cambios** y elija un diff textual disponible en Git. Examine el requisito, el texto que se enviará y la ruta antes de enviarlo de forma deliberada. Prepare los cambios previstos antes de revisar un diff del índice.

Después de una revisión finalizada, elija **Ver evidencias** y cree un sello para ese recibo exacto de revisión. Los errores del formulario conservan la revisión seleccionada y los campos introducidos. La aprobación vinculada a la revisión, la aprobación manual sin revisión y las decisiones históricas tienen etiquetas distintas; una comprobación exitosa no equivale a aceptación. Si cambian las evidencias vinculadas, realice una nueva revisión y selle su nuevo recibo. La última comprobación indica una observación, no una supervisión continua. Compruebe el estado actual antes de decidir. La aceptación de un hallazgo concreto no lo resuelve ni aprueba la entrega. El aviso opcional de Commit informa de las últimas evidencias registradas y de una cobertura no verificada, sin ejecutar un nuevo análisis en la confirmación ni bloquear Git.

[Ver demostración de revisión](https://freehand.adadp.com/#demo) (35 segundos) · [Ver ejemplo de facturación](https://freehand.adadp.com/#evidence) (42 segundos)

En el ejemplo de facturación, una revisión cubre `return subtotal + tax`. Alguien elimina `+ tax` antes de que selles la evidencia. Delivery Guard detecta el cambio y desactiva **Registrar aprobación (Record approval)**. Revisa el diff actualizado y sella un nuevo recibo antes de decidir. La respuesta del modelo está guionizada; la comprobación local de evidencias se ejecuta sobre un proyecto Git de prueba.

**Ruta y recibo.** El indicador junto a Enviar (Send) muestra Chat normal (Regular chat), Review protegido (guarded Review), o Probe, Work o Verify locales. La vista previa saliente indica la conexión elegida, el límite de tiempo y el límite de intentos; la cabecera no forma parte del cuerpo de Review. El host vuelve a comprobar todo al enviar. Un comando bloqueado o mal formado deja tu borrador intacto. El recibo separa intentos permitidos, reservados y enviados, la limpieza local, el consumo observado y la aceptación en HOLD. El consumo no disponible se muestra como Unknown. La acción de Git «Review selected diff» abre una vista previa explícita de revisión; añade tu requisito y revisa el texto seleccionado y el lado antes de enviar. Si el diff ha cambiado, actualiza y vuelve a seleccionar. Copiar (Copy) conserva un borrador ocupado. Cambios desde el último punto de control (Changes since last checkpoint) compara con el punto de control del chat, no con el estado de Git; incluye ediciones manuales. Usa «Ver cambios de Git» (View Git changes) para los cambios del repositorio. El nombre visible Freehand DG no cambia la identidad existente del producto ni del perfil.

Haz clic en el escudo **Delivery Guard** junto a **Adjuntar (Attach)**. El panel explica **Probe**, **Review**, **Work** y **Verify**. El escudo se abre en Probe, una comprobación local de capacidades. Elegir `/adadp-delivery-guard` en el menú de barra abre el mismo panel sin enviar. Expande **Parámetros y límites (Parameters and limits)** para ver ambas formas de Probe. **Insertar ejemplo (Insert example)** rellena un cuadro de texto vacío y elegible sin enviar; edita el ejemplo y luego haz clic explícitamente en **Enviar (Send)**. Si el cuadro contiene texto (incluso espacios), un adjunto o está ocupado, usa **Copiar (Copy)**. Abrir o cerrar el panel nunca activa Guard ni modifica tu borrador.

Usa Delivery Guard para revisar un plan, detectar requisitos omitidos o probar y verificar una pequeña edición de texto sin modificar archivos. Viene integrado y está desactivado por defecto. Solo se activa cuando envías explícitamente un comando desde el cuadro de chat. El chat normal no cambia; cada comando cubre un único turno.

**Empieza con Probe.** Pega cualquiera de estas líneas por separado. Comprueba la capacidad local sin realizar llamadas al modelo. La segunda forma funciona incluso cuando los comandos de barra no están disponibles.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Revisión de texto (Review).** Comienza el comando en el primer carácter, separa los parámetros con espacios y escribe tu solicitud en la línea siguiente. El host envía el texto a revisar junto con instrucciones fijas, omitiendo el chat previo, las instrucciones del proyecto y los adjuntos. Usa tu conexión de modelo habitual de Freehand DG. Intenta como máximo una llamada al modelo, sin herramientas, sin agentes hijos, sin alternativas y sin reintentos automáticos. Incluye cualquier requisito o punto de control dentro del texto.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work y Verify en línea.** En un chat nuevo, envía primero Work y luego Verify como un segundo mensaje en el mismo chat. Work sustituye una coincidencia literal en el texto que proporcionas y guarda un candidato privado localmente en el chat. Verify compara el candidato guardado con el texto esperado. El ejemplo de Verify incluye el resumen (digest) correspondiente a este ejemplo; para tu propio texto, copia el digest del candidato desde el recibo de Work. Ninguno de los dos llama al modelo ni abre archivos del proyecto. No pegues secretos en estos ejemplos.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Parámetro | Significado |
|---|---|
| `mode` | `review` para revisar texto, `work` para una sustitución literal, `verify` para comprobar un resultado guardado. |
| `wall` | Límite de tiempo del turno: un entero positivo con sufijo `s` (segundos) o `m` (minutos). |
| `calls`, `tools`, `agents` | Incluye los tres. Usa `1/0/0` para Review y `0/1/0` para Work o Verify. La única operación integrada es la acción local sobre texto, no un permiso para ejecutar herramientas. |
| `order`, `batch` | Obligatorios solo para Work y Verify. Cada nombre empieza por una letra o dígito ASCII y solo usa letras, dígitos, guiones bajos o guiones (hasta 64 caracteres). Usa el mismo order, batch y allocation al verificar un candidato. |
| `allocation` | Obligatoria para Work/Verify y fija para el pedido (order). Tres enteros positivos: milisegundos totales de tiempo de operación, total de operaciones del host y máximo de lotes de Work. `30000:10:5` significa 30 segundos, 10 operaciones y 5 lotes. Work y cada nuevo Verify consumen una operación; reutilizar una verificación exacta ya guardada es gratis. |
| `require`, `tokens` | `require` opcional en Review lista, separadas por comas, las garantías que el host debe aplicar (por ejemplo `timer,calls,tools,agents`). Omite `tokens`: no se admiten límites estrictos de tokens. Una garantía requerida no disponible devuelve HOLD. |

**Paradas y presupuestos.** Estas reglas se aplican a un pedido dentro de un chat, no a todo un proyecto. Tras dos correcciones distintas que fallan la verificación, o con dos lotes sin verificar, se retiene (held) cualquier Work nuevo. Los candidatos existentes aún pueden verificarse mientras el presupuesto lo permita. La dimensión de presupuesto con mayor consumo advierte al **70%** y bloquea nuevo Work al **85%**. Al llegar al límite total de tiempo (**100%**), la acción actual no puede completarse con éxito. Un límite de operaciones agotado bloquea nuevas operaciones con coste; un límite de lotes agotado bloquea lotes nuevos, no un Verify permitido. Siempre puede reutilizarse una verificación exacta guardada. No se admiten Work/Verify compartidos entre chats ni presupuestos globales del proyecto.

**Lectura del recibo.** `FINISHED` indica que el host completó el paso; Verify aún puede informar de una discrepancia, e incluso una coincidencia exacta no equivale a aprobación de publicación. `HOLD` significa que falta un requisito previo o que el host lo rechazó. Revisa la primera línea, elimina adjuntos y usa el mismo order, batch y digest para Verify. Si una skill personal comparte el mismo nombre, ninguna copia se ejecuta; resuelve el conflicto de nombres antes de reintentar. `TIMEOUT` o `CANCELLED`: espera a que finalice la limpieza local antes de enviar otro mensaje; el host no puede confirmar cuándo se detuvo el proveedor. `BUDGET_STOP`: verifica un resultado ya guardado cuando esté permitido en lugar de reintentar un lote bloqueado. `INCOMPLETE` o `ERROR`: revisa el recibo; una reserva interrumpida guardada no se reinicia al reabrir. No repitas trabajo sin cambios ni inicies un pedido nuevo solo para restablecer un límite.

**Evidencia verificable de entrega (opcional, desde 0.1.6-win.4).** Estos comandos locales registran qué se pidió, qué se comprobó y quién decidió. Nunca llaman a un modelo ni acceden a la red, y no se escribe nada hasta que envías un comando. Cada uno produce un recibo del host con una sección **Evidence** que muestra huellas digitales; la aceptación permanece en HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` registra las huellas SHA-256 del requisito, el alcance declarado, las exclusiones y el estado del proyecto (Git HEAD, cambios y archivos seleccionados). Añada `"review":"<run>"` para vincular un recibo de Review completado. El anfitrión completa una observación inicial acotada del espacio de trabajo antes de enviar la solicitud al modelo y registra otra observación al final. El plazo del modelo no se amplía. El sellado requiere observaciones completas y coherentes al inicio, al final y al sellar; los cambios durante la revisión o antes del sellado provocan divergencia, y las observaciones no disponibles, incoherentes o inconclusas producen evidencia incompleta. Se rechaza la aprobación de evidencia vinculada inconclusa, obsoleta, divergente o incompleta. La entrada enviada al modelo, el estado observado del espacio de trabajo y el alcance sellado son distintos; un archivo incluido en un sello no demuestra que el modelo lo haya revisado. Un sello independiente es `CAPTURED`, no una revisión del modelo.
- `evidence=status` compara el sello más reciente (o `{"seal":"<run>"}`) con el estado actual del proyecto y marca la evidencia como **obsoleta (stale)** si cambiaron el commit, el árbol de trabajo o un archivo revisado. Añade `{"requirement":"..."}` para comprobar si un requisito coincide con el sellado.
- `evidence=approve` con `{"decision":"approved"}` o `{"decision":"rejected"}` registra una decisión del operador local separada del resultado del anfitrión. El recibo vincula la hora UTC, el origen de la acción local, el sello exacto, la revisión vinculada (si existe), la huella de la evidencia y los registros de comprobaciones consultivas actuales. La identidad no se autentica de forma independiente; los registros anteriores conservan su atribución original. Las revisiones vinculadas obsoletas, divergentes, incompletas o inconclusas y las últimas comprobaciones consultivas incompletas no pueden aprobarse. Las comprobaciones consultivas nunca ejecutadas son opcionales. La decisión no autoriza fusiones en GitHub.
- Utilice `evidence=acknowledge` con el `seal` exacto, el recibo `check` y el identificador `finding` de `evidence=status`, añadiendo opcionalmente `note`. El acuse supone aceptar ese hallazgo registrado concreto, no su resolución ni la aprobación de la entrega. Una nueva comprobación o sello no lo hereda. El acuse es opcional; las comprobaciones incompletas siguen bloqueando la aprobación.
- `evidence=checkwash` ejecuta las comprobaciones experimentales locales existentes de integridad de pruebas, no el motor nativo de CheckWash. `evidence=checkwashrun` invoca explícitamente CheckWash 0.13.2 incluido en la aplicación; proporcione `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` o seleccione Ejecutar CheckWash en el panel de evidencia. Requiere un sello Git vigente y limpio, los bytes originales exactos de los commits, un intervalo no vacío con relación de ancestro y un almacén de objetos normal y compatible de Git for Windows. Ambos identificadores de commit deben estar completos y en minúsculas. La copia local desechable excluye el contenido ignorado y no rastreado, emplea un entorno saneado y una ruta fija de Git y nunca sube los hallazgos. Se aplican un plazo compartido de 30 segundos, un límite de 6.000 objetos/rutas, límites de 32 MiB para objetos/paquetes, un límite de salida de 256 KiB y un límite de 200 hallazgos. Los almacenes parciales (shallow), alternativos (alternate) o promisor, los árboles de trabajo vinculados, los puntos de reanálisis, los submódulos, los filtros o codificaciones no verificados, las entradas ilegibles y los intervalos no compatibles o vacíos se rechazan o se marcan explícitamente como incompletos/no aplicables. Un resultado admitido pero incompleto bloquea la aprobación hasta una nueva ejecución completa. Un resultado satisfactorio del motor nativo puede incluir hallazgos consultivos; el silencio no demuestra la corrección ni que se haya examinado el objetivo.
- `evidence=offscript` importa un registro proporcionado por el operador y vinculado al sello exacto. Se sigue admitiendo el formato anterior `commit` y `result` (`PASS` o `FAIL`). El `record` ampliado contiene `base`, `head`, `exit_code`, `contract_sha256` opcional y `adapter` (schema_version, gate, version, verdict y findings). Las huellas reales del registro y del adaptador se distinguen de los hashes externos declarados. El adaptador de código fuente independiente de la tarea `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` emite el protocolo OffScript v1 (allow/0, flag/1, error/2); no se admiten contratos de tarea. El resultado del control no constituye aprobación; la procedencia del registro importado la proporciona el operador y no se verifica independientemente. No se incluye ningún corpus ciego ni sistema de puntuación.
- El panel de evidencia ofrece las mismas acciones locales, incluidas las de CheckWash nativo y acuse de hallazgos. Abrir el panel, mantener una conversación normal, reproducirla o importar evidencia nunca inicia el motor. Una comprobación en curso puede cancelarse sin interrumpir el trabajo no relacionado de la conversación.
- `evidence=export` escribe un **informe local listo para PR** (Markdown), vinculado al commit sellado, en la carpeta `delivery-guard-evidence/` del chat. Añade `{"preview": true}` para inspeccionarlo sin escribir nada. Guardar requiere `"expected_digest"`, el SHA-256 del informe previsualizado; si la evidencia cambió después de la vista previa, el guardado se rechaza sin escribir nada y exige una nueva vista previa, de modo que el archivo guardado coincide exactamente con lo revisado. Añade `{"pull_request":12}` para etiquetarlo para un pull request; sin ello, escribe un archivo local vinculado al commit. Los tokens, secretos y rutas absolutas locales se eliminan, pero la redacción es de mejor esfuerzo: revisa la vista previa antes de compartirla. Nunca se sube ni se escribe nada en GitHub.

**Panel de Evidencia de entrega (Delivery evidence).** Ábrelo desde **Evidence** en la cabecera del chat o mediante **View evidence** en un recibo de Delivery Guard. Se muestra junto al chat visible, en los veinte idiomas y en los cuatro temas. Muestra si la evidencia está vigente, obsoleta o incompleta, el resultado del host (Captured o el resultado de la revisión vinculada) separado de tu decisión (Pendiente, Aprobada o Rechazada) y las entradas selladas con sus huellas y alcance bajo **Fingerprints & scope details**. **Advisory checks** (etiquetado **Not approval**) permite ejecutar la comprobación de integridad de pruebas y adjuntar un registro de OffScript. **Check current state**, **New seal...**, **Record approval...**, **Reject...** y **Export...** realizan las mismas acciones locales que los comandos escritos; **Export...** muestra la vista previa del informe local listo para PR antes de guardar o copiar. La aprobación y el rechazo solo se registran cuando confirmas. **View evidence** en un recibo abre el sello de ese recibo; en un recibo de revisión abre el sello más reciente vinculado a esa revisión. Las solicitudes y confirmaciones del panel quedan vinculadas a su chat y al sello o revisión seleccionados, de modo que cambiar nunca muestra ni modifica la evidencia de otro chat o selección. En un recibo de revisión sin sello, **View evidence** muestra **No seal for this review** y preselecciona esa revisión en el formulario de sellado en lugar de mostrar un sello posterior no relacionado. Antes del primer sello, el panel lista los recibos de revisión disponibles para vincular.

La evidencia permanece en el chat donde se selló. Una huella digital demuestra que el contenido no cambió; no constituye una aprobación.

### Versiones e historial de lanzamientos

Una versión se nombra `<upstream version>-win.<n>` y se etiqueta `v<version>`. Por ejemplo, `0.1.3-win.3` es la tercera compilación para Windows basada en FreeHand v0.1.3.

| Versión | Fecha | Novedades |
|---|---|---|
| 0.1.3-win.1 | 9 dic. 2026 | Primera compilación nativa de FreeHand v0.1.3 para Windows, con actualizaciones desde este repositorio |
| 0.1.3-win.2 | 9 dic. 2026 | Minimizar a la bandeja, Acerca de Freehand DG, Configuración → GitHub, instalador MCP e instalador de skills. Correcciones: destello de ventana cmd al iniciar, grupos de modelos duplicados, desplegables ilegibles, eliminación de skills |
| 0.1.3-win.3 | 9 dic. 2026 | Importar… dirige `.zip` al instalador de skills y rechaza archivos binarios. CI prueba la página de Skills |
| 0.1.3-win.4 | 9 dic. 2026 | **Ayuda → Manual de Freehand DG** (`F1`) y Configuración → **Manual de Freehand DG**: este manual en un visor sin conexión con diagramas. Hebreo (עברית) en Configuración → Apariencia → Idioma |
| 0.1.4-win.1 | 9 dic. 2026 | Basada en FreeHand v0.1.4: corrección de seguridad de cookie de token, matemáticas y vista previa de imágenes, deshacer conservando tus ediciones. Parche de Windows adaptado a los workers MCP de la CLI integrada; `freehand acp` aún no disponible |
| 0.1.4-win.2 | 9 dic. 2026 | `freehand acp` (sesiones ACP) funciona en Windows. El hebreo cubre menús, bandeja, diálogos y Acerca de, además de 138 cadenas de la interfaz y un manual en hebreo (RTL en el visor) |
| 0.1.4-win.3 | 9 dic. 2026 | ACP: correcciones del tiempo de espera de escritura bloqueante y de pruebas de procesos, rutas y bloqueos en Windows; ambas suites ACP de upstream son obligatorias en CI de Windows. |
| 0.1.5-win.1 | 10 dic. 2026 | Basada en FreeHand v0.1.5: compactación de contexto de respaldo, protección contra secuencias de escape y mejor copia con ratón en terminal, `~/.freehand` privado y correcciones de MCP y deshacer. Parche de Windows adaptado; la comprobación de permisos del directorio principal ya no falla en Windows; aviso de compactación en hebreo |
| 0.1.5-win.2 | 11 dic. 2026 | Versión centrada en la interfaz: el manual se abre oscuro sin destello blanco, hebreo en cada cadena, diseño RTL en hebreo, temas CAB Parchment y Omarchy (Tokyo Night), y una ventana Acerca de con estilo |
| 0.1.5-win.3 | 11 dic. 2026 | Actualizaciones silenciosas (comprobación, descarga en segundo plano, Reiniciar para actualizar, instalación al salir) con dos interruptores en Configuración y una ventana de actualización que sustituye los cuadros de mensaje de Windows. Espacio tras el icono en el selector de modelos en hebreo; ventana Acerca de más ancha sin botón Cerrar |
| 0.1.5-win.4 | 11 dic. 2026 | **Configuración → General → Inicio** (maximizado, pantalla completa) y mejor memoria de posición de ventana; ventana **Novedades** tras actualizar y desde **Ayuda → Novedades** con cambios del FreeHand original y de esta compilación; manual actualizado |
| 0.1.5-win.5 | 12 dic. 2026 | Comprobación horaria de actualizaciones mientras está abierta (antes cada 4 horas) y tras suspensión. Cambios internos: preparación de código fuente con overlay, comprobaciones de identidad del código fuente, herramientas de compilación fijadas y publicación mediante borrador. Sin cambios en el comportamiento de la aplicación |
| 0.1.5-win.6 | 12 dic. 2026 | Endurecimiento de seguridad: los servidores MCP remotos no reciben credenciales en otra dirección ni por HTTP sin cifrar, añadir un servidor MCP instala exactamente lo confirmado, importación más estricta de skills, secretos de Windows solo en el Administrador de credenciales, validación estricta de metadatos de actualización y avisos claros de instalador sin firmar. Sin funciones nuevas |
| 0.1.5-win.7 | 15 dic. 2026 | Repositorio trasladado a **adadp/freehand-windows** (enlaces, Acerca de y URL de actualizaciones puestos al día; las copias instaladas siguen actualizándose). **Novedades** tras actualizar ahora coincide con la ventana completa de **Ayuda → Novedades** con todas las versiones a la izquierda. Barras de desplazamiento finas uniformes en toda la app |
| 0.1.5-win.8 | 15 dic. 2026 | Barras de desplazamiento finas sin flechas en toda la app. En **Novedades**, la barra del panel de detalles queda pegada al borde de la ventana y la lista de versiones tiene más margen interior. Los temas de alto contraste de Windows conservan las barras del sistema. |
| 0.1.6-win.1 | 20 dic. 2026 | Basada en FreeHand v0.1.6. Añade Delivery Guard 0.3.0, menús contextuales de Windows y actualización opcional de caché de Anthropic. Corrige acciones de carpeta en Windows y el descubrimiento de chats nombrados o fijados. |
| 0.1.6-win.2 | 22 dic. 2026 | Identidad visual de Freehand DG, icono Ribbon, vista previa de Delivery Guard y revisión de diff Git seleccionado, mejor selección de archivos y Changes de puntos de control, borradores de chat con nombre e instalación opcional de Git for Windows. |
| 0.1.6-win.3 | 24 dic. 2026 | Arte de Freehand DG Ribbon en las páginas de bienvenida, finalización y cabeceras del instalador, y en Setup y el desinstalador. Delivery Guard Review acepta un inicio de sesión de ChatGPT renovable guardado en la vista previa sin conexión y renueva un token caducado al pulsar Enviar explícitamente. La revisión conserva la conexión y la cuenta de la vista previa; cerrar sesión o cambiar de conexión antes de Enviar la detiene en lugar de usar otras credenciales. El ID de instalación, las carpetas, los accesos directos y el nombre del archivo Setup no cambian. |
| 0.1.6-win.4 | 24 dic. 2026 | La página de bienvenida muestra el lema en dos líneas «Give your AI agents a free hand.» / «Keep the final say.» (con su equivalente en hebreo). El archivo del instalador se llama `Freehand-DG-Windows-<version>-x64-Setup.exe`; el actualizador sigue aceptando el nombre anterior. Delivery Guard añade comandos locales opcionales de evidencia: huellas SHA-256 de recibos, separación entre resultado del host y decisión humana, marcas de evidencia obsoleta, informe local listo para PR con vista previa, comprobaciones locales de integridad de pruebas (experimental) y registros opcionales de OffScript suministrados por el operador. Un sello puede vincularse a un recibo de revisión de Delivery Guard; de lo contrario es una instantánea (`CAPTURED`). La evidencia incompleta funciona en modo fail closed. Un panel contraíble de Delivery evidence muestra la evidencia junto al chat. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 dic. 2026 | Basada en Microsoft FreeHand v0.2.0 Preview con ConPTY nativo. DG usa su perfil independiente `.freehand-dg`. Los chats anteriores permanecen intactos sin importación automática. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 dic. 2026 | La interfaz, los manuales y las novedades están disponibles en nueve idiomas. Las instalaciones nuevas usan por defecto una carpeta propia de DG. El instalador comprueba si hay procesos de DG en ejecución. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Seguridad de Undo, 13 idiomas, instalador firmado digitalmente y registro de aceptación independiente. |
| 0.2.2-win.1 | 2026-12-30 | Migración a Microsoft v0.2.2, 18 idiomas y almacenamiento limitado de puntos de restauración; se mantienen las protecciones DG. |
| 0.2.2-win.2 | 2026-12-31 | Vinculación de revisiones de Delivery Guard y atribución de decisiones locales, acuse de hallazgos, evidencia opcional de CheckWash y OffScript, corrección de las notas del actualizador. |
| 0.2.2-win.3 | 2026-12-31 | Los recibos más claros de Delivery Guard separan el resultado, la procedencia exacta de la decisión local y la disponibilidad actual de la aprobación. Los detalles técnicos siguen disponibles y las lecturas pasivas de estado se auditan sin saturar la conversación. |
| 0.2.2-win.4 | 2027-01-01 | Se añaden árabe e hindi: la interfaz de escritorio, los manuales, el historial de versiones, la accesibilidad y el diseño de bienvenida abarcan 20 idiomas. Se rediseña Probar Delivery Guard con tarjetas de ejemplos reconocibles, mejor espaciado, foco de teclado y estilos adaptados al tema. Los comandos nativos no disponibles durante un diálogo modal se desactivan y se restauran al cerrarlo. |

### Dónde se guardan los datos y secretos

| Ubicación | Contenido |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (o `%FREEHAND_HOME%`) | Sesiones, `config.json` (ajustes y servidores MCP), `auth.json` (inicios de sesión de modelos y claves), `skills\`, `AGENTS.md`, instantáneas |
| Administrador de credenciales de Windows, `Freehand/<NAME>` | Secretos guardados por el instalador MCP. `config.json` solo almacena `${secret:NAME}` |
| Almacén propio de gh | Token de GitHub. Freehand DG lo solicita mediante `gh auth token` cuando lo necesita |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Preferencias de escritorio: posición de ventana, atajos de teclado, `minimizeToTray` |

### Limitaciones conocidas

- La shell del modelo es Git Bash, por lo que las rutas tienen el formato `/c/...`.
- Los servidores MCP persistentes se reinician en cada llamada.
- ACP en Windows escribe en el cliente de forma bloqueante, por lo que un cliente que deja de leer puede bloquearlo; en Linux y macOS se detecta y finaliza.
- En terminales compatibles con imágenes del portapapeles, Ctrl+V puede adjuntar una imagen cuando no se pega texto. Los terminales de color verdadero usan los colores compatibles.
- El instalador MCP ejecuta código del servidor, así que añade únicamente servidores en los que confíes. Solo admite paquetes stdio y servidores remotos, y un comando deducido de un repositorio puede requerir ajustes.
- Las instalaciones con winget pueden solicitar permisos de Windows, y puede ser necesario reiniciar Freehand DG para detectar la herramienta recién instalada.
- Consulta las notas de la versión en GitHub para conocer el estado de firma digital de tu compilación.
- Los cuadros de diálogo de recuperación del sistema están traducidos pero se muestran de izquierda a derecha (las actualizaciones tienen su propia ventana). Las fechas utilizan el formato en inglés y el modelo responde en el idioma en que escriba.

---


**Confianza en la distribución:** consulta el estado de firma del instalador en las notas de la versión en GitHub; no asumas que está firmado. Las comprobaciones SHA-256 y SHA-512 verifican la integridad frente a los metadatos de lanzamiento de confianza, no la identidad independiente del editor. Las credenciales de Windows utilizan el Administrador de credenciales; el almacenamiento en texto plano es solo para pruebas explícitas. Las conexiones MCP remotas con credenciales requieren HTTPS, salvo en loopback local.

## 3. Flujos de trabajo recomendados

### 3.1 Trabajar en un repositorio de GitHub

1. Inicia sesión una vez: Configuración → **GitHub** → **Iniciar sesión con GitHub**. Introduce el código mostrado y elige **Configurar credenciales de Git**.
2. Clona un repositorio en tu terminal, por ejemplo `git clone https://github.com/<owner>/<repo>`.
3. En la aplicación, elige **Archivo → Abrir carpeta…** (`Ctrl+O`) y selecciona el repositorio clonado. Responde a la pregunta de confianza.
4. Inicia un **Nuevo chat** en ese proyecto y describe la tarea. Revisa el resultado en **Changes**.
5. Usa **Acciones de Git…** en el resumen del espacio de trabajo para hacer commit y push, o **Commit, push & PR** para abrir un pull request con `gh`.

```mermaid
flowchart LR
    A["Configuración → GitHub:<br/>iniciar sesión, configurar credenciales Git"] --> B["git clone"]
    B --> C["Archivo → Abrir carpeta…"]
    C --> D["Nuevo chat:<br/>describe la tarea"]
    D --> E["Revisar Changes"]
    E --> F["Acciones de Git…:<br/>Commit, push & PR"]
```

### 3.2 Añadir un servidor MCP desde el registro

1. Abre Configuración → **Servidores MCP** y desplázate hasta **Añadir desde registro / repositorio**.
2. Escribe un nombre o pega una URL de repositorio de GitHub, haz clic en **Buscar** y pulsa **Elegir** en el resultado adecuado.
3. Elige cómo ejecutarlo en **Ejecutar con (Run with)** y rellena los ajustes indicados.
4. Haz clic en **Revisar y añadir…**. Comprueba el comando exacto y el origen, y pulsa **Añadir y probar**.
5. En un chat nuevo, pide al modelo que use el servidor; él mismo listará sus herramientas.

### 3.3 Instalar y usar una skill

1. Abre Configuración → **Skills** → **Instalar…**.
2. Haz clic en **Elegir .zip…** para seleccionar un archivo `.zip` de skill, o pega una URL de GitHub y haz clic en **Leer (Read)**.
3. En la vista previa, marca las skills que quieras y haz clic en **Instalar**. Si eliges un `.zip` desde **Importar…**, se abre la misma vista previa.
4. En un chat, escribe `/android-kotlin` para pedir al modelo que use la skill, o simplemente describe una tarea de Android y el modelo leerá una skill adecuada por su cuenta.
5. Para eliminar una skill más adelante, haz clic en **Eliminar…** junto a ella. Al confirmar, se borra toda su carpeta.

```mermaid
flowchart TD
    A["Configuración → Skills"] --> B{"Origen"}
    B -- "zip" --> C["Instalar… → Elegir .zip…"]
    B -- "GitHub URL" --> D["Instalar… → pegar URL → Leer"]
    C --> E["Vista previa: marcar skills"]
    D --> E
    E --> F["Instalar"]
    F --> G["Chat: /android-kotlin<br/>o describir la tarea"]
```

### 3.4 Bucle de revisión y corrección

Freehand DG no pide permiso antes de ejecutar comandos. Mantienes el control revisando el diff y deshaciendo los turnos que salgan mal.

1. Pide un cambio, por ejemplo «Añade pruebas para el analizador».
2. Cuando termine el turno, abre **Changes** (el chip en la cabecera) para ver qué cambió.
3. En un archivo, elige **Comentar / comentario** y describe qué debe cambiar. Tu comentario pasa al borrador; añade más si hace falta y envíalo.
4. Si el turno salió mal, haz clic en **Deshacer estos (Undo these)** o **Revertir este archivo… (Revert this file…)**.
5. Repite hasta que el diff sea correcto y luego haz commit.

### 3.5 Mantenerse actualizado

1. No necesitas hacer nada: la aplicación comprueba actualizaciones en silencio 15 segundos tras el inicio y cada hora mientras está abierta, y descarga las versiones nuevas en segundo plano (ambos interruptores están en Configuración → **General** → **Actualizaciones**). Usa **Ayuda → Buscar actualizaciones…** para comprobar al instante.
2. Cuando termina una descarga, aparece **Actualización lista** sobre el pie de la barra lateral. Haz clic en **Reiniciar para actualizar**, o sal de Freehand DG cuando termines de trabajar: se instala cuando el servicio en segundo plano puede detenerse con seguridad. Guarda primero tus borradores y tu trabajo. Si la descarga automática está desactivada, el aviso muestra **Actualización disponible** con **Descargar**.
3. Tras una actualización, **Novedades (What's new)** se abre una vez con todas las versiones listadas y la más reciente seleccionada. Puedes volver a abrirlo en cualquier momento desde **Ayuda → Novedades**.
4. Comprueba qué versión tienes en **Ayuda → Acerca de Freehand DG**.

---

## 4. Solución de problemas

| Problema | Qué probar |
|---|---|
| SmartScreen muestra una advertencia sobre el instalador | Comprueba el estado de firma de la versión y el SHA-256. Detente si no coinciden o si tu organización bloquea el instalador. |
| «Git for Windows' bash.exe was not installed» | Instala Git for Windows o define `FREEHAND_BASH` con la ruta completa a su `bash.exe` |
| Una herramienta recién instalada con winget no se encuentra | Reinicia Freehand DG para que recoja el PATH actualizado |
| Un servidor MCP añadido no responde | Comprueba sus ajustes en el paso de prueba y verifica que Node.js, uv o Docker estén instalados. Elimina el servidor en Configuración → **Servidores MCP** y vuelve a añadirlo |
| El servidor MCP de GitHub no se activa | Inicia sesión primero en Configuración → **GitHub**. Si otro servidor ya se llama `github`, elimínalo |
| Freehand DG se abre maximizado o en pantalla completa y no lo deseas | Desactiva las opciones en Configuración → **General** → **Inicio**. `F11` sale de pantalla completa y restaurar desde maximizado recupera tu tamaño normal anterior |
| La ventana Novedades vuelve a abrirse, o quieres verla de nuevo | Aparece una vez tras actualizar, o de nuevo si dejaste marcada la casilla **Mostrar de nuevo en el próximo inicio** al cerrarla. Ábrela siempre desde **Ayuda → Novedades** |
| La ventana desapareció al cerrarla | Se minimizó a la bandeja (activado por defecto). Haz clic en el icono de la bandeja o desactiva Configuración → **General** → **Minimizar a la bandeja al cerrar** |
| El modelo editó archivos equivocados | Usa **Deshacer estos (Undo these)**, **Revertir este archivo… (Revert this file…)** o retrocede hasta antes de uno de tus mensajes |

---

*Compilación comunitaria para Windows mantenida por ADADP AI. No afiliada a Microsoft.*

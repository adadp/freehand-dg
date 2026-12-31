# Registro de cambios

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Cambios en la compilación no oficial para Windows. Los cambios propios del proyecto upstream figuran en el [registro de cambios de FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Las versiones siguen el formato `<upstream>-win.<n>` (consulta el README).

## [0.2.2-win.4] - 2027-01-01

- Se añaden árabe e hindi: la interfaz de escritorio, los manuales, el historial de versiones, la accesibilidad y el diseño de bienvenida abarcan 20 idiomas.
- Se rediseña Probar Delivery Guard con tarjetas de ejemplos reconocibles, mejor espaciado, foco de teclado y estilos adaptados al tema. Los comandos nativos no disponibles durante un diálogo modal se desactivan y se restauran al cerrarlo.
- Acerca de identifica Freehand DG como una edición independiente para Windows mantenida por ADADP AI LTD, conservando la atribución a Microsoft y la indicación de no afiliación.

## [0.2.2-win.3] - 2026-12-31

- Los recibos más claros de Delivery Guard separan el resultado, la procedencia exacta de la decisión local y la disponibilidad actual de la aprobación. Los detalles técnicos siguen disponibles y las lecturas pasivas de estado se auditan sin saturar la conversación.
- Conserva la revisión exacta seleccionada y los campos del formulario después de un error. Las evidencias se actualizan al volver a la ventana y ante cambios detectados, muestran cuándo se comprobaron por última vez y desactivan la aprobación cuando se desconoce su vigencia. Las protecciones existentes de rechazo de aprobaciones vinculadas y de restauración no cambian.
- Git y Evidence comparten un único espacio lateral visible. Revisar mis cambios abre la ruta existente de revisión explícita de diffs. Un aviso no bloqueante de Commit presenta hechos registrados y cobertura sin verificar; no realiza un nuevo análisis en la confirmación, no demuestra la cobertura de cada fragmento del diff ni aplica una política de entrega.
- Añade simulaciones guiadas opcionales y claramente identificadas de código modificado y expectativas de prueba modificadas, sin llamadas al modelo, cambios del proyecto ni decisiones guardadas. Se mantienen los dieciocho idiomas, los cuatro temas y los comandos locales de evidencias existentes.
- Deshacer y Rebobinar con restauración de archivos rechazan ahora toda la operación cuando es necesario restaurar una eliminación registrada previamente, pero un archivo de reemplazo está excluido por las reglas actuales de instantáneas. El reemplazo, los demás archivos, la conversación y el historial de puntos de control permanecen intactos; apartar el obstáculo permite la recuperación.

## [0.2.2-win.2] - 2026-12-31

- La aprobación vinculada a una revisión espera ahora la captura inicial acotada del espacio de trabajo y requiere observaciones completas y coherentes al inicio, al final y al sellar. La entrada del modelo, el espacio de trabajo observado y el alcance sellado siguen siendo distintos; si falta evidencia o esta ha cambiado, se rechaza la aprobación.
- Las decisiones locales vinculan el sello exacto, la revisión, la huella de la evidencia, la hora UTC, el origen de la acción local y los registros consultivos. La identidad del operador no se autentica de forma independiente. Acusar recibo de un hallazgo no equivale a resolverlo ni aprobarlo.
- Añade CheckWash 0.13.2 nativo opcional para un intervalo Git limpio y confirmado seleccionado explícitamente, así como un adaptador e importación de OffScript independientes de la tarea. Los resultados siguen siendo consultivos y locales; las comprobaciones incompletas bloquean la aprobación, y el silencio no demuestra que se haya examinado el objetivo.
- El actualizador de Windows asocia las notas de versión con la versión de destino real, muestra el contenido completo en el idioma correspondiente y los detalles comunes como texto legible e inerte, y distingue claramente entre la versión instalada y la descargada. Se mantienen las medidas de protección de firma, Deshacer y coexistencia.

## [0.2.2-win.1] - 2026-12-30

- Rebase sobre Microsoft FreeHand 0.2.2 Preview, con resultados de herramientas guardados, mejoras de conexiones, inicio de sesión y terminal, y correcciones de seguridad de origen. Se conservan el perfil e identidad independientes de DG y el comportamiento opcional de Delivery Guard.
- Añade chino tradicional, indonesio, turco, ucraniano y vietnamita. La interfaz, los controles nativos de Windows, los manuales, el historial de versiones, la accesibilidad y los letreros manuscritos de bienvenida admiten dieciocho idiomas, incluidos hebreo y neerlandés.
- Las instantáneas omiten descargas parciales comunes y archivos individuales superiores a 10 MiB. El presupuesto de contenido modificado es de 100 MiB por turno; poco espacio en disco puede impedir un punto de restauración. Historial limitado a 100 puntos por sesión y caducidad tras 30 días sin un nuevo límite registrado.
- DG conserva la admisión mediante identificadores de archivo verificados, la protección de rutas ignoradas y contra su divulgación, las comprobaciones históricas y la restauración desde contenido preparado. Un punto descartado o caducado no es un punto consumido correctamente; una cobertura insuficiente exige rechazar la restauración antes de modificar archivos o historial de conversación.
- Retroceder solo la conversación no espera al escaneo de archivos. Salir por completo guarda borradores y detiene un servicio inactivo; las tareas o terminales activos lo impiden. Se conservan la bandeja nativa de DG, el actualizador y la identidad de instalación independiente.
- La integridad de aprobación de Delivery Guard, la vinculación de revisiones, la fiabilidad al primer intento, el reconocimiento de avisos y las integraciones experimentales siguen siendo líneas de trabajo independientes; esta versión no afirma resolverlas.

## [0.2.1-win.1] - 2026-12-30

- Basado en Microsoft FreeHand 0.2.1 Preview. Freehand DG conserva su carpeta de datos independiente en Windows, los menús nativos, el canal de actualización, nueve idiomas y los límites existentes de Delivery Guard.
- Añade coreano, portugués de Brasil, polaco y neerlandés a los nueve idiomas existentes. La interfaz, los menús y diálogos nativos de Windows, las etiquetas de accesibilidad, los manuales, el historial de versiones y los lemas de bienvenida manuscritos admiten ahora trece idiomas. El selector siempre muestra el nombre de cada idioma en su propia lengua seguido del nombre en inglés.
- Deshacer y retroceder con restauración de archivos protegen los archivos ignorados preexistentes cuando cambian las reglas de Git o la rama. La vista de cambios predeterminada no expone su contenido. Los puntos de control históricos sin pruebas suficientes conservan los archivos ambiguos o rechazan la restauración; si falta el final registrado del turno, se rechaza. Haz una copia de seguridad y revisa los cambios propuestos antes de restaurar.
- Si faltan puntos de control necesarios o contenido guardado, la restauración de archivos se rechaza antes de modificar archivos o el historial del chat. Los puntos de control pueden depender de objetos Git del proyecto que podrían desaparecer al limpiar el repositorio; no sustituyen a una copia de seguridad.
- Una captura del espacio de trabajo que detecta un estado Git o inventario incoherente permanece sin verificar. Las pruebas de revisión incompletas, obsoletas o divergentes siguen sin poder aprobarse. Esta versión de seguridad no promete mejores tasas de aprobación al primer intento ni una identidad del operador autenticada de forma independiente.
- La espera de un punto de control en Windows está limitada a diez segundos. Los puntos de control completados y consumidos legítimamente en una restauración exitosa ya no impiden una acción de deshacer válida posterior. Si no se puede finalizar el historial de restauración, se rechaza cualquier restauración de archivos posterior; es posible que los archivos o el historial de conversación ya hayan cambiado. Revisa el espacio de trabajo y el historial antes de volver a deshacer; no repitas la restauración.
- Normalmente, un push apunta al nombre de la rama actual en el remoto seleccionado, aunque la rama siga otra con un nombre diferente. Se respetan las configuraciones explícitas upstream o tracking. Las confirmaciones de push y pull request muestran el destino exacto, y Pull muestra la rama seguida.

## [0.2.0-win.2] - 2026-12-28

- Se añaden francés, alemán, italiano, japonés, ruso y español, junto al inglés, hebreo y chino simplificado. Elige el idioma en Configuración → Apariencia. El hebreo conserva la disposición de derecha a izquierda; los demás idiomas se muestran de izquierda a derecha. El selector muestra siempre el nombre de cada idioma en su propia lengua seguido del nombre en inglés, independientemente del idioma activo.
- Se localizan la interfaz, los menús de Windows, la bandeja del sistema, los cuadros de diálogo, el actualizador y los mensajes de Delivery Guard en los nueve idiomas, incluidos los mensajes dinámicos con cantidades y nombres de archivos. Los comandos literales, datos del proyecto, identificadores y huellas de las evidencias no cambian; elegir un idioma no cambia el modelo seleccionado ni autoriza ningún trabajo.
- El lema de bienvenida utiliza ilustraciones SVG manuscritas o caligráficas apropiadas para cada sistema de escritura, con el texto del sitio web, en los nueve idiomas y los cuatro temas. Las ilustraciones se incluyen localmente y no requieren instalar fuentes ni solicitarlas a través de la red.
- Incluye manuales completos localizados y el historial de versiones de Novedades en los nueve idiomas. Ayuda → Manual de Freehand DG (F1) abre la guía del idioma seleccionado; si falta, la aplicación indica explícitamente que muestra la versión inglesa. Los registros de cambios Markdown localizados complementan el registro de referencia en inglés.
- Sigue basado en Microsoft FreeHand v0.2.0 Preview. Git for Windows es obligatorio; la carpeta de datos independiente de Freehand DG (%USERPROFILE%\.freehand-dg), la identidad de la aplicación, el actualizador de producción y las políticas de Delivery Guard 0.3.0 permanecen sin cambios. Delivery Guard es opcional y está desactivado de forma predeterminada. El instalador seguirá sin firmar hasta que Azure Artifact Signing esté validado y operativo.
- Las instalaciones nuevas por usuario usan %LOCALAPPDATA%\Programs\freehand-dg, separado de Microsoft FreeHand. Setup conserva las rutas de actualización DG dedicadas válidas, rechaza destinos ocupados o mixtos y procesos DG activos, y puede reemplazar el registro huérfano verificado de win.1 sin borrar perfiles de datos.
- La F de la cinta con escudo se amplía para igualar la altura de la F original de FreeHand en la barra lateral, la bienvenida y la animación de inicio, conservando la transición suave.
- Refuerza la atribución a ADADP AI LTD por sus aportaciones originales a Delivery Guard, las mejoras de Windows, la localización y la documentación. Las distribuciones de código fuente e instaladas conservan los avisos MIT de Microsoft y ADADP; el crédito visible recomendado es voluntario. Los términos de la licencia MIT y los derechos de terceros no cambian.

## [0.2.0-win.1] - 2026-12-27

Basado en [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Importante para las actualizaciones: Freehand DG 0.2.0-win.1 utiliza `%USERPROFILE%\.freehand-dg`, separado de `%USERPROFILE%\.freehand` de Microsoft FreeHand. Al actualizar desde versiones anteriores de DG se inicia un perfil de datos nuevo, salvo que la nueva carpeta ya exista. Las conversaciones anteriores, los borradores, las habilidades, los ajustes y los datos de inicio de sesión no se mueven ni se eliminan. Solo se trasladan el idioma y el tema de escritorio guardados cuando la carpeta DG predeterminada aún no existe; los ajustes existentes en la nueva carpeta y los perfiles definidos mediante anulación explícita no se sobrescriben. Una lista de conversaciones vacía no significa que se hayan perdido datos. Conserva tu carpeta anterior y tu copia de seguridad. Una variable `FREEHAND_HOME` explícita anula la ubicación predeterminada; no hagas que ambas ediciones apunten a la misma carpeta de datos. Antes de actualizar, exporta por separado las conversaciones en HTML y los informes de evidencias sellados como referencia, y haz una copia de seguridad del perfil anterior. No hay importación automática. Consulta el manual para ver las indicaciones de reversión segura.
- Rebasado sobre Microsoft FreeHand v0.2.0 Preview. Mantiene la identidad de escritorio independiente de DG, el actualizador, la interfaz en inglés/hebreo y los cuatro temas. Git for Windows sigue siendo obligatorio; el terminal utiliza el ConPTY nativo de upstream en lugar de pywinpty.
- Delivery Guard 0.3.0 sigue siendo opcional y está desactivado por defecto, con Review acotado, Work/Verify deterministas en línea y evidencias locales. Persistent reasoning no es compatible con Review acotado. La renovación de pago de la caché de Anthropic sigue desactivada por defecto y queda excluida de Delivery Guard.
- Concilia la detección de conversaciones en Windows, las vistas Changes y Undo del espacio de trabajo, Git, los archivos adjuntos, la preparación de la pantalla de bienvenida, la localización, los auxiliares de escritorio y los cambios de seguridad de upstream. Corrige dos aserciones siempre verdaderas en las pruebas de evidencias. La ilustración de bienvenida en hebreo utiliza Gveret Levin con AI en orden de izquierda a derecha.
- Sin firmar hasta que Azure Artifact Signing esté validado y operativo. OffScript sigue siendo un piloto independiente; una localización más amplia constituye una línea de trabajo separada.

## [0.1.6-win.4] - 2026-12-24

Basado en Microsoft FreeHand v0.1.6.

- La página de bienvenida de una nueva conversación muestra el lema en dos líneas «Give your AI agents a free hand.» / «Keep the final say.» en la rotulación degradada existente. En hebreo muestra «תנו לסוכני ה־AI שלכם יד חופשית.» / «המילה האחרונה היא שלכם.», y cambiar de idioma cambia la rotulación.
- El archivo de instalación de Windows ahora se llama `Freehand-DG-Windows-<version>-x64-Setup.exe`, con su correspondiente `.blockmap`. El actualizador de 0.1.6-win.3 acepta tanto este nombre como el anterior `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Actualización a 0.1.6-win.4: 0.1.6-win.3 se actualiza automáticamente a 0.1.6-win.4. Las versiones 0.1.6-win.2 y anteriores no pueden actualizarse automáticamente tras el cambio de nombre del archivo Setup: ejecuta manualmente `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` (la actualización in situ conserva la carpeta de instalación y los ajustes existentes) o actualiza primero a 0.1.6-win.3 y deja después que se actualice automáticamente. La compilación de Windows prueba ambas actualizaciones manuales in situ, de 0.1.6-win.3 a 0.1.6-win.4 y de 0.1.6-win.2 a 0.1.6-win.4, con un borrador y preferencias de escritorio preparados antes de Setup y comprobados después. El identificador de la aplicación, las carpetas de perfil, los nombres del ejecutable y del desinstalador, la carpeta de instalación y el editor (Publisher) permanecen sin cambios.
- Delivery Guard añade comandos opcionales de evidencias locales invocados explícitamente (`/adadp-delivery-guard DG/1 evidence=...`). Son locales y deterministas, nunca invocan a un modelo y mantienen la aceptación en HOLD.
- `evidence=seal` registra las huellas SHA-256 del requisito, la revisión examinada (commit de Git, cambios del árbol de trabajo y archivos listados), el alcance y las exclusiones. Con `"review": "<run>"` se vincula a un recibo de revisión de Delivery Guard y registra el ID de ese recibo, la entrada exacta de la revisión y el resultado de revisión del host (evidencia de revisión vinculada). Sin recibo de revisión se trata de una captura de estado independiente y su resultado del host es `CAPTURED`, nunca `FINISHED`. El resultado del host y la decisión humana se registran por separado; `evidence=approve` registra tu decisión y rechaza aprobar evidencias obsoletas.
- `evidence=status` y los recibos de evidencias posteriores marcan las evidencias como obsoletas (stale) cuando el commit, los cambios del árbol de trabajo, un archivo revisado o el requisito difieren de lo que se selló.
- `evidence=export` genera un **informe local listo para PR** (Markdown) vinculado al commit sellado, etiquetado para un pull request cuando proporcionas su número. No es una integración con GitHub PR Artifacts: no se sube ni se escribe nada en GitHub. La ocultación de secretos y rutas locales es de mejor esfuerzo (best-effort), así que previsualiza el informe (`{"preview": true}` o **Export...** en el panel) y revísalo antes de compartirlo.
- `evidence=checkwash` ejecuta las **comprobaciones locales de integridad de pruebas (experimental)** opcionales: pruebas omitidas, aserciones tautológicas o siempre verdaderas, aserciones eliminadas o debilitadas, valores esperados modificados en aserciones (por ejemplo `0042` cambiado a `42`) y pruebas sin aserciones. Los resultados son `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` o `INCOMPLETE`; cero hallazgos no demuestra que las pruebas sean correctas, y la integración real con CheckWash aún no se ha evaluado.
- `evidence=offscript` adjunta un registro OffScript opcional aportado por el operador con su SHA-256, vínculo al commit y resultado de aprobado/fallido, y lo marca como obsoleto cuando pertenece a otro commit. Es un registro opcional aportado por el operador; su procedencia no se verifica de forma independiente. OffScript en sí no se ejecuta; un adaptador se aplaza a win.5. No se incluye ningún corpus externo.
- El host observa el estado del espacio de trabajo (Git `HEAD`, resumen de cambios del árbol de trabajo y resumen de los archivos del proyecto) en torno al inicio de una revisión de Delivery Guard y de nuevo cuando termina. Estas capturas se ejecutan en segundo plano, fuera del plazo de Delivery Guard: nunca retrasan el inicio del temporizador, la cancelación de la revisión ni la visualización del recibo de tiempo agotado. Constituyen el estado del espacio de trabajo observado por el host, mantenido aparte del texto realmente revisado (la entrada exacta de revisión enviada al modelo, registrada en el recibo de revisión). Cuando `evidence=seal` se vincula a ese recibo, compara el estado del proyecto en el momento del sellado con esa instantánea del momento de la revisión. Si el proyecto cambió entre la revisión y el sellado (por ejemplo, se revisó la revisión A y el archivo se cambió a B antes de sellar), el sello se marca como **divergente respecto a la revisión (diverged from the review)**: permanece obsoleto, no se muestra como vigente para esa revisión y no puede aprobarse como revisión completada de la misma. Si el estado del espacio de trabajo observado por el host al inicio o al final de la revisión falta, no está disponible o no había finalizado al sellar las evidencias, el vínculo queda sin verificar y la evidencia resulta incompleta. Una captura de inicio de revisión cuenta como estado en el momento de la revisión solo si finalizó antes de que la revisión se enviara al modelo: el host registra el momento de la captura respecto al envío y a la finalización, y una captura que terminó más tarde (por ejemplo, después de completarse la revisión) es una observación diferida, nunca un estado verificado del momento de la revisión, por lo que el vínculo queda sin verificar y se rechaza la aprobación como revisión completada de esa revisión. El texto exacto enviado permanece vinculado de forma independiente. El panel y el informe separan el **texto realmente revisado** (enviado al modelo), el **estado del espacio de trabajo observado por el host** en torno a la revisión y el **estado del proyecto en el momento del sellado** (capturado más tarde, al sellar las evidencias).
- Política de aprobación (fail closed): se rechaza la aprobación mientras el sello esté obsoleto, divergente de su revisión o incompleto, y mientras la última comprobación consultiva registrada (las comprobaciones locales de integridad de pruebas) esté incompleta, hasta que dicha comprobación vuelva a ejecutarse sin quedar incompleta. Una comprobación consultiva que nunca se ejecutó no bloquea la aprobación. Una comprobación consultiva incompleta sigue marcada como incompleta entre actualizaciones de estado. La aprobación es siempre una decisión humana.
- Guardar un informe requiere `expected_digest`, el SHA-256 del informe previsualizado. Si las evidencias cambiaron desde la vista previa, se rechaza el guardado, no se escribe nada y el informe debe volver a previsualizarse; el archivo guardado coincide exactamente con los bytes previsualizados.
- **View evidence** en un recibo abre el sello propio de ese recibo; en un recibo de revisión abre el último sello vinculado a esa revisión. Cada solicitud y confirmación del panel queda asociada a su conversación y al sello o revisión seleccionados, de modo que una respuesta retrasada o una confirmación tras cambiar de conversación, sello o revisión nunca muestra ni modifica las evidencias de otra conversación o selección. En un recibo de revisión que aún no tiene sello, **View evidence** muestra **No seal for this review** y preselecciona esa revisión en el formulario de sellado, en lugar de mostrar un sello posterior no relacionado. Antes del primer sello, el panel enumera los recibos de revisión a los que puede vincularse un primer sello.
- Las evidencias fallan de forma segura (fail closed): una lectura de Git fallida, o un archivo de prueba ausente, ilegible o que no sea UTF-8, se registra como **incompleto (incomplete)** en lugar de un diff vacío o un archivo omitido, y las evidencias incompletas no pueden aprobarse. La comprobación de obsolescencia de un resultado de integridad de pruebas compara tanto el resumen registrado del árbol de trabajo como el commit.
- Un panel desplegable **Delivery evidence** se abre desde el botón **Evidence** del encabezado de la conversación o desde **View evidence** en un recibo de Delivery Guard. Mantiene visible la conversación a su lado, en inglés y hebreo y en los cuatro temas. Indica si las evidencias están vigentes, obsoletas o incompletas, muestra el resultado del host separado de tu decisión (pendiente, aprobada o rechazada), agrupa huellas y detalles de alcance bajo **Fingerprints & scope details**, y ofrece las comprobaciones consultivas, **Check current state**, **New seal...**, **Record approval...**, **Reject...** y **Export...**. El chat ordinario y los comandos de evidencias escritos siguen funcionando como antes; la aprobación es siempre una decisión humana.

## [0.1.6-win.3] - 2026-12-24

Basado en Microsoft FreeHand v0.1.6.

- Setup ahora muestra la ilustración Ribbon de Freehand DG: las páginas de bienvenida y finalización usan una barra lateral de Freehand DG, las demás páginas del asistente usan un encabezado de Freehand DG, y tanto el instalador como el desinstalador llevan el icono Ribbon. Los títulos del asistente, las páginas y el nombre visible instalado indican Freehand DG.
- Una nueva instalación por usuario ahora usa por defecto `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Una instalación existente conserva su carpeta registrada (por ejemplo `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` de 0.1.6-win.2) y se actualiza in situ.
- El identificador de la aplicación, las carpetas de perfil, el nombre del ejecutable, el nombre del archivo desinstalador, el nombre del archivo Setup y el canal de actualizaciones no cambian, por lo que una instalación existente conserva sus datos y accesos directos.
- El actualizador acepta el instalador tanto con el nombre publicado `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` como con `Freehand-DG-Windows-<version>-x64-Setup.exe`, y rechaza cualquier otro nombre de archivo. Esta versión todavía publica el nombre anterior.
- Delivery Guard Review acepta un inicio de sesión de ChatGPT guardado y renovable en su vista previa sin conexión, al igual que en Ajustes. Un Send explícito renueva un token de acceso caducado o ausente; si la renovación falla, la revisión se detiene con HOLD y te pide reintentar o iniciar sesión de nuevo.
- Una revisión mantiene la conexión y la cuenta mostradas en su vista previa. Cerrar sesión, cambiar de cuenta o modificar los ajustes de conexión entre la vista previa y Send detiene la revisión con HOLD en lugar de recurrir a otra credencial.
- Los cambios de inicio de sesión de ChatGPT y las renovaciones de tokens procedentes del chat ordinario y de Delivery Guard se serializan, de modo que una renovación nunca restaura una cuenta con sesión cerrada ni gasta dos veces el mismo token de actualización.
- El instalador de Windows sigue sin firmar hasta que Microsoft Azure Artifact Signing esté validado y verificado.

## [0.1.6-win.2] - 2026-12-22

Basado en Microsoft FreeHand v0.1.6. Freehand DG es la edición de Windows mantenida de forma independiente.

- El repositorio y el actualizador de producción se trasladan a `adadp/freehand-dg`. La identidad de instalación, las rutas de perfil y la nomenclatura del archivo Setup permanecen sin cambios para las actualizaciones.
- Las nuevas instalaciones ofrecen una acción opcional y desmarcada por defecto para configurar Git for Windows. Git y Git Bash son obligatorios; las actualizaciones y las instalaciones silenciosas nunca inician descargas de Git.
- Los manuales en inglés y hebreo explican las opciones recomendadas de Git Setup.
- Restaura la rotulación original de Microsoft FreeHand y la animación de trazo de pluma, con una transición hacia la ilustración Ribbon y el logotipo textual Freehand DG.
- Escribir el comando con barra de Delivery Guard abre la ayuda del comando sin enviar nada; una nueva conversación puede nombrarse y guardarse antes de enviar.
- El escudo de Delivery Guard se abre en el Probe sin inferencia. El compositor muestra la ruta real y una revisión explícita de lo que se enviará.
- Los recibos estructurados del host y una acción explícita Review selected diff distinguen las evidencias locales de la salida del modelo.
- Git conserva los archivos seleccionados entre actualizaciones; los Changes de puntos de control se distinguen de los cambios de Git, incluidos los estados no disponible y vacío.
- Etiquetas más claras para copiar y mover, manteniendo la misma semántica de proyectos y archivos.
- Freehand DG estrena el icono Ribbon y una nueva identidad visual, conserva la identidad de instalación existente y migra los accesos directos gestionados elegibles sin sobrescribir enlaces ajenos.

## [0.1.6-win.1] - 2026-12-20

Basado en [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Este es el port no oficial para Windows; no se publicó una versión v0.1.5-win.9 independiente.

- Mantiene el endurecimiento de upstream v0.1.6 en credenciales, redirecciones, Git y dependencias, preservando al mismo tiempo el aislamiento de instantáneas en Windows.
- Delivery Guard 0.3.0 sigue desactivado por defecto, con Probe explícito, Review acotado y Work y Verify deterministas en línea.
- La renovación de pago de la caché de Anthropic está desactivada por defecto en Windows. Las sesiones ordinarias pueden habilitarla mediante configuración; los turnos protegidos nunca la utilizan.
- Changes, la reversión de archivos individuales (Revert) y Undo preservan la conversación activa y distinguen los errores de actualización de una lista vacía.
- La preparación de conexiones y la actualización en segundo plano conservan la navegación de proyectos pendiente; Apariencia (Appearance) se actualiza al cambiar entre inglés y hebreo.
- Incluye menús contextuales de Windows, barras de desplazamiento delgadas uniformes y las guías actualizadas en inglés y hebreo.

### Corregido
- **Actualización de software.** El panel de notas de la versión utiliza la barra de desplazamiento delgada compartida, separada del borde redondeado de la tarjeta, y mantiene su posición de desplazamiento mientras progresa la descarga.
- El escudo de Delivery Guard junto a Attach abre un panel con ejemplos, límites y las opciones Copy o Insert seguras para el borrador. Nunca envía un mensaje.
- Se corrigió la ubicación de los recibos de Guard en las páginas del historial y los controles reflejados de imágenes y Git en hebreo.
- Open working folder muestra la carpeta de trabajo de la conversación actual en el Explorador de archivos de Windows.
- Las conversaciones que nombras o fijas se conservan en el historial y pueden encontrarse sin necesidad de enviar un mensaje. Esto también se aplica a los nombres guardados anteriormente.
- Git Changes muestra en línea el texto de los archivos sin seguimiento y conserva la selección más reciente de archivo y diff.
- Save a Copy, Copy de proyecto y Move confirmado aceptan rutas absolutas de unidad de Windows, incluidos espacios y caracteres hebreos.

## [0.1.5-win.8] - 2026-12-15

Todavía basado en FreeHand v0.1.5. Esta versión corrige el estilo y el diseño de las barras de desplazamiento.

### Corregido
- **Barras de desplazamiento.** Ahora se muestran barras de desplazamiento delgadas y sin botones de flecha en toda la aplicación y en sus propias ventanas, no solo en Ajustes. Los temas de contraste de Windows conservan sus barras nativas.
- **Novedades (What's new).** La barra de desplazamiento de los detalles queda pegada al borde de la ventana, con más espacio entre la lista de versiones y su barra de desplazamiento.

## [0.1.5-win.7] - 2026-12-15

Todavía basado en FreeHand v0.1.5. Una pequeña versión de alineación: el repositorio ahora reside en la organización `adadp`, la ventana de Novedades que se abre tras una actualización es la completa y las barras de desplazamiento tienen el mismo aspecto en todas partes.

### Cambiado
- **Nuevo hogar.** El repositorio se trasladó de `saharben/freehand-windows` a [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). El README, los manuales, Acerca de, el aviso del instalador y la dirección de actualización apuntan allí; las copias instaladas siguen encontrando actualizaciones porque GitHub redirige la dirección antigua y el identificador de la aplicación (`io.github.saharben.freehand-windows`) se mantiene sin cambios a propósito, de modo que Windows sigue reconociendo la actualización como la misma aplicación.
- **Novedades tras una actualización.** Ahora es la misma ventana que **Ayuda → Novedades**: todas las versiones enumeradas a la izquierda, con la más reciente seleccionada y el mismo aspecto. Antes mostraba solo las versiones posteriores a tu versión anterior y sin lista.
- **Barras de desplazamiento.** Todas las barras de desplazamiento de la aplicación y de sus propias ventanas (Novedades, el manual, Acerca de, la ventana de actualización) adoptan ahora el estilo fino y discreto de la navegación de Ajustes, sin botones de flecha, en todos los temas.
- Pruebas: las pruebas de las ventanas Acerca de, manual, actualizaciones, idioma y Novedades siguen al nuevo propietario y a la ventana unificada.

## [0.1.5-win.6] - 2026-12-12

Todavía basado en FreeHand v0.1.5. Una versión de endurecimiento de seguridad: hace más estrictos los puntos en los que Freehand procesa entradas no confiables y corrige la documentación de seguridad y actualizaciones. No añade nuevas funciones.

### Seguridad
- **Servidores MCP (remotos).** Un servidor MCP remoto ya no puede enviar tus credenciales a otra dirección. Su dirección de mensajes y cualquier redirección deben permanecer en el origen (esquema, host y puerto) que configuraste, se rechazan las direcciones con nombres de usuario o contraseñas incrustados y cualquier conexión que transporte credenciales debe usar HTTPS (HTTP sin cifrar solo se acepta para una dirección local como `localhost`). Esto se aplica tanto al transporte HTTP en flujo (streamable HTTP) como al transporte SSE anterior. Los mensajes de error y el registro de instalación ya no repiten direcciones, encabezados ni valores secretos.
- **Añadir un servidor MCP pregunta una vez y lo cumple.** Lo que se instala es exactamente lo que mostró la confirmación: si los detalles cambian después de revisarlos, la instalación se rechaza y vuelves a revisar. La entrada del registro utilizada es la versión que se mostró.
- **Archivos de habilidades (skills).** La importación de una habilidad es más estricta: los nombres que Windows trata de manera especial (nombres reservados de dispositivos, puntos o espacios finales, flujos de datos alternativos, nombres cortos `~1`, `.git`), las entradas que solo difieren en mayúsculas/minúsculas o forma Unicode, los conflictos de nombres entre archivos y carpetas, los enlaces y entradas especiales, y una carpeta de habilidad instalada que sea un enlace o un punto de análisis (reparse point) se rechazan antes de extraer nada. La vista previa caduca y, si falla la sustitución de una habilidad instalada, se conserva la original.
- **Secretos de Windows.** Los secretos permanecen en el Administrador de credenciales de Windows. El almacenamiento en archivo de texto sin formato en Windows ahora solo funciona cuando una prueba lo solicita explícitamente (`FREEHAND_SECRET_STORE=file` junto con `FREEHAND_TEST_FILE_SECRETS=1`); de lo contrario Freehand avisa, indica cómo cambiar y nunca modifica ni elimina un `secrets.json` existente.
- **Actualizaciones.** Los metadatos de actualización deben describir exactamente un instalador con el nombre esperado, un tamaño válido y SHA-512; cualquier otra cosa no se ofrece. Si una comprobación posterior falla, una actualización ofrecida antes deja de poder descargarse desde los datos no verificados.

### Cambiado
- **Comprobaciones de lanzamiento.** La compilación rechaza un `latest.yml` o `SHA256SUMS.txt` que no coincida exactamente con lo que publicamos, y un lanzamiento de producción solo puede ejecutarse desde la rama predeterminada (el observador diario de upstream sigue funcionando).
- **Documentación.** El README, la Guía de Freehand (inglés y hebreo), SECURITY.md, el aviso de compilación no oficial del instalador y las notas de la versión ahora indican claramente que los instaladores y actualizaciones no están firmados (las sumas de comprobación demuestran integridad, no quién publicó), que los comandos del agente se ejecutan con los permisos de tu cuenta y sin entorno aislado, cómo se comportan las actualizaciones automáticas y que está abierto el reporte privado de vulnerabilidades.
- Pruebas: pruebas de origen, redirección y credenciales MCP frente a servidores locales, vinculación de vista previa y ocultación MCP, pruebas de archivos y sustitución de habilidades, pruebas de metadatos y estado del actualizador, y `scripts/verify-release.test.js` (ahora parte de las pruebas de scripts de la compilación).

## [0.1.5-win.5] - 2026-12-12

Todavía basado en FreeHand v0.1.5. Un pequeño cambio en la aplicación (la comprobación de actualizaciones ahora se ejecuta cada hora) y, por lo demás, una versión interna sobre cómo se prepara, verifica y publica la compilación de Windows.

### Cambiado
- **Se buscan actualizaciones cada hora mientras Freehand está abierto** (antes era cada cuatro horas), para que aparezca una nueva versión sin reiniciar la aplicación. La primera comprobación silenciosa sigue ocurriendo 15 segundos después de iniciar, y al despertar el equipo de la suspensión también se comprueba si la última comprobación tiene al menos una hora. Las comprobaciones respetan el interruptor **comprobaciones automáticas**, nunca se solapan con otra comprobación o descarga, se detienen definitivamente una vez descargada una actualización en espera (el aviso **Reiniciar para actualizar** se muestra una vez, no repetidamente), no dicen nada sin conexión y vuelven a intentarlo a la hora siguiente, y sus temporizadores no mantienen abierta la aplicación. Una actualización ya ofrecida (con descargas automáticas desactivadas) permanece en pantalla durante comprobaciones posteriores. El intervalo es una constante en `overlay/desktop/windows/updater.js` (`EVERY_MS`) que las pruebas anulan.
- **Preparación del código fuente.** Los archivos que añade el port ahora viven en `overlay/` y un único parche de integración más pequeño modifica los archivos propios de upstream. `scripts/prepare-source.js` aplica ambos estrictamente y rechaza rutas de overlay inseguras antes de copiar nada: rutas fuera del checkout, enlaces simbólicos, `.git` y nombres cortos 8.3 como `GIT~1`, nombres de dispositivos de Windows (`CON`, `NUL`, `CONIN$`, `COM¹` y el resto, también con espacios antes de la extensión), y nombres que difieren de otro solo en mayúsculas/minúsculas. Aparte de la comprobación de actualizaciones anterior, el código fuente preparado es idéntico al de la compilación anterior (el árbol de win.4 era `888b1e1b2cf321c2d4785a171c6393a429a54b44` para upstream v0.1.5; el de esta versión es `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Comprobaciones antes y durante la compilación.** Primero se ejecuta una verificación previa rápida en Linux (notas de la versión, preparación del código fuente, comprobaciones de sintaxis y pruebas de nuestros propios scripts). Después, la compilación de Windows se detiene si su propio clon de la etiqueta upstream y su árbol preparado no coinciden exactamente con lo que vio la verificación previa.
- **Herramientas de compilación fijadas.** La imagen del runner de Windows, Node.js, uv, Python y PyInstaller están fijados a versiones exactas y sus versiones se imprimen en el registro.
- **Publicación.** Un lanzamiento se crea como borrador, se comprueban el nombre, el tamaño y el SHA-256 de cada archivo subido frente a los archivos compilados, y solo entonces se publica y se marca como Latest. Una ejecución fallida informa de lo que GitHub confirma sobre el lanzamiento en lugar de suponerlo, y nunca se sobrescribe un lanzamiento o etiqueta Git existente.
- **Observador de upstream.** Un error al consultar los lanzamientos ahora detiene la ejecución en lugar de interpretarse como «sin lanzamientos»; un borrador de lanzamiento pendiente detiene la comprobación diaria y abre (o actualiza) una única incidencia de seguimiento en lugar de fallar en silencio.
- Pruebas: la comprobación horaria en `tests/desktop_update_window_windows.js` (temporizadores simulados: intervalo, interruptor, sin solapamientos, detención tras la descarga, fallos silenciosos, suspensión), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` y `report-draft-issue.test.js` (con un `gh` simulado), y más casos en `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Todavía basado en FreeHand v0.1.5.

### Añadido
- **Opciones de inicio.** **Ajustes → General → Inicio** tiene dos interruptores, ambos desactivados por defecto y guardados para el próximo inicio: **Iniciar Freehand maximizado** e **Iniciar Freehand en pantalla completa**. No pueden aplicarse ambos: activar uno desactiva el otro, y si un `state.json` editado a mano tiene ambos, prevalece la pantalla completa. La ventana sigue creándose oculta con el color del tema y se muestra una vez dibujada su página, ya maximizada o en pantalla completa, para que nada parpadee. F11 sale de pantalla completa.
- **Ventana de Novedades (What's new)**, inspirada en el cuadro de diálogo Novedades de ADADP CAB. Se abre sola en el primer inicio tras una actualización (un instante después de aparecer la ventana) y desde **Ayuda → Novedades** (y Ajustes → Acerca de → Novedades). Está diseñada como Acerca de y la ventana de actualización: con tema, de derecha a izquierda en hebreo, sin destello y sin botón Cerrar (Esc y la barra de título la cierran).
  - Para cada versión posterior a la que tenías enumera dos secciones: **cambios del Freehand original** (las notas de la versión de microsoft/FreeHand, mostradas con el primer lanzamiento basado en cada versión upstream) y **cambios de esta compilación para Windows**: añadido, cambiado, corregido. Desde el menú enumera todas las versiones. Las versiones aparecen en una columna junto a las notas, como en CAB.
  - Las notas están en `whatsnew/releases.json` en este repositorio, en inglés y hebreo, copiadas en la aplicación durante la compilación; `scripts/check-whatsnew.js` hace fallar la compilación si no coincide con este registro de cambios.
  - La casilla del pie **Mostrar de nuevo en el próximo inicio** aparece desmarcada cada vez que se abre la ventana, como en CAB. Cerrar la ventana de cualquier manera registra que las notas de esta versión ya se han visto, para que aparezcan una sola vez; marcar la casilla antes hace que vuelvan a mostrarse en el próximo inicio.
  - Una instalación sin registro de su versión anterior (0.1.5-win.3 no guardaba ninguno) se considera procedente de 0.1.5-win.3; una instalación nueva no muestra nada.

### Cambiado
- **La posición de la ventana se recuerda mejor.** La posición guardada se comprueba frente a las pantallas conectadas (una ventana dejada en una pantalla desconectada se abre en la principal y un tamaño mayor que la pantalla se reduce), y al cerrar la ventana se recuerda dónde estaba como ventana normal, de modo que desmaximizar o salir de pantalla completa la devuelve a su sitio.
- **La Guía de Freehand** (inglés y hebreo) ahora cubre los ajustes, la ventana y el aviso de actualización, el selector de modelos, Acerca de, las opciones de inicio y Novedades.
- Pruebas: `tests/desktop_startup_windows.js` y `tests/desktop_whatsnew_windows.js` (las dos opciones y su exclusión mutua, la posición guardada, cuándo se muestra Novedades y qué hace la casilla, la ventana, las notas en ambos idiomas) y `scripts/check-whatsnew.test.js`. La prueba de humo del instalador captura los dos nuevos interruptores, Novedades en hebreo e inglés, e inicia la aplicación maximizada y en pantalla completa (con una versión anterior registrada, para que Novedades se abra sola).

## [0.1.5-win.3] - 2026-12-11

Todavía basado en FreeHand v0.1.5.

### Añadido
- **Actualizaciones al estilo de las aplicaciones de escritorio.** Freehand busca silenciosamente una nueva versión al iniciarse y cada cuatro horas, la descarga en segundo plano y luego muestra un pequeño aviso sobre el pie de la barra lateral: **Actualización lista** con **Reiniciar para actualizar**. La actualización se instala (silenciosamente) al hacer clic o al salir de Freehand. Nada te interrumpe con un cuadro de mensaje.
  - **Ajustes → General → Actualizaciones** tiene dos interruptores, ambos activados por defecto y guardados para el próximo inicio: **Buscar actualizaciones automáticamente** y **Descargar actualizaciones automáticamente en segundo plano**. Con las descargas desactivadas, el aviso dice **Actualización disponible** y ofrece **Descargar**.
  - **La ventana de actualización.** **Ayuda → Buscar actualizaciones…**, **Buscar actualizaciones…** en la bandeja y **Buscar actualizaciones…** en Ajustes abren una ventana diseñada como Acerca de, con el tema y en hebreo de derecha a izquierda, sin destello. Muestra comprobando, actualizado, una actualización con su versión y notas (**Descargar**, **Más tarde**, **Notas de la versión**), el progreso de la descarga, **Reiniciar para actualizar**, o qué salió mal con **Reintentar** y **Abrir página de descarga**. Sustituye los cuadros de mensaje del sistema del flujo anterior, incluida la alternativa «instalar manualmente».
  - El instalador solo se ejecuta cuando el servicio local está inactivo: primero se detiene (se guardan los borradores), porque el instalador debe sustituirlo. Si hay tareas en ejecución, **Reiniciar para actualizar** lo indica y conserva la actualización; al salir después queda lista para la próxima vez.
  - Los lanzamientos se encuentran exactamente igual que antes (los lanzamientos de GitHub de este repositorio, `latest.yml`, el SHA-512 del instalador), de modo que las compilaciones 0.1.5-win.2 y anteriores obtienen esta versión mediante su flujo antiguo.
- Pruebas: `tests/desktop_update_window_windows.js` (los interruptores y sus valores predeterminados, la programación, cada estado, la instalación al reiniciar o salir solo cuando el servicio está inactivo, la ventana de actualización y que una compilación win.2 encuentre esta versión). La prueba de humo en hebreo captura la ventana de actualización en cada estado en inglés y hebreo, el aviso de la página y los interruptores, y comprueba que desactivar un interruptor se guarde en `state.json`.

### Corregido
- **Hebreo: el selector de modelos no dejaba espacio entre el icono de un modelo y su nombre** (en la lista de modelos y en la ficha del compositor). El icono quedaba afectado por una regla de izquierda a derecha pensada para el código, por lo que su margen caía en el lado incorrecto. Ahora mantiene el espacio en ambas direcciones; el inglés no cambia.

### Cambiado
- **Acerca de es más ancho (740 px) y no tiene botón Cerrar.** Cada línea encaja sin que salten una o dos palabras sueltas (el aviso legal ocupa una frase por línea), en inglés y hebreo; la ventana ajusta su altura a lo que muestra. `Esc` y el botón de cierre de la barra de título la cierran.
- Se reformuló el aviso legal en hebreo para que los dos nombres latinos ya no se junten en la línea.

## [0.1.5-win.2] - 2026-12-11

Todavía basado en FreeHand v0.1.5. Esta versión se centra en la interfaz.

### Corregido
- **La Guía de Freehand ya no parpadea en blanco en modo oscuro.** La ventana del manual solía abrirse en blanco y volverse oscura un segundo después. Ahora se abre oculta, con el color de fondo del tema, recibe el tema, la paleta, el idioma y la dirección en su dirección para configurarlos en `<head>` antes del primer pintado (`desktop/windows/shared/boot.js`), y se muestra en `ready-to-show`. La ventana principal y la nueva ventana Acerca de se abren de la misma manera, con el color de fondo del tema.

### Añadido
- **Diseño de derecha a izquierda en hebreo.** Al elegir hebreo, toda la página se dispone de derecha a izquierda (`<html dir="rtl" lang="he">`) y cambia al instante al cambiar de idioma, sin recargar. El inglés no cambia.
  - Las hojas de estilo usan propiedades lógicas (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) en lugar de izquierda y derecha, de modo que una sola hoja de estilo sirve para ambas direcciones. Un pequeño `rtl.css` se encarga del resto: refleja la barra lateral y los iconos direccionales (galones, atrás, panel), los interruptores, las flechas desplegables y la barra lateral en pantallas estrechas.
  - El código, las rutas, los terminales, los diffs, los diagramas Mermaid, las teclas y los nombres de modelos permanecen de izquierda a derecha. Los mensajes del chat y los campos de entrada siguen su propio texto (`unicode-bidi: plaintext`), de modo que una respuesta en inglés sigue disponiéndose de izquierda a derecha.
  - `direction.js` establece el idioma y la dirección antes del primer pintado para que la página no dé saltos.
- **Hebreo en todas partes.** Cada cadena visible de la interfaz web y del entorno de escritorio cuenta ahora con hebreo, incluidas las explicaciones largas. Son 60 nuevas entradas de diccionario (8 más revisadas), 102 patrones en hebreo para mensajes compuestos de partes (recuentos, nombres, rutas) y 32 nuevas cadenas del entorno de escritorio (la ventana Acerca de, errores del actualizador, nombres de sonidos). Nombres como Freehand, MCP, GitHub, Git, gh, `SKILL.md` y los nombres de modelos permanecen en inglés, y las rutas y nombres dentro de una frase en hebreo se aíslan para no invertirse. Nueva prueba: `tests/web_hebrew_complete.js` falla si alguna cadena de la interfaz o del entorno carece de hebreo.
- **Dos temas: CAB Parchment y Omarchy (Tokyo Night)**, con los colores de la aplicación ADADP CAB. Están en Ajustes → **Apariencia** → **Tema** (en hebreo: קלף CAB, Omarchy (לילה בטוקיו)) y colorean la página, los desplegables y sus opciones, Ajustes, la Guía con sus diagramas Mermaid y Acerca de. Cada ventana se abre con el color de fondo de su propio tema.
- **Acerca de Freehand es ahora una ventana propia**, diseñada como la Guía en lugar de un cuadro de mensaje nativo: la versión, la versión y el commit de upstream, el aviso de compilación no oficial, los derechos de autor (ADADP AI LTD) y enlaces al repositorio, la licencia y los avisos de terceros. Sigue el tema, se abre sin destello, aparece en hebreo y de derecha a izquierda cuando el idioma es hebreo y se cierra con `Esc` o **Cerrar**.

### Cambiado
- Ajustes → **Apariencia** → **Tema** es ahora un desplegable (Sistema, Claro, Oscuro, CAB Parchment, Omarchy).
- CI: la prueba de humo en hebreo comprueba también que la página esté de derecha a izquierda con el código de izquierda a derecha, que la Guía se abra oscura y que Acerca de se abra en hebreo y se cierre con Esc y Close, y captura Ajustes, ambos temas nuevos y Acerca de en hebreo e inglés. `tests/desktop_themes_windows.js` verifica los temas, las opciones de ventana sin destello y que no queden propiedades físicas left/right en las hojas de estilo.

## [0.1.5-win.1] - 2026-12-10

### Cambiado
- **Basado en FreeHand v0.1.5** (microsoft/FreeHand, versión preliminar): compactación de contexto de último recurso cuando los resúmenes automáticos están desactivados, eliminación de secuencias de control de terminal de lo que muestra la interfaz de terminal, copia con el ratón en el terminal que conserva el texto tal como está escrito, `~/.freehand` (`FREEHAND_HOME`) mantenido privado (0700), reinicio de servidores MCP persistentes tras un fallo informando errores de socket como mensajes, y corrección de la anulación de un cambio de nombre solo de mayúsculas/minúsculas y de un archivo `index.lock` residual en instantáneas.
- El parche de Windows se ha portado a esta versión. Dos conflictos, ambos resueltos a mano:
  - `mcp.py`: la dirección del broker TCP de bucle local (`tcp:127.0.0.1:<port>:<secret>`) se conserva en la función `_sock_call` reescrita por upstream, junto con la comprobación de tiempo de espera de upstream y el encapsulado de tiempos de espera y errores de socket como `McpError`. El inicio oculto, la búsqueda de `npx.cmd` y el manejo de `${secret:}`/`${gh:token}` no cambian; el servidor persistente reiniciado arranca con el mismo inicio oculto. (El proxy persistente en sí sigue siendo exclusivo de POSIX: necesita un socket Unix.)
  - `snapshots.py`: la capa de bloqueo (`fcntl` en POSIX, `msvcrt` en Windows) y el inicio oculto de `git` se conservan en los nuevos `_git`/`_locked`, que ahora también limpian un `index.lock` residual cuando se mantiene el bloqueo.
- `~/.freehand` 0700 (#412): upstream llama a `os.getuid()`, que no existe en Windows, por lo que cada inicio habría fallado. En Windows la comprobación se omite (la carpeta es privada por su ACL).
- Hebreo: la nueva nota de compactación («Context compacted: … → ~… tokens» y «Context nearly full, compacted as a fallback: …») cuenta con patrones en hebreo (y chino).

## [0.1.4-win.3] - 2026-12-09

### Corregido
- **ACP, todo lo demás.** Ejecutar las propias pruebas ACP de upstream en Windows detectó tres errores reales, ya corregidos, y cuatro suposiciones en las pruebas:
  - Un cliente que deja de leer stdout mantenía abierto al agente: la escritura bloqueante no podía agotar el tiempo de espera. Ahora un hilo auxiliar realiza la escritura y el escritor desiste tras `STALL_S`, como en POSIX, de modo que el agente termina y nada queda esperando espacio.
  - Las comprobaciones de procesos de las pruebas usaban `os.kill(pid, 0)`, que en Windows termina el proceso (o falla con WinError 87), y `$$` en Git Bash no es un pid de Windows. Ahora usan `tests/pidutil.py` y `/proc/$$/winpid`.
  - Las pruebas comparaban `pwd` (una ruta MSYS, `/c/Users/...`) con una ruta de Windows; ahora usan `pwd -W`. La prueba «prompt taken first» importaba `fcntl` directamente; ahora usa la misma capa de bloqueo que el producto. El broker no tiene carpeta de sockets privada en Windows (escucha en 127.0.0.1 con un secreto) y la comprobación de ruta de marcador usaba `/` donde Windows tiene `\`.
- CI ejecuta `test_acp.py` y `test_acp_mcp.py` de upstream como pruebas obligatorias en el runner de Windows.

## [0.1.4-win.2] - 2026-12-09

### Añadido
- **ACP en Windows.** `freehand acp` funciona: un hilo demonio lee stdin (las tuberías de Windows no se pueden sondear con `select()`), las escrituras son bloqueantes y la ruta POSIX no cambia. El broker MCP de sesión (`acp_mcp.py`) usa un puerto de bucle local con un secreto por sesión en lugar de un socket Unix, porque Python en Windows no tiene `AF_UNIX`. El mensaje de «no disponible» de 0.1.4-win.1 desapareció.
  - Pruebas: `tests/test_windows_acp.py` inicia `freehand acp` a través de tuberías reales sin ventana de consola, ejecuta initialize, una nueva sesión y un prompt; CI también ejecuta `scripts/smoke-acp.js` contra el `freehand.exe` instalado, y `test_acp.py` y `test_acp_mcp.py` de upstream a título informativo.
- **Hebreo, más completo.**
  - El menú de la aplicación (File, Edit, View, Window, Help, con Freehand Manual, Check for Updates… y About Freehand), el menú de la bandeja, los cuadros de diálogo de actualización y recuperación y la ventana Acerca de siguen el idioma de la página y se reconstruyen cuando cambia (`desktop/windows/language.js`; la página informa de su idioma con `freehandDesktop.setLanguage`).
  - 138 cadenas de interfaz más que no tenían entrada en hebreo (mensajes, diálogos de Git y proyectos, pistas de ajustes) y las propias palabras del entorno de escritorio.
  - **Manual en hebreo:** `docs/FREEHAND-MANUAL.he.md`. El visor lo abre cuando el idioma es hebreo (inglés en caso contrario o si falta el archivo) y lo dispone de derecha a izquierda solo en su propia ventana, manteniendo bloques de código y diagramas de izquierda a derecha.
  - La ventana Acerca de está traducida; al ser un cuadro de diálogo nativo, no se dispone de derecha a izquierda.
- El manual (inglés y hebreo) y este registro de cambios cubren ACP y las incorporaciones en hebreo.

## [0.1.4-win.1] - 2026-12-09

### Cambiado
- **Basado en FreeHand v0.1.4** (microsoft/FreeHand). Cambios de upstream: la interfaz del navegador ya no guarda su token en una cookie (#289), sesiones ACP (#228), trabajadores MCP iniciados desde la CLI incluida en la aplicación de escritorio (#348), mejor matemática en el chat, desplazamiento entre imágenes en la vista previa, deshacer y rebobinar conservando tus propias ediciones y correcciones de modelos.
- El parche de Windows se ha portado a v0.1.4: el lanzador stdio de MCP sigue resolviendo `npx` e iniciándose oculto, `${secret:...}` y `${gh:token}` siguen funcionando en argumentos, y los trabajadores MCP de sesión (`acp_mcp.py`) se inician ocultos en su propio grupo de procesos y se detienen con `taskkill /T`.
- `freehand acp` no funcionaba en Windows en esta versión (espera en la tubería stdin con `select()`); lo indicaba y salía. Corregido en 0.1.4-win.2.
- La nueva fusión de undo/rewind y las lecturas de blobs inician `git` sin ventana de consola; la prueba de consola oculta verificó ambas.
- Cadenas en hebreo para los nuevos botones de la vista previa de imágenes. El manual ahora describe v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Añadido
- **Ayuda → Manual de Freehand** (`F1`) y **Ajustes → Manual de Freehand** (después de Acerca de): el manual, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), en su propia ventana.
  - Funciona sin conexión: marked, DOMPurify y Mermaid vienen incluidos (`vendor/manual/`, comprobados en la compilación contra `SHA256SUMS`, licencias incluidas). No se carga nada desde la red.
  - Sanea HTML, abre enlaces web en el navegador predeterminado, desplaza los enlaces `#` y la tabla de contenidos, dibuja tablas, código y diagramas Mermaid, y sigue el tema claro u oscuro de la aplicación.
  - La canalización Markdown sigue al visor de `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebreo (עברית)** en Ajustes → Apariencia → Idioma, mediante una tabla indexada por el texto en inglés (`i18n-he.js`), como la de chino. Sin diseño de derecha a izquierda, y la barra de menús de escritorio permanece en inglés.
- Pruebas: `tests/desktop_manual_windows.js` (elemento de menú, entrada en Ajustes, enlaces, visor sin conexión y el manual dibujado en Electron con todos sus diagramas) y `tests/web_hebrew.js` (cobertura de la tabla, nombres mantenidos en inglés, cambio de idioma). CI: la prueba de humo del instalador abre el manual desde Ajustes.

## [0.1.3-win.3] - 2026-12-09

### Corregido
- **Ajustes → Habilidades → Importar… cargaba un .zip como texto.**
  - Causa: Importar… leía cualquier archivo elegido con `file.text()` y lo colocaba en el editor «Escribir una habilidad». Su nombre salía del nombre de archivo quitando solo `.md`, de modo que un .zip aparecía como basura `PK…` llamado `android-kotlin-skill.zip`.
  - Un .zip, detectado por su nombre o por su inicio `PK`, pasa ahora al instalador de habilidades, que muestra la vista previa antes de instalar nada.
  - Cualquier otro archivo que no sea texto UTF-8 se rechaza con un mensaje.
  - El nombre proviene del front matter de SKILL.md; en caso contrario, es un slug del nombre de archivo sin sus extensiones.
  - El selector solo ofrece archivos Markdown.
- El texto del estado vacío ahora menciona **Instalar…** para un .zip o un repositorio de GitHub.

### Añadido
- **CI:** la prueba de humo del instalador controla Ajustes → Habilidades en la aplicación instalada mediante el protocolo DevTools. Hace clic en **Importar…** e **Instalar… → Elegir un .zip…**, responde al selector de archivos con `tests/fixtures/android-kotlin-skill.zip` y comprueba que la habilidad se instala completa.

## [0.1.3-win.2] - 2026-12-09

### Añadido
- **Minimizar a la bandeja al cerrar**, activado por defecto (Ajustes → General):
  - Cerrar la ventana oculta Freehand en un icono del área de notificación con la descripción emergente «Freehand (Unofficial Windows)».
  - Haz clic en el icono para mostrar la ventana. Su menú tiene Show Freehand, Check for Updates… y Quit.
  - La primera vez que se oculta la ventana, una notificación única indica que Freehand sigue ejecutándose en la bandeja.
  - Estas acciones siguen cerrando la aplicación: Quit, File → Quit, Ctrl+Q, apagar Windows y el reinicio e instalación de una actualización.
  - Iniciar Freehand de nuevo muestra la ventana oculta.
- **Ayuda → Acerca de Freehand:**
  - la versión de la compilación y la versión, etiqueta y commit de upstream
  - el aviso de compilación no oficial
  - el enlace al repositorio
  - la licencia y los avisos de terceros
- **Ajustes → GitHub:**
  - detecta gh y Git for Windows con sus versiones e instala cualquiera de los dos con winget tras confirmación
  - inicia sesión con `gh auth login --web` (se muestra el código de un solo uso y se abre el navegador)
  - muestra la cuenta y ofrece `gh auth setup-git` y cerrar sesión
  - un interruptor añade el servidor MCP de GitHub, cuyo token proviene de `gh auth token` en cada llamada y Freehand nunca almacena
- **Ajustes → Servidores MCP → Añadir desde registro / repo:**
  - busca en el registro oficial MCP o acepta una URL de repositorio de GitHub (primero una coincidencia en el registro; si no, lo deduce de sus archivos)
  - añade servidores npm (`npx`), PyPI (`uvx`), OCI (`docker`) y remotos (`streamable-http`, `sse`)
  - muestra el comando exacto y cada ajuste antes de ejecutar nada
  - guarda secretos en el Administrador de credenciales de Windows
  - prueba la conexión al servidor listando sus herramientas
  - ofrece instalaciones con winget de Node.js, uv y Docker
- **Ajustes → Habilidades → Instalar…:**
  - instala habilidades desde un repositorio de GitHub, una carpeta dentro de él o un .zip
  - previsualiza las habilidades y comprueba su front matter
  - instala la carpeta completa de cada habilidad
  - rechaza archivos comprimidos con path traversal o enlaces
- **Referencias de configuración MCP:**
  - `${secret:NAME}` (Administrador de credenciales) y `${gh:token}` se resuelven al iniciar un servidor y nunca se escriben en `config.json`
  - el cliente MCP habla el transporte HTTP+SSE anterior (`"transport": "sse"`)
- **CI:** la prueba de humo del instalador observa dos inicios normales de la aplicación y falla si aparece una ventana de consola.

### Corregido
- **Podía parpadear una ventana cmd al iniciar la aplicación.**
  - El lanzador del servidor ahora arranca sin consola alguna (`DETACHED_PROCESS`).
  - El servidor en segundo plano oculta cualquier consola que reciba.
- **El selector de modelos de una nueva sesión listaba los mismos modelos dos veces** («ChatGPT» y «OpenAI»).
  - Causa: una conexión heredada de OpenAI sin clave recurre al inicio de sesión de ChatGPT.
  - Una conexión que coincide con el servicio, credenciales y modelos de la predeterminada ya no se muestra como grupo.
- **Las listas desplegables de Ajustes eran ilegibles en el tema oscuro** (texto claro sobre la lista blanca de Windows). Sus opciones ahora adoptan los colores del tema.
- **Eliminar una habilidad** ahora borra su carpeta completa (tras confirmación), no solo `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Añadido
- Primera compilación nativa para Windows x64 de FreeHand v0.1.3: la CLI, el servidor en segundo plano y la aplicación de escritorio, sin WSL, con actualizaciones desde los lanzamientos de este repositorio.

# Repositorio de artefactos

`GET /repo/` muestra los archivos públicos agrupados por carpeta. El catálogo
recorre el volumen al recibir la solicitud y lee las entradas de directorio.
Los binarios generales se abren al solicitar su descarga. Los APK se comprueban
al ingresar al catálogo y la revisión se reutiliza mientras el archivo no cambie.

El volumen de publicación es `volumes/repository`. Usá una carpeta de primer
nivel con nombre de 1 a 63 caracteres, iniciada con una letra ASCII minúscula
o un dígito, y formada por minúsculas ASCII, dígitos y guiones. Los archivos
regulares se descargan con su nombre original. El catálogo excluye enlaces
simbólicos, archivos ocultos, sufijos temporales `.part`, `.partial` y `.tmp`,
y el nombre reservado `release`. Para copiar un archivo grande, usá un nombre
temporal en la misma carpeta y renombralo al terminar.

`app.apk` conserva su contrato Android en `/repo/{grupo}/app.apk` y
`/repo/{grupo}/release`. Por ejemplo, un PDF en `volumes/repository/informe/informe.pdf`
aparece bajo **informe** y se descarga desde `/repo/informe/informe.pdf`.

## Control de publicación

Índice, metadatos y descarga aplican `src/publication_policy.py`: bloquea las
huellas de paquetes revocados, los campos de contraseña MQTT compilados conocidos
y los assets privados de personal, móviles y contactos. Un rechazo responde como
paquete no publicado. La revisión se reutiliza mientras no cambie el archivo.
Este control preventivo no sustituye revisar un APK nuevo antes de publicarlo
ni puede revocar copias ya descargadas.

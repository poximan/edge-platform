
## Control de publicación

Índice, metadatos y descarga aplican `src/publication_policy.py`: bloquea las
huellas de paquetes revocados, los campos de contraseña MQTT compilados conocidos
y los assets privados de personal, móviles y contactos. Un rechazo responde como
paquete no publicado. La revisión se reutiliza mientras no cambie el archivo.
Este control preventivo no sustituye revisar un APK nuevo antes de publicarlo
ni puede revocar copias ya descargadas.

# Acceso MQTT en Android

Infraestructura de aprovisionamiento compartida por Panelito y Event-GIS. Se
incorpora como módulo Gradle desde este workspace; no agrega un servicio de red.
Requiere Android 9 o posterior y conexiones `ssl://host:puerto` con TLS.

El APK no incorpora servidor, usuario ni contraseña MQTT. Al primer ingreso se
solicita el acceso; luego puede modificarse desde la configuración de la app.
Cancelar sin un acceso configurado cierra la pantalla principal. Un archivo
ilegible exige volver a configurarlo; no existe una clave de respaldo.

El acceso se guarda con AES-256-GCM y una clave de Android Keystore exclusiva
de la instalación. El archivo queda en `noBackupFilesDir`, fuera de los respaldos.
La pantalla de ingreso impide capturas y no precarga ni registra la contraseña.
Desinstalar o borrar los datos exige aprovisionar nuevamente el dispositivo.

El administrador entrega las credenciales por un canal privado. Se recomienda
usar identidades revocables por dispositivo y ACL limitadas a sus operaciones;
este módulo no emite identidades ni modifica las credenciales del broker.

Los proyectos Android conservan `local.properties` solamente para SDK y
parámetros de compilación no sensibles. Nunca agregar claves MQTT a BuildConfig,
recursos, assets o fuentes. La política del repositorio de artefactos rechaza
los APK revocados, los campos de contraseña compilados conocidos y los catálogos
operativos privados identificados en la auditoría.

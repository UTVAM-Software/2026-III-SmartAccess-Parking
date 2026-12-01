# SmartAccess Parking

Sistema web Django para administrar usuarios, vehículos, acreditaciones, cajones, sensores y registros de acceso.

## Requisitos

- Python **3.12, 3.13 o 3.14**; el proyecto se verificó con Python 3.12.6.
- Django **6.1.3**, versión fijada en `requirements.txt`; el entorno local de validación aún tiene 6.1.1.
- Pillow **12.3.0** estaba instalado en el entorno revisado; `requirements.txt` conserva el requisito `Pillow>=9.2`. Se utiliza para validar y procesar imágenes de los campos de imagen y para preparar imágenes del OCR.
- Tesseract OCR es opcional y se instala por separado si se habilita la lectura OCR de placas. `pytesseract` es el conector de Python, no instala el motor.
- PostgreSQL 15 o superior es opcional para despliegue; sus variables y el controlador se describen abajo.

## Instalación local en Windows

Desde la raíz del repositorio, crea y activa un entorno virtual:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias declaradas. Esto instala también Pillow y el conector `pytesseract`:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Pillow ya está declarado en `requirements.txt`; si se necesita instalarlo por separado:

```powershell
python -m pip install "Pillow>=9.2"
```

## Diagnósticos de desarrollo

La configuración de Pylint del repositorio activa el plugin `pylint_django` y usa `SmartAccessParking.settings`. Instala las herramientas de desarrollo con:

```powershell
python -m pip install -r requirements-dev.txt
python -m pylint manage.py SmartAccessParking common estacionamientos parking registros usuarios
```

En Linux o macOS, crea y activa el entorno con `python3.12 -m venv .venv` y `source .venv/bin/activate`; los demás comandos `python -m pip` y `python manage.py` son iguales.

La configuración local de VS Code también especificaba el plugin `pylint_django` y el módulo Django `SmartAccessParking.settings`. Es una opción de editor, no una dependencia del sistema, y no está incluida en `requirements.txt`.

## Variables de entorno

Django lee la configuración directamente del entorno del proceso. En desarrollo, SQLite es la base predeterminada y `DEBUG` es `true`; se puede omitir `DJANGO_SECRET_KEY` localmente y Django generará una clave temporal al iniciar. `.env.example` es una plantilla sin secretos reales; Django no carga archivos `.env` automáticamente, así que define sus valores en el entorno del proceso o en la plataforma de despliegue. Para definir explícitamente las variables en PowerShell, antes de ejecutar comandos Django:

```powershell
$env:DJANGO_DEBUG = "true"
$env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,testserver"
```

Cada integrante debe generar y mantener su propia `DJANGO_SECRET_KEY`; no se debe compartir ni subir al repositorio. En producción, configura una clave privada, `DJANGO_DEBUG=false` y `DJANGO_ALLOWED_HOSTS` con los nombres de host reales. Configura también `DJANGO_EMAIL_BACKEND`; el valor usado localmente por defecto es la consola de Django. Si se despliega detrás de un proxy HTTPS, revisa `DJANGO_CSRF_TRUSTED_ORIGINS` y `DJANGO_BEHIND_HTTPS_PROXY`.

El acceso limita a 10 contraseñas fallidas por dirección cada 15 minutos y el registro público a 5 envíos por hora. En local se usa una caché en memoria de un solo proceso. En producción configura una caché compartida para que los límites se apliquen entre todos los procesos web. Por ejemplo, con Redis instalado en el entorno (`pip install redis`):

```powershell
$env:DJANGO_CACHE_BACKEND = "django.core.cache.backends.redis.RedisCache"
$env:DJANGO_CACHE_LOCATION = "redis://127.0.0.1:6379/1"
```

## Base de datos

La conexión se configura sin editar `SmartAccessParking/settings.py` mediante estas variables:

| Variable | Uso |
| --- | --- |
| `DJANGO_DB_ENGINE` | Motor Django; predeterminado `django.db.backends.sqlite3`. También acepta `sqlite`, `sqlite3`, `postgres` o `postgresql`. |
| `DJANGO_DB_NAME` | Ruta del archivo SQLite o nombre de la base PostgreSQL. Si se omite con SQLite, se usa `db.sqlite3` en la raíz. |
| `DJANGO_DB_USER` | Usuario PostgreSQL. |
| `DJANGO_DB_PASSWORD` | Contraseña PostgreSQL. |
| `DJANGO_DB_HOST` | Host PostgreSQL. |
| `DJANGO_DB_PORT` | Puerto PostgreSQL. |

El desarrollo local conserva SQLite sin configuración adicional. Para un servidor PostgreSQL, instala PostgreSQL y define en el entorno del servicio Django los valores proporcionados por quien administra ese servidor. Ejemplo en PowerShell (sustituye los marcadores por los datos reales; no guardes la contraseña en el repositorio):

```powershell
$env:DJANGO_DB_ENGINE = "django.db.backends.postgresql"
$env:DJANGO_DB_NAME = "smartaccess"
$env:DJANGO_DB_USER = "usuario_del_servidor"
$env:DJANGO_DB_PASSWORD = "contraseña_del_servidor"
$env:DJANGO_DB_HOST = "servidor.ejemplo"
$env:DJANGO_DB_PORT = "5432"
```

`psycopg[binary]` está declarado en `requirements.txt` para que Django pueda conectarse a PostgreSQL. No se requiere al usar SQLite.

## Migraciones y ejecución

Una vez configuradas las variables de entorno, desde la raíz del proyecto:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`createsuperuser` es necesario para crear una cuenta administradora inicial y se ejecuta solo cuando corresponda. Abre `http://127.0.0.1:8000/` para acceder al sistema.

Para habilitar OCR de placas en Windows, instala por separado el [motor Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html). Si no está en `PATH`, define la ruta antes de iniciar Django:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Las migraciones preparan también los permisos estándar de cada modelo y los grupos de operación del sistema.

## Cuentas y permisos

La cuenta que inicia sesión es una cuenta de autenticación de Django. El perfil de negocio `usuarios.Usuario` es un registro distinto y se relaciona con los vehículos y acreditaciones.

Cualquier persona puede crear una cuenta desde `/usuarios/registro/`. El formulario registra el perfil, un vehículo, el estado, el municipio y una o varias plazas disponibles en esa ubicación. Para este piloto las opciones son Hidalgo, Tizayuca y Tizara. La persona también adjunta una fotografía del documento de acreditación; queda pendiente hasta que un administrador la revise y registre la aprobación y su fecha. Desde **Mi cuenta** puede agregar placas propias hasta un máximo de tres vehículos por perfil.

Las imágenes de acreditación se guardan en almacenamiento privado, fuera de `MEDIA_URL`. Solo la persona titular y el personal con permiso de revisión asignado a una de sus plazas pueden abrirlas.

### Operadores de estacionamiento

El sistema prepara los grupos **Administrador de estacionamiento** y **Viene viene** al aplicar las migraciones. Una cuenta raíz crea cuentas normales en `/admin/` y las asigna a una o varias plazas desde **Plazas**; la asignación aplica automáticamente el grupo y los permisos correspondientes, y quitarlas de todas sus plazas revoca ese rol. Mantén `is_staff` y `is_superuser` desactivados en ambas cuentas: el administrador entra por `/acceso/` al **Panel de operación**, y el personal de acceso entra directamente a **Validar placa**. Sus permisos y plazas quedan limitados a las funciones y ubicaciones asignadas. La cuenta raíz conserva la administración global de Django.

El panel del administrador muestra acreditaciones pendientes, fotos privadas para revisar, cajones, revisiones de placa e incidencias de sus plazas. El administrador aprueba una acreditación tras revisar el documento y establece su fecha de validación y, si aplica, la fecha de vencimiento. El sistema guarda quién hizo la revisión y cuándo; después de actualizar el proyecto aplica la migración con `python manage.py migrate`. El personal **Viene viene** solo puede subir una foto o escribir la placa en una plaza asignada; recibe una respuesta de autorización sin revelar si una placa pertenece a alguien que solicitó acceso en otra plaza. Esta consulta no crea boletos ni ocupa cajones.

Asigna permisos a personas o grupos desde `/admin/`. Las vistas verifican los permisos del lado del servidor, también al abrir una URL directamente; el menú oculta los módulos que la cuenta no puede consultar.

| Área | Permisos de operación | Permiso de consulta |
| --- | --- | --- |
| Validar placas (Viene viene) | `registros.validate_plate_access` | — |
| Personas y acreditaciones (administrador) | `change_usuario`, `change_acreditacion` | `view_usuario`, `view_acreditacion` |
| Registros de uso | `change_registrouso` permite registrar salidas | `view_registrouso` |
| Mantenimiento histórico | `change_registrouso_history`, `delete_registrouso_history` | — |
| Capturas, incidencias e intentos | Permisos `add_*`, `change_*`, `delete_*` de cada modelo | Permisos `view_*` de cada modelo |

Los grupos de aplicación se sincronizan con permisos de mínimo privilegio al ejecutar las migraciones. El grupo **Administrador de estacionamiento** no incluye acceso a vehículos, sensores ni CRUD de cajones. **Viene viene** solo tiene permiso para validar placas, y requiere asignación explícita a una plaza.

## Flujo de acceso actual

- El personal de acceso puede escribir la placa o adjuntar una fotografía. OCR solo propone la lectura: el personal debe revisar y confirmar la placa. Las lecturas con confianza baja requieren captura manual.
- La respuesta requiere vehículo y perfil activos, solicitud de la persona para la plaza seleccionada y acreditación de discapacidad aprobada y vigente.
- Cada consulta queda en el historial para que el administrador pueda supervisar la actividad. Validar una placa no abre una entrada, no crea boleto y no ocupa un cajón.
- Las fotografías de documentos y de evidencia se guardan en almacenamiento privado con permisos restrictivos al crear archivos en sistemas que admiten permisos POSIX, y se sirven mediante vistas con autorización limitada a la persona titular o a operadores de la plaza correspondiente. En servidores Windows, limita también la ACL de `private_media` a la cuenta del servicio y al personal administrador.
- Todavía no hay integración automática con cámara o sensores físicos; el personal de acceso carga la fotografía manualmente o escribe la placa.
- Los datos de pago existentes son históricos; no se procesan cobros.

En producción, Django activa redirección HTTPS y cookies seguras por defecto cuando `DJANGO_DEBUG=false`; revisa esos valores con la configuración del proxy y del servidor antes del despliegue.

## Despliegue en Vercel

El proyecto usa el soporte nativo de Django en Vercel. La plataforma detecta `manage.py`, lee `WSGI_APPLICATION` de `SmartAccessParking/settings.py` y ejecuta `collectstatic` porque `STATIC_ROOT` está configurado. No se requiere `vercel.json` ni un adaptador WSGI adicional. Los archivos CSS y de imagen incluidos en `static/` se publican desde el CDN de Vercel.

1. Sube este repositorio a un proveedor Git y crea un proyecto de Vercel conectado a ese repositorio. Usa la raíz del proyecto como Root Directory.
2. En Vercel configura las variables de entorno de la siguiente sección para Production y para Preview si usarás esas ramas.
3. Selecciona Python 3.12 en la configuración de runtime/build si Vercel no la detecta desde el entorno. `requirements.txt` instala Django, Pillow, pytesseract, psycopg y el backend S3 opcional.
4. Antes de enviar tráfico, ejecuta `python manage.py migrate --noinput` en un entorno que tenga acceso a la base PostgreSQL de producción y las mismas variables de conexión. Crea la cuenta administradora con `python manage.py createsuperuser` en ese entorno.
5. Despliega y verifica las rutas de acceso y administración, además de una carga y lectura de cada tipo de imagen privada.

Vercel ejecuta Django como función y el disco local es efímero. No guardes datos de usuarios en `MEDIA_ROOT` ni `PRIVATE_MEDIA_ROOT` en producción. Este proyecto conserva el almacenamiento privado local para desarrollo y ofrece almacenamiento S3 compatible opcional: configura `DJANGO_STORAGE_BACKEND=s3`, un bucket privado y credenciales de escritura/lectura. Los archivos de documentos y capturas siguen sin URL pública y continúan leyéndose mediante las vistas que aplican autorización. El bucket debe bloquear el acceso público; no configures ACL pública. `AWS_S3_ENDPOINT_URL` se usa para proveedores S3 compatibles distintos de AWS y se deja vacío para AWS.

Si ya existen imágenes locales, cópialas al bucket antes del cambio, conservando las rutas relativas: el backend externo las guarda bajo el prefijo `private/`. La base de datos conserva los nombres de archivo y Django construye la clave S3 a partir de ese prefijo y del nombre. Comprueba que las imágenes antiguas puedan leerse desde sus vistas protegidas después de la copia.

## Variables de entorno para producción

Configura estos valores en **Vercel → Project → Settings → Environment Variables**. Usa valores reales únicamente en el panel de Vercel o en el gestor de secretos del proveedor, nunca en `.env.example` ni en Git.

| Variable | Valor en producción |
| --- | --- |
| `DJANGO_SECRET_KEY` | Clave Django aleatoria y privada. Genera una con `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`. |
| `DJANGO_DEBUG` | `false`. |
| `DJANGO_ALLOWED_HOSTS` | Dominios exactos del proyecto, separados por coma; por ejemplo `mi-proyecto.vercel.app,mi-dominio.example`. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS usados por los formularios, separados por coma; incluye el dominio Vercel y el dominio personalizado si aplica. |
| `DJANGO_BEHIND_HTTPS_PROXY` | `true` para que Django respete el protocolo HTTPS reenviado por Vercel. |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` si todo el tráfico debe usar HTTPS. |
| `DJANGO_EMAIL_BACKEND` | Envío SMTP: `django.core.mail.backends.smtp.EmailBackend`. No uses el backend de consola en producción. |
| `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT` | Servidor SMTP y puerto indicados por el proveedor de correo. |
| `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD` | Usuario SMTP y contraseña/token privado. |
| `DJANGO_EMAIL_USE_TLS`, `DJANGO_EMAIL_USE_SSL` | Activa el modo seguro requerido por el proveedor; TLS y SSL no deben activarse simultáneamente. |
| `DJANGO_DEFAULT_FROM_EMAIL` | Dirección remitente validada por el proveedor. |
| `DATABASE_URL` | URL PostgreSQL completa del proveedor, con credenciales y parámetros SSL dados por ese proveedor. La aplicación acepta esquemas `postgres://` y `postgresql://`. |
| `DJANGO_DB_CONN_MAX_AGE` | `0` por defecto para funciones serverless. |
| `DJANGO_STORAGE_BACKEND` | Debe ser `s3` en producción para persistir imágenes fuera de Vercel. |
| `AWS_STORAGE_BUCKET_NAME` | Nombre del bucket privado. |
| `AWS_S3_REGION_NAME` | Región del bucket, cuando aplique. |
| `AWS_S3_ENDPOINT_URL` | Endpoint del proveedor S3 compatible; vacío para AWS. |
| `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` | Credenciales privadas con permisos mínimos para leer, escribir y eliminar objetos del bucket. |

Se puede usar en lugar de `DATABASE_URL` el conjunto `DJANGO_DB_ENGINE=django.db.backends.postgresql`, `DJANGO_DB_NAME`, `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD`, `DJANGO_DB_HOST` y `DJANGO_DB_PORT`. La contraseña debe seguir siendo un secreto. PostgreSQL debe aceptar conexiones desde el despliegue Vercel y requerir TLS según las instrucciones del proveedor. No dejes `DATABASE_URL` con SQLite: con `DJANGO_DEBUG=false`, SQLite se rechaza explícitamente.

Vercel no ejecuta automáticamente las migraciones de la aplicación; aplícalas contra la base de datos de producción antes del primer despliegue y después de cada cambio de esquema autorizado. El sistema aún conserva una caché local en memoria por defecto: para que los límites de frecuencia funcionen entre instancias Vercel, configura una caché compartida mediante `DJANGO_CACHE_BACKEND` y `DJANGO_CACHE_LOCATION`.

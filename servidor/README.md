# Servidor de Accesos Vasculares

Servidor REST que recibe y almacena las alertas (valoraciones) que envía la
aplicación móvil de accesos vasculares para hemodiálisis.

Hecho con **Django 6.1.2** y **Django REST Framework 3.18.3**, base de datos
**SQLite**.

## Qué hace

La app móvil funciona sin conexión: el enfermero escanea el QR del acceso,
hace el checklist y la app guarda el resultado (semáforo VERDE / AMARILLA /
ROJA) en el teléfono. Cuando hay internet, la app envía esas alertas a este
servidor. El servidor las recibe, las guarda y confirma el recibido para que
la app no las reenvíe.

El servidor **no guarda datos personales del paciente**: solo el código
seudónimo del QR, el nivel de la alerta, la fecha/hora y un comentario. El
vínculo entre el QR y el paciente lo hace el especialista en la historia
clínica.

## La API

| Método | Ruta            | Para qué |
|--------|-----------------|----------|
| GET    | `/api/estado/`  | Comprobar que el servidor responde |
| GET    | `/api/alertas/` | Listar las alertas guardadas |
| POST   | `/api/alertas/` | Registrar una alerta (lo que usa la app) |

### Lo que envía la app (POST /api/alertas/)

```json
{
  "codigo_qr": "FAV1-000123",
  "nivel": "ROJA",
  "fecha_hora_atencion": "2026-11-15T21:40:00-05:00",
  "comentario": "Sangrado activo en el sitio de punción."
}
```

### Lo que responde el servidor

- `201 Created` si la alerta es nueva.
- `200 OK` si ya existía (reintento): **no la duplica** (idempotencia).
- `400 Bad Request` si los datos son inválidos (p. ej. un nivel desconocido).

```json
{
  "id": 1,
  "codigo_qr": "FAV1-000123",
  "nivel": "ROJA",
  "fecha_hora_atencion": "2026-11-15T21:40:00-05:00",
  "comentario": "Sangrado activo en el sitio de punción.",
  "tipo_acceso": "FAV",
  "fecha_recepcion": "2026-11-15T21:58:46-05:00"
}
```

## Cómo correrlo (Windows, PowerShell)

```powershell
# 1. Entrar a la carpeta del servidor
cd ruta\al\servidor

# 2. Crear y activar el entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instalar las dependencias
pip install -r requirements.txt

# 4. Crear la base de datos
python manage.py migrate

# 5. Crear el usuario administrador (te pide usuario y contraseña)
python manage.py createsuperuser

# 6. Arrancar el servidor
python manage.py runserver 0.0.0.0:8000
```

El panel de administración queda en `http://127.0.0.1:8000/admin/`.

## Exponerlo a internet (para que la app llegue desde el celular)

El servidor corre en el PC. Para que la app lo alcance desde fuera se usa
**ngrok**, que crea un túnel HTTPS temporal:

```powershell
ngrok http 8000
```

ngrok da una URL pública (p. ej. `https://algo.ngrok-free.dev`). Esa URL, con
`/api/alertas/` al final, es la que debe estar configurada en la app
(`lib/alerta_sync_service.dart`, campo `endpointAlertas`). Cada vez que ngrok
se reinicia la URL cambia, así que hay que actualizarla.

## Seguridad

- Las credenciales (clave secreta, contraseñas) **no están escritas en el
  código**: se leen de variables de entorno o del archivo `.env`, que no se
  sube a GitHub.
- El usuario administrador se crea con `createsuperuser`, no viene en el
  repositorio.
- La base de datos `db.sqlite3` no se sube (está en `.gitignore`).

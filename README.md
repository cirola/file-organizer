# 📂 file-organizer

> Una herramienta de línea de comandos que **ordena tus carpetas
> automáticamente**: agrupa los archivos por tipo, encuentra duplicados, te
> avisa cuánto espacio podés recuperar y hasta puede vigilar una carpeta y
> ordenar cada archivo nuevo apenas aparece.

---

## 🤔 ¿Qué es esto y para qué sirve?

¿Tu carpeta de **Descargas** (o el Escritorio) es un caos de fotos, PDFs,
instaladores, videos y archivos `.zip` todos mezclados? `file-organizer`
resuelve eso por vos.

Cuando lo ejecutás sobre una carpeta, **mira cada archivo, detecta de qué tipo
es por su extensión** (`.jpg`, `.pdf`, `.mp4`, etc.) y lo mueve a una subcarpeta
ordenada. Por ejemplo, esta carpeta desordenada:

```text
Descargas/
├─ vacaciones.jpg
├─ factura.pdf
├─ instalador.zip
├─ pelicula.mp4
├─ cancion.mp3
└─ factura (copia).pdf      ← ¡un duplicado!
```

se convierte en esto:

```text
Descargas/
├─ Imágenes/
│  └─ vacaciones.jpg
├─ Documentos/
│  ├─ factura.pdf
│  └─ factura (copia).pdf
├─ Comprimidos/
│  └─ instalador.zip
├─ Videos/
│  └─ pelicula.mp4
└─ Audio/
   └─ cancion.mp3
```

Además te avisa que `factura (copia).pdf` es **idéntico** a `factura.pdf` y te
deja decidir qué hacer con el duplicado.

### ¿Para quién es?

- Cualquiera que quiera **mantener ordenadas** sus carpetas sin hacerlo a mano.
- Gente que descarga muchos archivos y pierde tiempo clasificándolos.
- Quien quiera **liberar espacio** eliminando archivos repetidos.

No necesitás saber programar para usarlo: solo escribir comandos sencillos.

### ¿Es seguro? ¿Puede borrar algo sin permiso?

Sí, es seguro, y está diseñado con varias protecciones:

- **Nunca borra nada al organizar**: solo *mueve* archivos a subcarpetas.
- Antes de eliminar duplicados **siempre te pide confirmación**.
- Tiene un modo **`--dry-run`** que te muestra exactamente qué haría… sin tocar
  nada. **Usalo siempre la primera vez.**
- Si dos archivos tienen el mismo nombre, no se pisan: agrega `_1`, `_2`, etc.

---

## 🧠 ¿Cómo funciona por dentro? (en simple)

1. **Escanea** los archivos que están sueltos en la carpeta (no entra en las
   subcarpetas que ya existen, así no desordena lo ya ordenado).
2. Para cada archivo, **mira su extensión** y decide a qué categoría pertenece.
3. **Mueve** el archivo a la subcarpeta de esa categoría (la crea si no existe).
4. Para los duplicados, **calcula una "huella digital" (hash MD5)** de cada
   archivo: si dos huellas coinciden, el contenido es idéntico aunque tengan
   distinto nombre.
5. Al terminar, **genera un reporte** en formato Markdown con todo lo que hizo.

---

## ✨ Lo que puede hacer

| | Función | Para qué sirve |
| --- | --- | --- |
| 📂 | **Organizar por tipo** | Mueve cada archivo a su subcarpeta según la extensión. |
| 🧬 | **Detectar duplicados** | Encuentra archivos idénticos (por hash MD5) y te deja eliminarlos o moverlos. |
| 👀 | **Modo previsualización (`--dry-run`)** | Te muestra qué haría sin mover ni borrar nada. |
| 📝 | **Reportes** | Crea un resumen en Markdown de lo organizado y el espacio liberado. |
| 🔁 | **Modo vigilancia (`watch`)** | Ordena automáticamente cada archivo nuevo que aparezca. |
| 📊 | **Estadísticas** | Te dice cuántos archivos y cuánto espacio hay por categoría. |

---

## 📋 Requisitos previos

Necesitás **Python 3.11 o más nuevo**. Para verificar si lo tenés, abrí una
terminal y escribí:

```bash
python3 --version
```

Si ves algo como `Python 3.11.x` o superior, estás listo. Si no, instalá Python
desde [python.org](https://www.python.org/downloads/) (o con el gestor de
paquetes de tu sistema, p. ej. `sudo apt install python3` en Ubuntu).

---

## 🚀 Instalación paso a paso

### 1. Descargá el proyecto

```bash
git clone https://github.com/cirola/file-organizer.git
cd file-organizer
```

(Si no tenés `git`, podés bajar el ZIP desde GitHub con el botón **Code →
Download ZIP** y descomprimirlo.)

### 2. Creá un "entorno virtual" (recomendado)

Un **entorno virtual** es una cajita aislada donde se instalan las dependencias
del proyecto sin ensuciar el resto de tu sistema. Se crea una sola vez:

```bash
python3 -m venv .venv
```

Y se **activa** cada vez que querés usar la herramienta:

```bash
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows (PowerShell)
```

> Cuando el entorno está activo, vas a ver `(.venv)` al principio de tu línea de
> comandos. Para salir, escribí `deactivate`.

### 3. Instalá la herramienta

```bash
pip install -e .
```

Esto deja disponible el comando **`file-organizer`** en tu terminal. ¡Listo!

### 💡 Atajo opcional: usarlo sin activar el entorno

Si no querés activar el entorno cada vez, podés crear un *alias*. Agregá esta
línea al final de tu archivo `~/.bashrc` (o `~/.zshrc`):

```bash
alias organizar="/ruta/completa/al/proyecto/file-organizer/.venv/bin/file-organizer"
```

Después de reabrir la terminal, podés escribir simplemente
`organizar ~/Downloads --dry-run` desde cualquier lado.

---

## 🟢 Tu primera vez (guía rápida y segura)

```bash
# 1. Ver la ayuda y todos los comandos
file-organizer --help

# 2. PREVISUALIZAR qué pasaría con tus Descargas (NO mueve nada)
file-organizer organize ~/Downloads --dry-run

# 3. Si te convence lo que viste, ejecutarlo de verdad
file-organizer organize ~/Downloads
```

> ⚠️ **Regla de oro:** la primera vez sobre una carpeta importante, corré
> siempre `--dry-run` antes. Vas a ver exactamente qué archivo va a qué carpeta,
> sin riesgo.

Si no indicás ninguna carpeta, se usa `~/Downloads` por defecto.

---

## 📖 Guía de comandos (con ejemplos)

### `organize` — Ordenar una carpeta

Mueve los archivos sueltos a subcarpetas por tipo.

```bash
file-organizer organize ~/Downloads
file-organizer organize ~/Downloads --dry-run    # solo previsualizar
file-organizer organize ~/Downloads --no-report   # sin generar el reporte
```

Salida de ejemplo:

```text
   Archivos organizados
┏━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Categoría   ┃ Archivos ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ Imágenes    │       18 │
│ Documentos  │       12 │
│ Comprimidos │        7 │
└─────────────┴──────────┘
Total: 37 archivos · 312.4 MB

Reporte guardado en /home/usuario/Downloads/reporte-2026-06-08.md
```

### `duplicates` — Encontrar archivos repetidos

Busca archivos con contenido idéntico y te pregunta qué hacer.

```bash
file-organizer duplicates ~/Downloads
```

Cuando los encuentra, te ofrece tres opciones:

- **a)** Eliminar los duplicados (conserva el más reciente).
- **b)** Moverlos a una carpeta `Duplicados/`.
- **c)** Solo listarlos, sin hacer nada.

Para usarlo en scripts (sin que te pregunte) usá `--action`:

```bash
file-organizer duplicates ~/Downloads --action move          # mover sin preguntar
file-organizer duplicates ~/Downloads --action delete --dry-run  # simular borrado
```

> Eliminar es la única acción destructiva, y **siempre pide confirmación**
> (salvo que uses `--dry-run`, que nunca toca nada).

### `stats` — Ver estadísticas

Te muestra cuántos archivos y cuánto espacio ocupa cada categoría.

```bash
file-organizer stats ~/Downloads
```

### `watch` — Vigilancia continua

Deja la herramienta corriendo: cada vez que llega un archivo nuevo a la carpeta,
lo ordena solo. Ideal para tener Descargas siempre prolija.

```bash
file-organizer watch ~/Downloads
```

Se detiene con **Ctrl+C**.

---

## ⚙️ Opciones globales

Estas opciones van **antes** del comando (p. ej. `file-organizer -v organize …`):

| Opción | Qué hace |
| --- | --- |
| `--verbose`, `-v` | Muestra más detalle (lista cada archivo movido). |
| `--no-color` | Salida sin colores (útil al redirigir a un archivo o `grep`). |
| `--config RUTA` | Usa un archivo de configuración JSON personalizado. |

---

## 🗂️ ¿Qué archivos van a cada carpeta?

| Categoría | Extensiones |
| --- | --- |
| **Imágenes** | `.jpg` `.jpeg` `.png` `.gif` `.svg` `.webp` |
| **Documentos** | `.pdf` `.docx` `.xlsx` `.pptx` `.txt` `.csv` |
| **Videos** | `.mp4` `.avi` `.mkv` `.mov` |
| **Audio** | `.mp3` `.wav` `.flac` `.aac` |
| **Código** | `.py` `.js` `.ts` `.html` `.css` `.json` |
| **Comprimidos** | `.zip` `.rar` `.7z` `.tar.gz` |
| **Otros** | Todo lo que no entre en las anteriores. |

> Los archivos que ya están dentro de subcarpetas **no se vuelven a mover**, y
> los archivos ocultos (que empiezan con `.`) se ignoran.

---

## 🎛️ Personalizar las categorías

Podés cambiar qué extensiones van a cada carpeta con un archivo JSON. Por
defecto se busca en `~/.config/file-organizer/config.json`, o podés indicar otra
ruta con `--config`:

```json
{
  "categories": {
    "Imágenes": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".heic"],
    "Documentos": [".pdf", ".docx", ".txt", ".md"],
    "Ebooks": [".epub", ".mobi", ".azw3"]
  },
  "other_category": "Varios",
  "duplicates_dir": "Duplicados"
}
```

```bash
file-organizer organize ~/Downloads --config ./mi-config.json
```

- **`categories`**: el mapeo de categoría → lista de extensiones.
- **`other_category`**: nombre de la carpeta para lo no reconocido (default `Otros`).
- **`duplicates_dir`**: carpeta destino al mover duplicados (default `Duplicados`).

---

## 📝 Reportes

Después de organizar se crea un archivo `reporte-AAAA-MM-DD.md` en la carpeta,
con:

- los archivos movidos (tabla por categoría y detalle),
- los duplicados encontrados,
- el espacio liberado.

Lo podés abrir con cualquier visor de Markdown o editor de texto. Si no lo
querés, usá `--no-report` en el comando `organize`.

---

## ❓ Preguntas frecuentes

**¿Va a borrar mis archivos?**
No, salvo que vos elijas explícitamente eliminar duplicados, y aun así te pide
confirmación. Organizar solo *mueve* archivos.

**Me equivoqué, ¿puedo deshacer la organización?**
No hay un "deshacer" automático, pero como solo se mueven archivos (no se
borran), podés volver a sacarlos de las subcarpetas. Por eso conviene usar
`--dry-run` primero.

**¿Funciona en Windows / Mac / Linux?**
Sí, en los tres. En Windows usá `python` y activá el entorno con
`.venv\Scripts\activate`.

**¿Qué pasa si dos archivos se llaman igual?**
No se pisan: el segundo se guarda como `nombre_1.ext`, el tercero como
`nombre_2.ext`, y así.

**¿Cómo sabe que dos archivos son duplicados?**
Compara su contenido byte a byte usando un hash MD5. El nombre no importa: si el
contenido es idéntico, son duplicados.

**El comando `file-organizer` no se encuentra.**
Asegurate de tener el entorno virtual activado (`source .venv/bin/activate`) o
usá el alias descrito en la instalación.

---

## 🧪 Desarrollo y tests

Si querés contribuir o modificar el proyecto:

```bash
pip install -e ".[dev]"   # instala también las dependencias de desarrollo
pytest                     # corre la batería de tests
```

Los tests crean archivos temporales y verifican que:

- los archivos se muevan a las carpetas correctas,
- se detecten los duplicados (conservando el más reciente),
- el modo `--dry-run` no mueva ni borre nada.

---

## 🏗️ Estructura del proyecto

```text
file-organizer/
├─ file_organizer/
│  ├─ __init__.py
│  ├─ cli.py          # comandos de la terminal (Typer)
│  ├─ organizer.py    # lógica de organización por tipo
│  ├─ duplicates.py   # detección y manejo de duplicados
│  ├─ watcher.py      # modo de vigilancia continua
│  ├─ reporter.py     # generación de reportes en Markdown
│  ├─ config.py       # mapeo de extensiones y configuración
│  └─ utils.py        # utilidades (tamaños legibles, etc.)
├─ tests/             # tests automatizados (pytest)
├─ pyproject.toml     # metadatos e instalación del paquete
├─ requirements.txt   # dependencias
├─ .gitignore
└─ README.md          # este archivo
```

**Tecnologías usadas:** Python 3.11+, [Typer](https://typer.tiangolo.com/) (para
la CLI), [Rich](https://rich.readthedocs.io/) (colores, tablas y barras de
progreso) y [watchdog](https://pypi.org/project/watchdog/) (modo vigilancia).

---

## 📄 Licencia

MIT — podés usarlo, modificarlo y compartirlo libremente.

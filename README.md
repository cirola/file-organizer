# file-organizer

CLI en Python para **organizar archivos automáticamente** por tipo, detectar
duplicados, generar reportes y monitorear una carpeta en tiempo real.

```text
$ file-organizer organize ~/Downloads

  Organizando ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 42/42 0:00:01

        Archivos organizados
  ┏━━━━━━━━━━━━━━┳━━━━━━━━━━┓
  ┃ Categoría    ┃ Archivos ┃
  ┡━━━━━━━━━━━━━━╇━━━━━━━━━━┩
  │ Imágenes     │       18 │
  │ Documentos   │       12 │
  │ Comprimidos  │        7 │
  │ Otros        │        5 │
  └──────────────┴──────────┘
  Total: 42 archivos · 312.4 MB

  Reporte guardado en ~/Downloads/reporte-2026-06-07.md
```

> 💡 _Tip:_ corré siempre primero con `--dry-run` para previsualizar qué se va a
> mover sin tocar nada.

## Características

- 📂 **Organizar por tipo** — mueve cada archivo a una subcarpeta según su extensión.
- 🧬 **Detectar duplicados** — los identifica por hash MD5 y te deja elegir qué hacer.
- 👀 **Dry-run** — previsualiza los cambios sin mover nada.
- 📝 **Reportes Markdown** — resumen de lo organizado, duplicados y espacio liberado.
- 🔁 **Watch mode** — organiza automáticamente cada archivo nuevo que aparezca.
- 📊 **Estadísticas** — desglose por categoría de lo que hay en la carpeta.
- 🎨 Salida con colores, tablas y barras de progreso (Rich), con `--no-color` para pipes.

## Instalación

Requiere **Python 3.11+**.

```bash
# Clonar / entrar al proyecto
cd file-organizer

# (Opcional pero recomendado) crear un entorno virtual
python -m venv .venv
source .venv/bin/activate

# Instalar en modo desarrollo (deja disponible el comando `file-organizer`)
pip install -e .

# …o solo las dependencias
pip install -r requirements.txt
```

## Uso

```bash
# Ver la ayuda y los comandos disponibles
file-organizer --help

# 1) Previsualizar (NO mueve nada, solo muestra)
file-organizer organize ~/Downloads --dry-run

# 2) Si te gusta lo que ves, ejecutar de verdad
file-organizer organize ~/Downloads

# Buscar duplicados (interactivo: te pregunta qué hacer)
file-organizer duplicates ~/Downloads

# Ver estadísticas de la carpeta
file-organizer stats ~/Downloads

# Monitoreo continuo: organiza cada archivo nuevo
file-organizer watch ~/Downloads
```

Si omitís la ruta, se usa `~/Downloads` por defecto.

### Comandos

| Comando | Descripción |
| --- | --- |
| `organize [RUTA]` | Organiza los archivos en subcarpetas por tipo |
| `organize [RUTA] --dry-run` | Previsualiza sin mover nada |
| `duplicates [RUTA]` | Busca duplicados y permite eliminar/mover/listar |
| `watch [RUTA]` | Monitorea la carpeta y organiza archivos nuevos |
| `stats [RUTA]` | Muestra estadísticas por categoría |

### Opciones globales

| Opción | Descripción |
| --- | --- |
| `--verbose`, `-v` | Muestra más detalle (cada archivo movido) |
| `--no-color` | Salida sin colores, ideal para pipes |
| `--config RUTA` | Usa un archivo de configuración JSON personalizado |

El comando `duplicates` acepta además `--action delete|move|list` para usarlo de
forma **no interactiva** (por ejemplo en scripts), y `--dry-run` para simular.

## Categorías y extensiones

| Categoría | Extensiones |
| --- | --- |
| **Imágenes** | `.jpg` `.jpeg` `.png` `.gif` `.svg` `.webp` |
| **Documentos** | `.pdf` `.docx` `.xlsx` `.pptx` `.txt` `.csv` |
| **Videos** | `.mp4` `.avi` `.mkv` `.mov` |
| **Audio** | `.mp3` `.wav` `.flac` `.aac` |
| **Código** | `.py` `.js` `.ts` `.html` `.css` `.json` |
| **Comprimidos** | `.zip` `.rar` `.7z` `.tar.gz` |
| **Otros** | todo lo demás |

> Los archivos que ya están dentro de subcarpetas no se vuelven a mover, y los
> archivos ocultos (que empiezan con `.`) se ignoran.

## Configurar el mapeo de extensiones

Podés sobrescribir las categorías con un archivo JSON. Por defecto se busca en
`~/.config/file-organizer/config.json`, o podés indicar otra ruta con `--config`:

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

- `categories`: reemplaza el mapeo categoría → extensiones.
- `other_category`: nombre de la carpeta para lo no reconocido (default `Otros`).
- `duplicates_dir`: carpeta destino al mover duplicados (default `Duplicados`).

## Reportes

Después de organizar se genera `reporte-YYYY-MM-DD.md` en la carpeta, con:

- archivos movidos (tabla por categoría y detalle),
- duplicados encontrados,
- espacio liberado.

Usá `--no-report` en `organize` si no querés generarlo.

## Desarrollo y tests

```bash
pip install -e ".[dev]"
pytest
```

Los tests crean archivos temporales y verifican que:

- los archivos se muevan a las carpetas correctas,
- se detecten los duplicados (y se conserve el más reciente),
- el modo `--dry-run` no mueva ni borre nada.

## Estructura del proyecto

```text
file-organizer/
├─ file_organizer/
│  ├─ __init__.py
│  ├─ cli.py          # comandos Typer
│  ├─ organizer.py    # lógica de organización
│  ├─ duplicates.py   # detección de duplicados
│  ├─ watcher.py      # watch mode
│  ├─ reporter.py     # generación de reportes
│  ├─ config.py       # mapeo de extensiones, configuración
│  └─ utils.py        # helpers (tamaños legibles)
├─ tests/
│  ├─ conftest.py
│  ├─ test_organizer.py
│  └─ test_duplicates.py
├─ pyproject.toml
├─ requirements.txt
├─ .gitignore
└─ README.md
```

## Licencia

MIT.

cat > ~/rekordbox-toolbox/rekordbox-relocator/README_ES.md << 'EOF'
# Rekordbox Relocator

> Relocaliza tu biblioteca de rekordbox a una nueva carpeta preservando todos tus hot cues, loops, beatgrids y playlists.

**Con amor, Pitnick 💖**

---

## ✨ Características

- 🎯 **Preserva Todo**: Hot cues, memory cues, loops, beatgrids, waveforms, playlists
- 🤖 **Matching Inteligente**: Coincidencia exacta + fuzzy por metadata (artista y título)
- 🎨 **Fácil de Usar**: Interfaz gráfica hermosa o CLI potente
- 🔒 **Seguro**: Múltiples backups automáticos, modo dry-run
- 🆓 **Open Source**: Licencia MIT

---

## 🎬 Caso de Uso

Perfecto para DJs que necesitan:
- Migrar de iTunes AAC/M4A → AIFF/WAV profesional
- Mover biblioteca a disco externo
- Reorganizar carpetas de música
- Cambiar entre formatos de archivo

**Sin perder años de trabajo de preparación (cues, loops, playlists).**

---

## 📥 Descarga

### Opción 1: App Lista para Usar (Más Fácil)

Descarga el `.app` más reciente desde [Releases](https://github.com/djpitnick/rekordbox-relocator/releases):

1. Descarga `Rekordbox.Relocator.app.zip`
2. Descomprime
3. Click derecho → Abrir (solo la primera vez, para evitar seguridad de macOS)
4. Usa la interfaz gráfica

### Opción 2: Ejecutar desde el Código
```bash
# Clonar repositorio
git clone https://github.com/djpitnick/rekordbox-relocator.git
cd rekordbox-relocator

# Configuración inicial (instala dependencias y tkinter si hace falta)
./setup.sh

# Ejecutar GUI
python3 relocator_gui.py

# O CLI
python3 relocator.py --help
```

#### ¿Por qué `./setup.sh`?

La GUI usa **tkinter**, el toolkit gráfico incluido en Python. A diferencia de las dependencias normales, tkinter **no se instala con pip** — debe compilarse dentro de Python cuando se instala Python.

Muchas instalaciones de Python en macOS (especialmente **pyenv** y **Homebrew**) se compilan sin tkinter. Eso provoca `ModuleNotFoundError: No module named '_tkinter'` aunque todo lo demás esté instalado.

`./setup.sh` corrige esto para **tu `python3` actual**, para que la GUI y la CLI usen **la misma versión de Python**. Detecta el Python subyacente incluso dentro de un entorno virtual (por ejemplo, un `venv` creado con pyenv), instala las dependencias del proyecto y reconstruye o corrige ese Python para incluir tkinter si hace falta. Solo hay que ejecutarlo una vez.

---

## 🚀 Inicio Rápido

### Prerequisitos

- macOS 12+ (Monterey o posterior)
- rekordbox 7.x
- [Homebrew](https://brew.sh)
- sqlcipher: `brew install sqlcipher`

### Paso 1: Probar la Clave de la Base de Datos

Primero, verifica si la clave universal funciona para ti:
```bash
./test_key.sh
```

**Si funciona**: ✅ ¡Estás listo!  
**Si falla**: ⚠️ Necesitas extraer tu clave personal (ver abajo)

### Paso 2: Extraer Clave (si es necesario)

Si la clave universal no funcionó:
```bash
./extract_key.sh
```

Sigue las instrucciones para deshabilitar temporalmente SIP y extraer tu clave. [Guía detallada aquí](docs/KEY-EXTRACTION.md).

### Paso 3: Ejecutar Relocator

**GUI (Recomendado):**
```bash
python3 relocator_gui.py
```

O doble-click en `Rekordbox Relocator.app`

**CLI:**
```bash
python3 relocator.py \
  --current-folder "/ruta/a/ubicacion/actual" \
  --new-folder "/ruta/a/ubicacion/nueva"
```

### Paso 4: Analizar en rekordbox

1. Abre rekordbox
2. Selecciona todos los tracks relocalizados
3. Click derecho → Analizar
4. Espera a que termine

**¡Listo! Tus cues, loops y playlists están preservados.** 🎉

---

## 📖 Cómo Funciona

1. **Escanea** tu nueva carpeta en busca de archivos de audio y extrae metadata
2. **Matchea** tracks de la base de datos de rekordbox por artista + título
3. **Actualiza** las rutas de archivos en la base de datos
4. **Reinicia** flags de análisis para que rekordbox re-analice con el formato correcto
5. **Preserva** todos los cues, loops y playlists (almacenados por separado en la base de datos)

### Lógica de Matching

- **Match Exacto**: Artista y título coinciden exactamente → Auto-actualiza
- **Match Parcial**: Coincidencia fuzzy (maneja "feat.", remixes, etc.) → Pide confirmación
- **Sin Match**: Track se omite

---

## 🎯 Ejemplos

### Ejemplo 1: iTunes → Nueva biblioteca
```bash
python3 relocator.py \
  --current-folder "/Users/tu/Music/Music/Media.localized/Music" \
  --new-folder "/Users/tu/Music/Pro"
```

### Ejemplo 2: Reorganizar Biblioteca
```bash
python3 relocator.py \
  --current-folder "/Volumes/DiscoViejo/Musica DJ" \
  --new-folder "/Volumes/DiscoNuevo/Musica"
```

### Ejemplo 3: Dry Run (Solo Vista Previa)
```bash
python3 relocator.py \
  --current-folder "/ruta/vieja" \
  --new-folder "/ruta/nueva" \
  --dry-run
```

---

## ⚙️ Uso Avanzado

### Opciones CLI
```bash
python3 relocator.py --help

Opciones:
  --current-folder PATH   Ruta de carpeta actual en rekordbox (requerido)
  --new-folder PATH       Ruta de carpeta nueva con archivos relocalizados (requerido)
  --dry-run              Vista previa de cambios sin actualizar base de datos
```

## 🔐 Encriptación de Base de Datos

rekordbox 7 usa SQLCipher para encriptar su base de datos. Esta herramienta:

1. **Prueba** si la clave universal funciona
2. **Extrae** tu clave personal si es necesario (requiere deshabilitar SIP temporalmente)
3. **Desencripta** base de datos → Actualiza rutas → **Re-encripta**

Tu base de datos **nunca queda desencriptada**. Se crean múltiples backups automáticos.

---

## 🛟 Solución de Problemas

### "Failed to decrypt database"

**Solución**: Ejecuta `./extract_key.sh` para obtener tu clave de encriptación personal.

### "rekordbox is currently running"

**Solución**: Cierra rekordbox completamente antes de ejecutar la herramienta.

### "No matches found"

**Posibles causas**:
- Los archivos no tienen metadata adecuada (tags de artista + título)
- La metadata no coincide con lo que está en rekordbox
- Los archivos están en la carpeta incorrecta

**Solución**: Verifica la metadata de archivos con una herramienta como [MusicBrainz Picard](https://picard.musicbrainz.org/).

### Advertencia de Seguridad de macOS

Al abrir el `.app` por primera vez:

1. Click derecho → Abrir (no doble-click)
2. Haz click en "Abrir" en el diálogo de seguridad

O elimina la cuarentena:
```bash
xattr -d com.apple.quarantine "Rekordbox Relocator.app"
```

---

## 🤝 Contribuir

¡Contribuciones bienvenidas! Por favor:

1. Haz fork del repositorio
2. Crea una rama de feature
3. Envía un pull request

### Configuración de Desarrollo
```bash
git clone https://github.com/djpitnick/rekordbox-relocator.git
cd rekordbox-relocator

# Instalar dependencias de desarrollo
pip3 install -r requirements.txt

# Ejecutar tests (si los añades)
pytest
```

---

## 📊 Reportes de la Comunidad

Ayúdanos a entender si la clave universal funciona en diferentes versiones de rekordbox:

**Si la clave funciona para ti**, reporta aquí:  
✅ FUNCIONA - rekordbox [versión] - macOS [versión]

**Si no funciona**, reporta aquí:  
❌ NO FUNCIONA - rekordbox [versión] - macOS [versión]

[Reportar en Discussions](https://github.com/djpitnick/rekordbox-relocator/discussions)

---

## 📝 Licencia

Licencia MIT - ver archivo [LICENSE](LICENSE).

---

## 💖 Créditos

Creado con amor por [@djpitnick](https://github.com/djpitnick)

Sígueme en Instagram: [@djpitnick](https://www.instagram.com/djpitnick/)

---

## ⚠️ Disclaimer

Esta herramienta modifica tu base de datos de rekordbox. Aunque crea backups automáticos y ha sido exhaustivamente probada, **siempre haz backup de tu biblioteca de rekordbox** antes de usar herramientas de terceros.

El autor no se hace responsable por pérdida de datos. Úsalo bajo tu propio riesgo.

---

## 🙏 Apoyo

Si esta herramienta te ahorró horas de trabajo, considera:

- ⭐ Darle estrella a este repositorio
- 🐛 [Reportar issues](https://github.com/djpitnick/rekordbox-relocator/issues)
- 💬 Compartir con otros DJs
- 📸 Etiquetar a [@djpitnick](https://www.instagram.com/djpitnick/) en Instagram

---

**Hecho con 💖 para la comunidad de DJs**
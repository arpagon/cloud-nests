[Nidos de nube](../../README.es.md) · [English](../en/films.md) · **Español** · [Português (Brasil)](../pt/films.md)

# Videos y tráiler

En el tutorial y el anuncio, el texto aparece en pantalla. Solo se oyen efectos de sonido originales, sin voces ni música. Pueden leer las transcripciones sin reproductor. Los archivos VTT indican los sonidos y pueden repetir el texto de pantalla.

<a name="first-move"></a>

## Primera jugada · 01:00

Usen la misión de Rana y Gato. Empiecen arriba a la izquierda en el jardín superior. B planta Viento y A sigue recto hasta Hoja. Cualquiera puede señalar Sol en línea recta o Gota en diagonal hacia abajo. Solo A puede plantar Sol y solo B puede plantar Gota. En 02:12 A recupera Sol. No podía retirar Hoja en vez de Sol: estaba en el medio.

[Jugar paso a paso](play.md#first-move) · [Manual y piezas](release.md) · [Transcripción](../../media/text/es/cloud-nests-es-tutorial.txt)

Los dos videos opcionales se ofrecen como fuentes editables con carteles y textos accesibles. El manual tiene prioridad.

## ¿De quién es la semilla? · 00:25

El video vertical amplía tres columnas del tablero real. Fíjense en el borde oscuro de la semilla que se retira y en la otra que llega.

`cloud-nests-es-spot.mp4` · [Cartel](../../media/posters/cloud-nests-es-spot.png) · [Transcripción](../../media/text/es/cloud-nests-es-spot.txt) · [Subtítulos](../../media/text/es/cloud-nests-es-spot.vtt) · [Capítulos](../../media/text/es/cloud-nests-es-spot.chapters.vtt)

[Cómo jugar](#first-move) · [Manual](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-es-manual-letter.pdf) · [Piezas](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-es-components-a4.pdf)

## Cómo jugar · 03:53

Los siete capítulos van del dibujo en papel común a una misión completa y las demás islas. Solo señalen en el dibujo. Jueguen en el tablero normal de Flor.

`cloud-nests-es-tutorial.mp4` · [Cartel](../../media/posters/cloud-nests-es-tutorial.png) · [Transcripción](../../media/text/es/cloud-nests-es-tutorial.txt) · [Subtítulos](../../media/text/es/cloud-nests-es-tutorial.vtt) · [Capítulos](../../media/text/es/cloud-nests-es-tutorial.chapters.vtt)

<a name="trailer"></a>

## El segundo golpe · 00:48

En el tráiler, seis amigos y cuatro jardineros buscan el camino a casa. El máster de 48 segundos incluye audio y subtítulos en español, inglés y portugués de Brasil, además de una pista de música y efectos sin diálogos.

[Descargar el tráiler oficial: *El segundo golpe*](https://github.com/arpagon/cloud-nests/releases/download/trailer-v1/the-second-knock.mp4) · MP4 · 20,4 MB

En el reproductor, elige español (audio predeterminado), inglés o portugués de Brasil. Para escuchar solo música y efectos, selecciona la cuarta pista de audio. El título en pantalla permanece en español.

El tráiler incluye imágenes generadas con IA (MiniMax H3), voces sintéticas y música generada con IA. Se distribuye por separado. Ni la licencia CC BY 4.0 del juego ni la licencia MIT del código otorgan derechos para reutilizar o redistribuir esta película. [Derechos del tráiler](rights.md#trailer)

Las instrucciones de producción solo cubren el anuncio y el tutorial.

## Producción opcional

Desde la raíz del repositorio, usen el entorno de desarrollo con versiones fijadas. Solo para el corto: Node 26.5, npm 11, HyperFrames 0.9.13 y Chrome Headless Shell instalado localmente (probado con 152.0.7977.30). Instalen las dependencias y el navegador antes de desconectarse. Ambos videos usan FFmpeg y ffprobe (probados con 8.0.1, libx264 y AAC). No necesitan servicios remotos, GPU, grabaciones de voz ni imágenes externas.

```sh
uv sync --locked
npm ci --prefix media --ignore-scripts --no-audit --no-fund
.venv/bin/python media/build.py
.venv/bin/python media/check.py
```

Para generar solo el tutorial, omitan npm y ejecuten `.venv/bin/python media/build.py es tutorial`. Los videos y las listas SHA-256 separadas de fuentes y archivos finales quedan en `build/films/`. Tras editar los guiones traducidos o los dibujos, vuelvan a generar los carteles y textos del repositorio con `.venv/bin/python media/build.py --refresh`.

Se comprueban jugadas legales, decodificación, tiempos, subtítulos, capítulos, muestras de imagen, sonoridad y picos. La codificación varía según el sistema. Antes de distribuir, confirmen los derechos, revisen el ritmo con hablantes fluidos, vean los videos en un teléfono real con y sin sonido y sigan el tutorial con el juego impreso. Faltan estas pruebas humanas.

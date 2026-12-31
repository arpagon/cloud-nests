[Nidos de nube](../../README.es.md) · [English](../en/development.md) · **Español** · [Português (Brasil)](../pt/development.md)

# Generar el juego

Para jugar, usen las [dos descargas](../../README.es.md). Para editar el juego, instalen **uv** y ejecuten estos comandos desde la raíz del repositorio. El proyecto usa Python 3.14.4. La preparación inicial puede necesitar conexión a internet.

```sh
uv sync --frozen
uv run python -m coop --lang es build
uv run python -m coop --lang es check
uv run python -m unittest
uv run ruff check src tests
```

En `dist/` busquen `cloud-nests-es-manual-letter.pdf` y `cloud-nests-es-components-a4.pdf`. Repitan **tanto** la generación como la verificación con `--lang en` y `--lang pt`. Los [videos](films.md) van por separado. No son necesarios para generar el juego ni para jugar.

## Dónde editar

- [Reglas](../../src/coop/engine.py) y [misiones](../../spec/garden.json): comprueben quién puede actuar, las reservas, las estrellas, los puentes, la poda y la regla de equilibrio de Copo. Conserven los identificadores.
- [Impresión](../../spec/manufacturing.json): orden de hojas, soportes, cortes y posiciones. Se mide en milímetros desde la esquina superior izquierda. Mantengan las cartas separadas de los paneles.
- [Archivos de idioma](../../locales/): conserven las mismas claves y marcadores de sustitución en `en`, `es` (es-419) y `pt` (pt-BR). No usen otro idioma para cubrir textos faltantes. Editen frases completas, no los PDF.

Revisen cada página modificada a tamaño real. Comprueben saltos de línea, símbolos, recortes, uniones y contraste. Una revisión digital no sustituye el [taller físico](workshop.md). [Guía para colaborar](contributing.md).

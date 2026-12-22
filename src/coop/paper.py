"""Internal one-page cut-and-move kit for the three original pilot hypotheses."""

from pathlib import Path
from math import pi, cos, sin
from .render import canvas, begin, line, dot, icon, text, INK, WHITE, SOFT
from . import art
from .prototypes import PAIRS, VINE, opening


def paper(out="proofs/pilot-kits.pdf"):
    path = Path(out)
    path.parent.mkdir(exist_ok=True, parents=True)
    art.GRAY = True
    c = canvas(path, 215.9, 279.4)
    begin(c, 279.4)
    text(c, 17, 23, "Pruebas de mesa   /   Tres ideas", 7, "Heavy")
    text(
        c,
        17,
        33,
        "Uso interno. Recorta las fichas de abajo. Cada símbolo pertenece a una sola persona.",
        3.8,
    )
    text(c, 17, 48, "Jardín   /   Haz crecer las dos puntas desde el centro.", 4.3, "Heavy")
    line(c, 27, 67, 188, 67, 0.8)
    for i, k in enumerate(VINE):
        x = 27 + 23 * i
        dot(c, x, 67, 10, WHITE, INK)
        icon(c, "role", k, x, 67, 6.8)
    line(c, 107.5, 53, 107.5, 81, 1)
    text(
        c,
        17,
        90,
        "Planta una ficha contigua del mismo dibujo. Puedes quitar la última de tu lado.",
        3.65,
    )
    text(c, 17, 108, "Puntadas   /   Destapa las luces.", 4.1, "Heavy")
    text(c, 114, 108, "Marea   /   Ordena los botones.", 4.1, "Heavy")

    def lamp(i):
        a = pi * (i - 2) / 4
        return 61 + 32 * cos(a), 154 + 32 * sin(a)

    for i in range(8):
        x, y = lamp(i)
        u, v = lamp(i + 1)
        line(c, x, y, u, v, 0.7)
        icon(
            c, "role", ((i + 1) // 2) % 4, 61 + 0.7 * (x + u - 122), 154 + 0.7 * (y + v - 308), 5.3
        )
    for i in range(8):
        dot(c, *lamp(i), 9, WHITE, INK)
        text(c, lamp(i)[0], lamp(i)[1] + 1.4, str(i), 4, "Bold", align="center")

    def button(i):
        return 138 + (i % 2) * 38, 135 + (i // 2) * 38

    for i, (a, b) in enumerate(PAIRS):
        x, y = button(a)
        u, v = button(b)
        line(c, x, y, u, v)
        icon(c, "role", i, (x + u) / 2, (y + v) / 2, 5)
    for i in range(4):
        dot(c, *button(i), 10, WHITE, INK)
        text(c, button(i)[0], button(i)[1] + 1.5, str(i), 5, "Bold", align="center")
    text(c, 17, 204, "Elige un hilo: cambia sus dos luces.", 3.65)
    text(c, 114, 204, "Cambia la pareja de tu línea.", 3.65)
    text(c, 17, 212, "Cubre las claras y destapa las tapadas.", 3.65)
    text(c, 114, 212, "Lee por filas: termina en 0 1 / 2 3.", 3.65)
    line(c, 16, 222, 199, 222, 0.4, INK, (2, 2))
    for i, k in enumerate(VINE):
        x = 27 + i * 23
        dot(c, x, 235, 8.5, SOFT, INK)
        icon(c, "role", k, x, 235, 5.7)
        if i < 4:
            dot(c, x, 255, 8.5, SOFT, INK)
            text(c, x, 257, str(i), 6, "Bold", align="center")
    text(c, 114, 249, "Para Marea empieza así:", 3.7)
    t = opening("tide", 0)
    text(c, 114, 259, f"{t[0]}   {t[1]}   /   {t[2]}   {t[3]}", 5, "Heavy")
    c.showPage()
    c.save()
    art.GRAY = False


if __name__ == "__main__":
    paper()

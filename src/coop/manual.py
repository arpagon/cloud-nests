"""Spanish adult guide, with data-derived examples and physical assembly diagrams."""

from reportlab.pdfbase.pdfmetrics import stringWidth
from .render import (
    canvas,
    begin,
    rect,
    line,
    dot,
    arrow,
    icon,
    text,
    cal,
    guide,
    mission,
    INK,
    PAPER,
    WHITE,
    SOFT,
    TEAL,
)
from .schema import setup
from .illustrations import place

W, H = 215.9, 279.4
NAMES = ("Sol", "Gota", "Hoja", "Viento")
WORLDS = ("Flor", "Hongo", "Luna", "Copo")
ANIMALS = ("búho", "conejo", "rana", "zorro", "pingüino", "gato")


def wrap(c, x, y, w, s, size=4.1, font="Lato", lead=5.65):
    part = ""
    for word in s.split():
        new = (part + " " + word).strip()
        if stringWidth(new, font, size) > w:
            if not part:
                raise ValueError(word)
            text(c, x, y, part, size, font)
            y += lead
            part = word
        else:
            part = new
    text(c, x, y, part, size, font)
    return y + lead


def head(c, section, title):
    begin(c, H)
    text(c, 16, 21, "NIDOS DE NUBE    /    " + section.upper(), 3.45, "Heavy", TEAL)
    text(c, 16, 35, title, 9, "Heavy")
    line(c, 16, 41, 199, 41, 0.56)
    icon(c, "role", (c.getPageNumber() - 1) % 4, 191, 27, 7.5)


def end(c):
    line(c, 16, 256, 199, 256, 0.3)
    text(c, 16, 263, "NIDOS DE NUBE     /     PROTOTIPO FAMILIAR     •     01", 2.9, "Bold", TEAL)
    text(c, 199, 263, str(c.getPageNumber()).zfill(2), 3.5, "Heavy", align="right")
    c.showPage()


def note(c, y, title, body, x=16, w=182):
    text(c, x, y, title, 5.3, "Heavy", TEAL)
    return wrap(c, x, y + 7, w, body) + 4


def page(c, section, title, entries, y=52):
    head(c, section, title)
    for label, body in entries:
        y = note(c, y, label, body)
    assert y < 261, (title, y)
    end(c)


def cover(c):
    begin(c, H)
    rect(c, 16, 16, 183, 156, 12, PAPER, INK, 0.7)
    text(c, 107.5, 30, "UN JARDÍN COOPERATIVO   /   GUÍA DE FAMILIA", 3.8, "Heavy", TEAL, "center")
    text(c, 107.5, 52, "Nidos de nube", 17, "Heavy", align="center")
    if not place(c, "tree"):
        icon(c, "tree", None, 107.5, 104, 43)
    for j in range(4):
        if not place(c, f"guardian-{j}"):
            icon(c, "guardian", j, 44 if j < 2 else 171, 80 + 48 * (j % 2), 17)
    text(
        c,
        107.5,
        161,
        "Desde 5 años     •     2 a 4 personas     •     15–25 min previstos",
        4.3,
        "Bold",
        align="center",
    )
    wrap(
        c,
        17,
        185,
        180,
        "Esta noche el árbol se mudó de nube y seis amigos se quedaron sin camino a casa. ¿Por dónde puede trepar una rama? Cada vez que una mano pone una semilla, otra puede descubrir una salida.",
        4.65,
        "Bold",
        6.2,
    )
    cal(c, 20, 238)
    cal(c, 197, 202, True)
    text(c, 20, 230, "50 mm", 3.7, "Bold")
    wrap(
        c,
        82,
        218,
        108,
        "Manual: carta normal. Piezas: A4 adhesivo brillante. Imprime al 100 %, sin ajustar. Mide ambas barras de esta hoja y de la primera A4: deben medir 50 mm en los dos sentidos.",
        3.7,
        "Lato",
        5,
    )
    end(c)


def start(c):
    head(c, "Jugar hoy", "La primera rama")
    for j, n in enumerate(NAMES):
        x = 37 + 47 * j
        icon(c, "guardian", j, x, 64, 17)
        icon(c, "role", j, x, 90, 7)
        text(c, x, 104, n, 4.45, "Heavy", align="center")
    y = note(
        c,
        119,
        "1   ¿Todo por construir? Ve primero a las páginas 3–5.",
        "Con las piezas listas, reúne las cuatro esquinas de Flor con el libro abierto y pon los seis amigos en sus retratos. Las flechas miran a la derecha. No uses cartas aún. En esta cara los puntos negros muestran una ruta posible, no la única.",
    )
    y = note(
        c,
        y + 2,
        "2   Reparte los cuatro poderes.",
        "En orden de la ilustración, entrega una loseta a cada persona en círculo y sigue hasta repartir las cuatro. Cada poder recibe su jardinero y cuatro semillas del mismo dibujo. Deja el resto fuera de juego.",
    )
    y = note(
        c,
        y + 2,
        "3   Busquen los dos soles con punto.",
        "Hay uno en cada jardín, junto a las flechas. Sol pone una semilla en uno de ellos. ¿Quién ve el siguiente punto conectado hacia la derecha? Sigan las pistas de ambos jardines, en el orden que quieran.",
    )
    y = note(
        c,
        y + 2,
        "4   ¡La rana y el gato ya pueden volver!",
        "Cuando cada rama llegue a su estrella, lleven a esos dos amigos al árbol. Pueden terminar aquí, probar las lecciones de las páginas 9–10 o pasar a las tres cartas de una partida completa.",
    )
    assert y < 261, y
    end(c)


def materials(c):
    page(
        c,
        "Taller  1 / 3",
        "Antes de cortar",
        [
            (
                "La mesa de trabajo",
                "Solo una persona adulta corta, marca los dobleces y abre las ranuras. Usa regla, lápiz, tijeras, base de corte, cúter y cinta removible. Mantén las piezas pequeñas lejos de menores de tres años y descarta bordes afilados.",
            ),
            (
                "Dos trabajos de impresión",
                "Manual en carta normal de 75–90 g/m², a una o dos caras. Piezas: 34 hojas A4 de adhesivo glossy de hoja completa compatible con tu impresora, solo por el lado brillante. Comprueba el grosor con el protector incluido. No uses impresión sin bordes ni ajustes automáticos.",
            ),
            (
                "Prueba corta antes de gastar adhesivo",
                "Imprime la página 1 de piezas en A4 común. Sus barras vertical y horizontal deben medir 49,5–50,5 mm; verifica también el manual. Si se recortan marcas, revisa papel y escala. No reduzcas el diseño. Prueba unión y dorso con A4 1, 2 y 18; figuras, semillas y poderes con 33–34.",
            ),
            (
                "Soportes",
                "Calcula 20 cartones A4 de 1–1,5 mm: 16 para cuadrados de 18 × 18 cm, uno para dos árboles de 88 × 98 mm y tres para discos, poderes, pista y marcador. Suma cuatro cartulinas A4 opacas para 28 cartas de 84 × 63 mm (2 × 4 por hoja) y una flexible para diez tiras de 22 × 86 mm.",
            ),
            (
                "Qué entrega cada hoja A4",
                "1–28: un panel y las dos caras de una carta. 29–32: un panel y diez discos. 33: dos medios árboles, seis figuras y pista. 34: cuatro figuras, cuatro poderes, doce discos y marcador del árbol. Hay 12 semillas por símbolo y 4 estrellas.",
            ),
            (
                "Antes de despegar",
                "Deja secar según el fabricante. Separa cada pieza con su protector y un margen exterior. Las rayitas de esquina señalan el corte final: únelas con la regla. Corta los discos por el círculo exterior. Solo en los cuatro discos de estrella puedes vaciar el cuadrado central para ver el símbolo del tablero. Si no, levanta el disco para mirar.",
            ),
        ],
    )


def mounting(c):
    head(c, "Taller  2 / 3", "Cuatro islas de dos caras")
    for x, start, tag in [(26, 1, "Flor • juego"), (132, 17, "Flor • escuela")]:
        for i in range(4):
            a = x + i % 2 * 27
            b = 52 + i // 2 * 27
            rect(c, a, b, 26, 26, 1, SOFT, INK)
            text(c, a + 13, b + 15, str(i + start), 6, "Heavy", align="center")
            arrow(c, a + 21, b + 9, a + 21, b + 3, 0.4)
        text(c, x + 26.5, 113, tag, 3.95, "Bold", align="center")
    arrow(c, 89, 78, 123, 78)
    text(c, 106, 71, "Gira", 4, "Bold", align="center")
    y = note(
        c,
        126,
        "La flecha del pie apunta al borde superior. Márcalo.",
        "Antes de separar las tiras, anota el número y la orientación. Ordena de izquierda a derecha, primero arriba y luego abajo. Flor: 1–4. Hongo: 5–8. Luna: 9–12. Copo: 13–16. Sus escuelas son 17–20, 21–24, 25–28 y 29–32, respectivamente.",
    )
    y = note(
        c,
        y,
        "El dorso cambia de lado, no de orientación.",
        "Gira cada cartón como la página de un libro. Pega detrás la página que indica «Reverso»: 1 con 18, 2 con 17, 3 con 20 y 4 con 19. Nunca inviertas el dibujo. Voltea el conjunto y comprueba el orden del ejemplo.",
    )
    y = note(
        c,
        y,
        "Apoya, despega, alisa y recorta.",
        "Prueba en seco contra una esquina recta. Usa las marcas para alinear el cartón. Levanta solo una franja del protector y alisa del centro hacia fuera a medida que lo retiras. Recorta el sobrante al ras. Sin cola adicional. Une los paneles por debajo con cinta removible o júntalos sin huecos.",
    )
    y = note(
        c,
        y,
        "Las cartas usan el mismo método.",
        "La tira de cada hoja lleva una cara y su dorso del árbol. Alinea ambas con la misma escuadra sobre un único soporte opaco. La cubierta común no debe delatar qué misión es. Redondea las puntas por igual.",
    )
    assert y < 261, y
    end(c)


def stands(c):
    head(c, "Taller  3 / 3", "De plano a pequeño bosque")
    for x in [20, 60]:
        rect(c, x, 52, 32, 37, 1, SOFT, INK)
        icon(c, "tree", None, x + 16, 70, 14)
        line(c, x + 16, 52 if x == 20 else 89, x + 16, 70.5, 0.75)
    arrow(c, 99, 70, 112, 70)
    line(c, 120, 70, 146, 70, 1)
    line(c, 133, 57, 133, 83, 1)
    line(c, 161, 86, 174, 53, 0.8)
    line(c, 174, 53, 187, 86, 0.8)
    line(c, 161, 86, 187, 86, 0.8)
    # Folded foot profile plus flat strip: 11 + 32 + 32 + 11 mm.
    rect(c, 153, 90, 43, 5, 0, WHITE, INK, 0.23)
    for fold in (11, 43, 75):
        line(c, 153 + fold / 2, 90, 153 + fold / 2, 95, 0.28, INK, (0.8, 0.6))
    for x, label in [(56, "Ranuras opuestas"), (133, "Desde arriba"), (174, "Perfil")]:
        text(c, x, 99, label, 3.6, "Bold", align="center")
    y = note(
        c,
        112,
        "El árbol de la nube",
        "Pega cada mitad a un cartón firme distinto. Desde el borde indicado abre una ranura de 49 mm en cada mitad, una desde arriba y otra desde abajo. Ajusta el ancho al grosor real de la otra pieza: prueba primero en un recorte. Encájalas en cruz sin forzar. El árbol va al lado del tablero, no sobre los caminos.",
    )
    y = note(
        c,
        y,
        "Diez figuras de pie",
        "Pega cada tira a cartulina fina. Marca sin cortar las tres líneas de puntos a 11, 43 y 75 mm del extremo. Dobla por el centro con las caras hacia fuera y mete los pies hacia dentro. Une los dos pies por debajo con cinta: la base mide 22 × 22 mm. Las rayas cortas de los pies quedan abajo.",
    )
    y = note(
        c,
        y,
        "Controla el resultado",
        "La pista mide 150 × 34 mm, cada poder 48 × 48 mm, cada ficha redonda 26 mm de diámetro. El tablero mide 36 × 36 cm. Comprueba una unión: las líneas deben coincidir con un desvío máximo de 1 mm. Revisa reflejos, estabilidad y acceso a las casillas desde todas las sillas.",
    )
    y = note(
        c,
        y,
        "Al día siguiente",
        "Busca burbujas, tinta que manche, esquinas despegadas o dobleces rotos. Guarda los paneles planos por isla y los discos separados por dibujo. Desmonta el árbol sin tirar de sus ramas. Si una pieza se daña, reimprime solo su página.",
    )
    assert y < 261, y
    end(c)


def rules(c):
    head(c, "Reglas  1 / 3", "Elige una isla")
    desc = [
        ("Flor", "Dos llegadas. Empieza aquí.", "5 cartas"),
        ("Hongo", "Una parada en el jardín superior.", "5 cartas"),
        ("Luna", "Una parada en cada jardín.", "8 cartas"),
        ("Copo", "Dos paradas y ramas a la par.", "8 cartas"),
    ]
    for j, (label, body, num) in enumerate(desc):
        y = 56 + 24 * j
        icon(c, "world", j, 29, y, 10)
        text(c, 46, y - 2, label + "   /   " + num, 4.7, "Heavy")
        text(c, 46, y + 5, body, 4.1)
    y = note(
        c,
        150,
        "Prepara tres misiones",
        "Elige la cara sin libro. Busca las cartas con el mismo emblema de isla, mézclalas y toma tres sin mirar. Las otras dos cartas especiales son la ayuda de los cuatro jardineros y la fiesta de los seis amigos. Reserva la fiesta para el final.",
    )
    y = note(
        c,
        y,
        "¿Quién cuida cada semilla?",
        "Reparte como en la página 2. Con dos personas: Sol y Hoja, Gota y Viento. Con tres: Sol y Viento, Gota, Hoja. Con cuatro: un poder por persona. Cada poder empieza cada misión con cuatro semillas, nunca con las doce. Separa tres lotes de dieciséis antes de jugar.",
    )
    y = note(
        c,
        y,
        "Deja los caminos a la vista",
        "Pon los seis amigos en sus retratos a la derecha. Jardineros junto a sus poderes. El marcador del árbol empieza en la hoja de la pista. Deja a mano las cuatro estrellas. Voltea la primera carta y gírala hasta que la isla quede arriba.",
    )
    assert y < 261, y
    end(c)
    head(c, "Reglas  2 / 3", "La carta es un mapa")
    c.saveState()
    c.translate(17, 50)
    mission(c, setup(10).board, setup(10).target)
    c.restoreState()
    wrap(
        c,
        108,
        57,
        87,
        "Ejemplo de Luna. Arriba: busca la estrella en la fila alta de la tercera columna y termina junto al búho. Abajo: pasa por la fila central de la tercera columna y acaba junto al zorro. Las dos ramas pueden empezar a la vez.",
        4.15,
        "Lato",
        5.75,
    )
    y = note(
        c,
        122,
        "Cada punto de la carta es una casilla.",
        "Copia las estrellas de la carta al tablero. Las dos finales indican a quién visitar. En la tercera columna puede haber otra estrella por jardín. Son paradas obligatorias: en esa columna solo se puede ocupar la casilla marcada. Los demás puntos no son pasos obligatorios.",
    )
    y = note(
        c,
        y,
        "Una semilla por columna y por jardín.",
        "En cada jardín elige cualquiera de las tres flechas para empezar. Después crece desde la última semilla hacia la columna inmediata de la derecha por una línea recta o diagonal. Los trazos discontinuos también son caminos. No saltes, no te muevas verticalmente ni cruces de jardín.",
    )
    y = note(
        c,
        y,
        "Se puede señalar cualquier idea.",
        "Solo quien tiene el poder de una casilla pone allí su semilla. Mira por la ventana de la estrella o levántala. Al plantar, deja esa estrella junto a la carta. Si podas allí, devuélvela al tablero. Si no quedan semillas de ese tipo, busquen otra ruta o poden.",
    )
    y = note(
        c,
        y,
        "Solo en Copo: crezcan a la par.",
        "Tras cada acción, una rama puede llevar como máximo una semilla de ventaja. Si una sobresale, alarguen la corta o poden la larga. Si están iguales, elijan cualquiera. No hace falta contar: comparen las puntas.",
    )
    assert y < 261, y
    end(c)
    page(
        c,
        "Reglas  3 / 3",
        "Cuando se cruzan dos ideas",
        [
            (
                "Sin turnos ni carreras",
                "Hablen y señalen cuando quieran. Cada cual decide sobre sus poderes. Dos manos pueden trabajar en jardines diferentes si ambas acciones siguen siendo válidas. En Copo resuelvan de una en una. Si las ramas están iguales, no vale alargar una y podar la otra a la vez: quedarían a dos de distancia.",
            ),
            (
                "Dos planes para una punta",
                "Paren las manos y escuchen. Elijan quién recibe la primera invitación. Después de cada acción, la siguiente invitación pasa a quien está a la izquierda de quien actuó. Si prefiere pasar, escuchen a la siguiente persona. Acuerden una sola opción; si no hay acuerdo, prueben la otra rama o hagan una pausa.",
            ),
            (
                "«¿Quieres una pista o prefieres probar?»",
                "Se puede pedir, aceptar o rechazar ayuda. Si van a podar, den tiempo a otra persona para ver una salida. Solo el dueño del símbolo de la última semilla de una rama puede devolverla a su reserva. No se quitan semillas del medio. Para volver al principio, poden paso a paso.",
            ),
            (
                "Regreso al árbol",
                "Al alcanzar ambas estrellas finales, paren de inmediato. Lleven los dos amigos al árbol. Avancen el marcador una casilla y guarden todas las semillas del lote usado. No hay puntos ni penalización por corregir. Pueden parar después de cualquier misión.",
            ),
            (
                "Otra nube, otra oportunidad",
                "Devuelvan los amigos a sus retratos y retiren las estrellas. Usen el siguiente lote de semillas. Pasen todos los poderes y sus jardineros una silla a la izquierda y muestren otra carta. Tras la tercera misión, den vuelta a la fiesta y reúnan a los seis amigos bajo el árbol. ¡Cada persona puede contar qué camino descubrió!",
            ),
        ],
    )


LESSONS = [
    (
        "Busca tu dibujo",
        "Reparte los poderes. Cada persona encuentra sus jardineros y sus semillas por la forma, no por el color. Pongan una al lado del dibujo igual y recójanla.",
        0,
    ),
    (
        "Una flecha, tres salidas",
        "Armen Flor con libro. En el jardín de arriba, prueben cualquiera de las tres primeras casillas. Sol, Hoja o Viento pueden empezar. Devuelvan la ficha y busquen la salida con punto negro.",
        0,
    ),
    (
        "Toca dos manos",
        "Arriba, Sol cubre el primer punto; Hoja cubre el segundo siguiendo la línea. ¿Quién puede poner el remolino del tercer punto? Si una persona tiene dos dibujos, puede actuar dos veces.",
        0,
    ),
    (
        "Dos puntas despiertas",
        "Dejen arriba exactamente esas tres semillas. Abajo, Sol empieza en el primer punto negro. Señalen dos ideas para continuar, sin colocar más fichas todavía.",
        0,
    ),
    (
        "Podar sin perder",
        "Quien lleva Viento retira su última semilla de arriba y vuelve a ponerla. Sigan los puntos hasta las dos estrellas y lleven la rana y el gato al árbol.",
        0,
    ),
    (
        "Un camino punteado",
        "En Flor con libro empiecen de nuevo por la fila de abajo del jardín superior. Sigan recto dos veces. Crucen por el camino discontinuo a la fila central. Después poden hasta vaciar el jardín.",
        0,
    ),
    (
        "Una parada sorpresa",
        "Cambien a Hongo con libro. Pongan una estrella suelta sobre cada estrella impresa. La rama superior debe pasar por el centro de la tercera columna. Sigan los puntos y completen las dos visitas.",
        1,
    ),
    (
        "La última semilla",
        "Vuelvan a jugar Hongo. Antes de gastar una semilla, miren si hará falta en una estrella más adelante. Si ven un problema, pidan una idea o prueben otra salida.",
        1,
    ),
    (
        "Una estrella en cada rama",
        "En Luna con libro, señalen las dos paradas intermedias antes de empezar. Una persona puede proponer el camino de arriba y otra el de abajo. Lleguen al conejo y al gato.",
        2,
    ),
    (
        "Una rama espera",
        "En Copo con libro, avancen un punto arriba. Ahora solo pueden crecer abajo o quitar la ficha de arriba. Sigan alternando cuando una rama sobresalga. Procuren decidir juntos qué jardín empieza cada pareja.",
        3,
    ),
    (
        "Sin las pistas",
        "Vuelvan a Flor y den la vuelta a todo el tablero. Busquen una carta de Flor y coloquen sus estrellas. Pueden seguir una diagonal o un tramo recto sin buscar puntos negros. Cuando estén listos, jueguen la partida de tres cartas.",
        0,
    ),
]
CHALLENGES = [
    (
        "La visita secreta",
        "Antes de descubrir la carta, cada persona elige un amigo. Al verla, cuenten cómo ayudarán a los dos visitantes reales. No cambia el destino.",
    ),
    (
        "Manos de espejo",
        "Pasen los poderes, sus jardineros y semillas una silla a la izquierda antes de empezar. Para la segunda misión sigan con la rotación normal.",
    ),
    (
        "Detectives de semillas",
        "Antes de plantar, busquen entre todos los símbolos de las estrellas y separen esas semillas dentro de la reserva de cada poder. Es un recordatorio, no un bloqueo: pueden reorganizar la reserva.",
    ),
    (
        "Jardineros al revés",
        "Miren primero los nidos. Recorran con el dedo una ruta posible hacia las flechas. Luego planten como siempre, de izquierda a derecha.",
    ),
    (
        "Una segunda historia",
        "Tras la primera carta, sin mover la pista de nuevo, vacíen ambas ramas, recuperen el lote y repongan amigos y estrellas. Intenten otra ruta para la misma carta. Luego pasen a la segunda.",
    ),
    (
        "La pausa del viento",
        "Una vez por misión, cuando alguien lo pida, detengan las manos. Cada persona puede señalar una posibilidad o pasar. No cambia quién coloca las semillas.",
    ),
    (
        "El chaparrón",
        "Solo si todos quieren: usen un reloj de casa. Al minuto de la primera misión, si aún juegan, elijan una punta permitida. Quien tenga su poder retira la última semilla y la recupera. Si no hay ninguna, no pasa nada. Sigan sin reloj. Si incomoda, cancélenlo.",
    ),
]


def lessons(c):
    for start, stop, title in (
        (0, 6, "Las primeras semillas"),
        (6, 11, "De la escuela a la aventura"),
    ):
        head(c, "Escuela  /  " + str(start + 1) + "–" + str(stop), title)
        wrap(
            c,
            16,
            51,
            182,
            "Al repetir o cambiar de isla, vacíen ambas ramas, recuperen las 16 semillas, repongan amigos y estrellas. En las caras con libro, sigan las estrellas y puntos impresos, sin cartas.",
            4,
        )
        y = 73
        for j in range(start, stop):
            label, body, i = LESSONS[j]
            icon(c, "world", i, 25, y + 4, 8)
            y = note(c, y, str(j + 1) + "   " + label, body, 39, 159)
        assert y < 261, (title, y)
        end(c)
    head(c, "Volver a jugar", "Siete desafíos opcionales")
    wrap(
        c,
        16,
        51,
        182,
        "Usen solo uno por partida, en las caras sin libro. Si quieren volver al juego normal, háganlo en cualquier momento. No hay premio por elegir el más difícil.",
        4,
    )
    y = 73
    for i, (label, body) in enumerate(CHALLENGES):
        y = note(c, y, str(i + 1) + "   " + label, body)
    assert y < 261, y
    end(c)


def faq(c):
    page(
        c,
        "Para mayores",
        "Acompañar sin dirigir",
        [
            (
                "Si una voz lo decide todo",
                "Prueba con «¿qué camino ves tú?» y deja tiempo para señalar. Quien tiene la loseta puede probar su propia opción. Si alguien pide una pista, enseña dos caminos posibles antes de dar una respuesta.",
            ),
            (
                "¿Y si no encontramos salida?",
                "Comprueben la cara, la carta, las estrellas, el reparto y las semillas gastadas. Pueden podar todas las ramas y volver a empezar. Al final de la guía hay un ejemplo por carta. Tapen la parte que todavía no quieren ver.",
            ),
            (
                "¿Hay que acertar la ruta del ejemplo?",
                "No. Vale cualquier camino legal que llegue a las dos visitas pasando por las estrellas. Las líneas de puntos son puentes abiertos. Los puntos negros junto a los símbolos solo son pistas de las caras con libro.",
            ),
            (
                "¿Podemos usar otras cartas en la escuela?",
                "No. Cada carta se juega solo en la cara sin libro con el mismo emblema. Para volver a practicar, usen el reto impreso en el reverso y busquen un camino distinto del marcado.",
            ),
            (
                "Después de jugar",
                "Escucha por separado a cada persona: «¿Qué idea fue tuya?», «¿qué cambiarías?». Se vale señalar o no contestar. Ofrece otro juego o parar. En otro día deja que elijan de verdad si quieren volver. Terminar la partida no significa que todos se hayan divertido.",
            ),
            (
                "Créditos de esta prueba",
                "Nidos de nube • Edición de trabajo, no destinada a venta. Diseño, pruebas digitales e ilustraciones vectoriales originales desarrollados con asistencia de IA. Tipografía Lato, Łukasz Dziedzic (SIL OFL 1.1). Duración y accesibilidad pendientes de prueba física familiar.",
            ),
        ],
    )


def answer(c, m, x, y):
    cfg = setup(m)
    t = cfg.target
    paths = guide(m)
    rect(c, x, y, 88, 38, 3, PAPER, INK, 0.32)
    icon(c, "world", cfg.board.world, x + 8, y + 19, 6)
    for a in (0, 1):
        cy = y + 10.5 + 17 * a
        for j in range(6):
            cx = x + 18 + j * 9.4
            for row in range(3):
                dot(c, cx, cy + 4.2 * (row - 1), 0.5, INK)
            if j:
                line(
                    c,
                    cx - 9.4,
                    cy + (paths[a][j - 1] - 1) * 4.2,
                    cx,
                    cy + (paths[a][j] - 1) * 4.2,
                    0.64,
                )
        for j, r in enumerate(paths[a]):
            cx = x + 18 + j * 9.4
            h = cy + (r - 1) * 4.2
            if j == 5 or (j == 2 and t.stars[a] >= 0):
                icon(c, "star", None, cx, h, 2.8)
            else:
                dot(c, cx, h, 1.46, INK)
        icon(c, "friend", 3 * a + t.end[a], x + 78, cy, 5.7)


def manual(path):
    c = canvas(path, W, H)
    for f in (cover, start, materials, mounting, stands, rules, lessons, faq):
        f(c)
    for first, last, label in [(0, 10, "Flor y Hongo"), (10, 18, "Luna"), (18, 26, "Copo")]:
        head(c, "Pistas para mayores", "Un camino posible: " + label)
        wrap(
            c,
            16,
            51,
            182,
            "Busca el emblema, los dos amigos y las estrellas de tu carta. Sigue la línea negra de cada jardín desde la izquierda. En Copo avancen una columna en ambos jardines antes de pasar a la siguiente.",
            3.9,
        )
        for m in range(first, last):
            i = m - first
            answer(
                c, m, 16 + 94 * (i % 2), 64 + 38.3 * (i // 2) if first == 0 else 72 + 44 * (i // 2)
            )
        end(c)
    c.save()

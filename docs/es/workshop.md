[Nidos de nube](../../README.es.md) · [English](../en/workshop.md) · **Español** · [Português (Brasil)](../pt/workshop.md)

# Plano de corte y registro del taller

**Solo es un plan.** No se han hecho pruebas físicas, medido ahorros de tiempo ni aprobado la producción. Consulta [Impresión y armado](make.md) para ver los materiales, las precauciones y el índice de hojas. Antes de realizar el taller o imprimir una tirada, pide autorización. Solo las personas adultas manejan cuchillas, marcan dobleces y cortan. Mantén las piezas pequeñas y los recortes lejos de menores de tres años.

**Flor:** manual en 16 hojas de papel común tamaño carta + A01–A08 en papel adhesivo brillante A4. **Juego completo:** el mismo manual + A01–A23. **Si ya tienes Flor:** añade solo A09–A23. Imprime en vertical al 100 %, por una sola cara. No hay hojas de práctica adicionales: usa la página 2 con el tablero normal y los cuatro diagramas de la página 11 solo para sus propios ejemplos.

## Mide desde los bordes aunque se pierdan las marcas

Antes de seguir, verifica las dos barras de 50 mm (49,5–50,5 mm) y todas las marcas. Deja secar, alinea y pega cada hoja completa sobre su propio soporte A4. Alisa mientras retiras el protector. Deja el reverso en blanco. No apiles hojas para cortar. Marca cada medida en ambos extremos del corte con regla y lápiz. Bastan unas tijeras o un cúter con base de corte.

El [plano de corte](../../spec/manufacturing.json) indica milímetros desde los bordes originales **izquierdo y superior**. Trabaja por franjas, de abajo hacia arriba: corta primero el borde inferior de cada franja y luego el superior. Gira un cuarto de vuelta para los lados; avanza de derecha a izquierda, empezando por el borde derecho. Recuerda cuál era la parte superior. Dentro de cada cuadrícula recortada, separa primero las columnas de derecha a izquierda. Vuelve a girar y corta cada tira a intervalos iguales desde su nuevo borde superior. Detente cuando solo quede papel en blanco. Salvo las ranuras del árbol y los contornos curvos, cada corte cruza todo el rectángulo que queda.

La prueba opcional de A01 añade una hoja A4 común (62 370 mm²), fuera del presupuesto base. Si solo repones una carta, mide la cuadrícula de 168 × 252 mm en vez de las barras.

| Hojas y soporte | Izquierda; arriba → derecha; abajo (mm) | Medidas y destino |
| --- | --- | --- |
| A01–04, A09–12, A14–17, A19–22 · cartón rígido de 1–1,5 mm | 15; 18 → 195; 198 | Un cuadrado de 180 mm por hoja. Guarda los cuatro de cada isla planos y en orden de lectura. En el tablero de 360 mm los caminos deben coincidir con un desvío máximo de 1 mm. |
| A05, A13, A18, A23 · cartulina opaca idéntica | 21; 22,5 → 189; 274,5 | Separa en x = 105 y luego cada 63 mm. Agrupa las misiones por isla; aparta ayuda y fiesta. |
| A06 · rígido | 13; 238 → 163; 272 y 171; 238 → 197; 264 | Separa la franja de 34 mm; recorta el marcador de la derecha a 26 mm de alto. Guárdalo con la pista de 150 × 34. |
| A06 · rígido | 57; 132 → 153; 228 | 2 × 2 poderes, cada 48 mm. |
| A06 · rígido | 27; 18 → 183; 122 | 6 × 4 semillas, cada 26 mm. |
| A07 · rígido | 14; 126 → 196; 230 | 7 × 4, cada 26 mm: otras 24 semillas y cuatro estrellas. Redondea los 53 discos, incluido el marcador. |
| A07 · rígido | 17; 18 → 193; 116 | Dos mitades de 88 × 98. Ranura a 44 mm del lado; corta 49 mm desde arriba en la izquierda y desde abajo en la derecha. Prueba el grosor de la otra mitad en un recorte. Guarda las piezas planas. |
| A08 · cartulina flexible | 50; 18 → 160; 190 | 5 × 2 tiras de 22 × 86. Marca a 11, 43 y 75 mm; dobla con las caras hacia fuera y une los pies con cinta por debajo para formar una base de 22 × 22 mm. |

Guarda los cuatro jardineros con sus poderes, los seis amigos juntos y las estrellas aparte. Forma tres lotes de 16 semillas con cuatro de cada símbolo por lote. Conserva las 70 piezas compartidas. El juego completo incluye 16 paneles, 28 cartas y esas 70 piezas.

**Reposición:** en `card-N-f`, N es el número del [índice de posiciones](make.md), que empieza en cero. Por ejemplo, `card-4-f` está en A05, fila 3, izquierda. Monta solo esa hoja y corta los cuatro bordes de la carta (x = 21 y 105; y = 148,5 y 211,5). Conserva las demás cartas. No marques los reversos.

## Material previsto, sin mediciones físicas

Cada celda indica **hojas / mm²**. Cuenta toda la hoja aunque uses solo una parte, salvo que demuestres que se puede reutilizar sin riesgo. El cálculo no incluye desperdicios ni reimpresiones adicionales: anótalos abajo.

| Tarea | Carta común | Adhesivo A4 | Rígido A4 | Opaco A4 | Flexible A4 | Cortes rectos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Flor | 16 / 965159,36 | 8 / 498960 | 6 / 374220 | 1 / 62370 | 1 / 62370 | 117 |
| Ampliación | 0 | 15 / 935550 | 12 / 748440 | 3 / 187110 | 0 | 80 |
| Total de una vez o por etapas | 16 / 965159,36 | 23 / 1434510 | 18 / 1122660 | 4 / 249480 | 1 / 62370 | 197 |
| Una misión modificada | 0 | 1 / 62370 | 0 | 1 / 62370 | 0 | 4 |

**¿Por qué agrupar por isla?** Ambos planes acomodan 28 anversos en cuatro cuadrículas de ocho posiciones (el mínimo; los cuatro espacios vacíos no ahorran hojas). Cada cuadrícula mide 168 × 252 mm, o 174 × 258 con 3 mm de sangrado exterior. Usa un solo color de borde, sin separaciones internas, y deja los elementos esenciales al menos 4 mm dentro del corte. Un corte largo separa las dos columnas antes de los cortes cortos.

La alternativa secuencial ordena las cartas de 0 a 27, así que Flor necesita A05 **y** A23 por las especiales. Con los mismos cortes, sin separar posiciones contiguas sin usar y guardando las cartas sobrantes, requiere 9 adhesivos y 125 cortes para Flor, luego 14 y 71 para ampliar. Agrupar cambia esas cifras en **−1 hoja y −8 cortes**, luego **+1 y +9**. Cada diferencia de una hoja también suma o resta un soporte opaco (62370 mm² por capa). Juego completo: mismo material, 197 frente a 196 cortes. Una revisión: mismo material y cuatro cortes. Agrupar mantiene junta cada isla. No se cuentan curvas, ranuras ni dobleces. Se desconoce la diferencia de tiempo activo en todas las tareas.

Frente a añadir caras de práctica a los mismos tableros, el ejemplo del manual evita cuatro reversos adhesivos y sus alineaciones para Flor (249480 mm²) y dieciséis para el juego completo (997920 mm²), sin añadir hojas carta ni soportes. Es una comparación de diseños, no una prueba cronometrada.

## Registro de prueba — todas las observaciones pendientes

Copia un registro por tarea y método. Anota herramientas, materiales, número de adultos y preparación previa, sin nombres. Mide en segundos; fija de antemano como equivalentes las diferencias de hasta un minuto-persona activo por tarea. Repite las comparaciones ambiguas. Exige la misma seguridad, durabilidad, legibilidad y facilidad de juego. Prioriza el tiempo activo y, en caso de empate, el papel. Descarta los métodos que empeoren un criterio sin mejorar el otro. Si armado y revisión favorecen métodos distintos, informa ambos resultados por separado. No deduzcas el trabajo humano de los cortes ni del tiempo de impresión.

1. Empieza al seleccionar los archivos. Arma un juego utilizable solo con el manual y detén el reloj en la primera colocación legal. Por cada adulto anota los intervalos de selección, carga, clasificación, montaje, corte, doblado, preparación de la partida y correcciones. Suma los minutos-persona activos de todos sin contar dos veces intervalos superpuestos de una misma persona. Registra aparte la impresora, el secado sin atención y las interrupciones.
2. Verifica la apertura con la página 2, termina una misión, prepara la siguiente y mide por separado el tiempo de guardar el juego. Revisa uniones, bordes seguros, legibilidad, reflejos, estabilidad y que no se reconozcan las cartas boca abajo. Anota cortes, realineaciones, errores y el paso más lento. Cronometra la ampliación aparte solo si está autorizada.
3. Para la revisión, mide desde la edición de una misión hasta devolver la carta al mazo guardado, incluidos exportación, selección de página, montaje, corte y verificación. Compara los identificadores y las huellas digitales de las imágenes de cada hoja antes y después. Exige la misma posición y tamaño, un único cambio en una hoja de cartas, ningún tablero ni pieza compartida reimpresos y un reverso indistinguible. Corrige y repite cualquier prueba fallida antes de considerar una tirada completa.

| Tarea | Hojas reales / mm² por material; dañadas / reimpresas | Minutos-persona activos / minutos transcurridos / minutos para guardar | Errores, controles, paso más lento, diferencias frente a la alternativa |
| --- | --- | --- | --- |
| Flor | — | — | — |
| Ampliación | — | — | — |
| Juego completo | — | — | — |
| Una revisión | — | — | — |

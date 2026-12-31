[Ninhos de Nuvem](../../README.pt.md) · [English](../en/workshop.md) · [Español](../es/workshop.md) · **Português (Brasil)**

# Plano de corte e registro da oficina

**Apenas um plano.** Não houve teste físico, medição de economia de tempo nem aprovação para produção. Consulte [Impressão e montagem](make.md) para ver os materiais, os cuidados e o índice de folhas. Peça autorização antes de realizar a oficina ou imprimir uma tiragem. Só adultos devem manusear lâminas, vincar e cortar. Mantenha as peças pequenas e as sobras longe de crianças menores de três anos.

**Flor:** manual em 16 folhas de papel comum tamanho Carta + A01–A08 em papel adesivo brilhante A4. **Jogo completo:** o mesmo manual + A01–A23. **Já tem Flor?** Acrescente apenas A09–A23. Imprima na vertical, a 100%, só na frente. Não há folhas extras de treino: use a página 2 com o tabuleiro normal e os quatro diagramas da página 11 apenas para seus próprios exemplos.

## Meça pelas bordas mesmo quando as marcas sumirem

Antes de continuar, confira as duas barras de 50 mm (49,5–50,5 mm) e todas as marcas. Deixe secar, alinhe e cole cada folha inteira em seu próprio suporte A4. Alise à medida que retira o papel protetor. Deixe o verso em branco. Não empilhe folhas para cortar. Marque cada medida nas duas pontas do corte com régua e lápis. Basta uma tesoura ou um estilete com base de corte.

O [plano de corte](../../spec/manufacturing.json) indica milímetros a partir das bordas originais **esquerda e superior**. Trabalhe por faixas de baixo para cima: corte primeiro a borda inferior de cada faixa e depois a superior. Gire um quarto de volta para as laterais; avance da direita para a esquerda, começando pela borda direita. Lembre qual era a parte de cima. Dentro de cada grade recortada, separe primeiro as colunas da direita para a esquerda. Volte à posição inicial e corte cada tira a intervalos iguais a partir da nova borda superior. Pare quando só restar papel em branco. Exceto nas fendas da árvore e nos contornos curvos, cada corte atravessa todo o retângulo restante.

A prova opcional de A01 acrescenta uma folha A4 comum (62 370 mm²), fora do orçamento básico. Na reposição de uma carta, meça a grade de 168 × 252 mm em vez das barras.

| Folhas e suporte | Esquerda; topo → direita; base (mm) | Medidas e destino |
| --- | --- | --- |
| A01–04, A09–12, A14–17, A19–22 · papelão rígido de 1–1,5 mm | 15; 18 → 195; 198 | Um quadrado de 180 mm por folha. Guarde os quatro de cada ilha sem dobrar e em ordem de leitura. No tabuleiro de 360 mm, o desvio dos caminhos não deve passar de 1 mm. |
| A05, A13, A18, A23 · cartolina opaca idêntica | 21; 22,5 → 189; 274,5 | Separe em x = 105 e depois a cada 63 mm. Agrupe as missões por ilha; separe a ajuda e a festa. |
| A06 · rígido | 13; 238 → 163; 272 e 171; 238 → 197; 264 | Separe a faixa de 34 mm; apare o marcador da direita até ficar com 26 mm de altura. Guarde com a trilha de 150 × 34. |
| A06 · rígido | 57; 132 → 153; 228 | 2 × 2 poderes, a cada 48 mm. |
| A06 · rígido | 27; 18 → 183; 122 | 6 × 4 sementes, a cada 26 mm. |
| A07 · rígido | 14; 126 → 196; 230 | 7 × 4, a cada 26 mm: mais 24 sementes e quatro estrelas. Arredonde os 53 discos, incluindo o marcador. |
| A07 · rígido | 17; 18 → 193; 116 | Duas metades de 88 × 98. Fenda a 44 mm da lateral; corte 49 mm a partir do topo na esquerda e da base na direita. Teste a espessura da outra metade numa sobra. Guarde sem dobrar. |
| A08 · cartolina flexível | 50; 18 → 160; 190 | 5 × 2 tiras de 22 × 86. Vinque a 11, 43 e 75 mm; dobre com as faces para fora e una os pés com fita por baixo para formar uma base de 22 × 22 mm. |

Guarde os quatro jardineiros com os poderes, os seis amigos juntos e as estrelas à parte. Monte três conjuntos de 16 sementes com quatro de cada símbolo em cada um. Conserve as 70 peças compartilhadas. O jogo completo tem 16 painéis, 28 cartas e essas 70 peças.

**Reposição:** em `card-N-f`, N é o número do [índice de posições](make.md), que começa em zero. Por exemplo, `card-4-f` está em A05, fileira 3, à esquerda. Monte apenas essa folha e corte as quatro bordas da carta (x = 21 e 105; y = 148,5 e 211,5). Mantenha as demais cartas. Não marque os versos.

## Material previsto, sem medições físicas

Cada célula indica **folhas / mm²**. Conte a folha inteira mesmo se usar só um pedaço, a menos que comprove que a sobra pode ser reaproveitada com segurança. A previsão não inclui perdas nem reimpressões adicionais. Registre os extras abaixo.

| Tarefa | Carta comum | Adesivo A4 | Rígido A4 | Opaco A4 | Flexível A4 | Cortes retos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Flor | 16 / 965159,36 | 8 / 498960 | 6 / 374220 | 1 / 62370 | 1 / 62370 | 117 |
| Ampliação | 0 | 15 / 935550 | 12 / 748440 | 3 / 187110 | 0 | 80 |
| Total de uma vez ou por etapas | 16 / 965159,36 | 23 / 1434510 | 18 / 1122660 | 4 / 249480 | 1 / 62370 | 197 |
| Uma missão alterada | 0 | 1 / 62370 | 0 | 1 / 62370 | 0 | 4 |

**Por que agrupar por ilha?** Os dois planos acomodam 28 frentes em quatro grades de oito posições (o mínimo; as quatro posições vazias não economizam folhas). Cada grade mede 168 × 252 mm ou 174 × 258 com sangria externa de 3 mm. Use uma só cor na borda, sem espaços internos, e deixe os elementos essenciais pelo menos 4 mm para dentro da linha de corte. Um corte longo separa as duas colunas antes dos cortes curtos.

A alternativa sequencial ordena as cartas de 0 a 27, então Flor precisa de A05 **e** A23 por causa das especiais. Com os mesmos cortes, sem separar posições vizinhas sem uso e guardando as cartas que sobrarem, são 9 folhas adesivas e 125 cortes para Flor, depois 14 e 71 para ampliar. Agrupar muda esses números em **−1 folha e −8 cortes**, depois **+1 e +9**. Cada diferença de uma folha também acrescenta ou retira um suporte opaco (62370 mm² por camada). Jogo completo: mesmo material, 197 contra 196 cortes. Uma revisão: mesmo material e quatro cortes. O agrupamento mantém cada ilha junta. Não entram na conta curvas, fendas nem dobras. A diferença de tempo ativo é desconhecida para todas as tarefas.

Em comparação com acrescentar faces de treino aos mesmos tabuleiros, o exemplo do manual evita quatro versos adesivos e seus alinhamentos para Flor (249480 mm²) e dezesseis para o jogo completo (997920 mm²), sem acrescentar folhas Carta nem suportes. É uma comparação de projetos, não um teste cronometrado.

## Registro do teste — todas as observações pendentes

Copie um registro por tarefa e método. Anote ferramentas, materiais, número de adultos e preparo prévio, sem nomes. Meça em segundos; defina de antemão como equivalentes as diferenças de até um minuto-pessoa de trabalho ativo por tarefa. Repita comparações ambíguas. Exija a mesma segurança, durabilidade, legibilidade e facilidade de jogar. Priorize o tempo ativo e, em caso de empate, o papel. Descarte métodos que piorem um critério sem melhorar o outro. Se a montagem e a revisão favorecerem métodos diferentes, apresente os resultados separadamente. Não deduza o trabalho humano do número de cortes nem do tempo de impressão.

1. Comece ao selecionar os arquivos. Monte um jogo utilizável só com o manual e pare o relógio na primeira colocação válida. Para cada adulto anote os intervalos de seleção, abastecimento da impressora, separação, colagem, corte, dobra, preparo da partida e correções. Some os minutos-pessoa ativos de todos sem contar duas vezes intervalos sobrepostos da mesma pessoa. Registre à parte o tempo da impressora, a secagem sem supervisão e as interrupções.
2. Confira a abertura na página 2, termine uma missão, prepare a próxima e meça à parte o tempo de guardar o jogo. Verifique emendas, bordas seguras, legibilidade, reflexos, estabilidade e se não dá para reconhecer as cartas viradas para baixo. Anote cortes, realinhamentos, erros e a etapa mais lenta. Cronometre a ampliação separadamente só se houver autorização.
3. Para a revisão, meça desde a edição de uma missão até devolver a carta ao baralho guardado, incluindo exportação, seleção da página, montagem, corte e conferência. Compare os identificadores e os hashes das imagens de cada folha antes e depois. Exija a mesma posição e tamanho, mudança em uma única página de cartas, nenhuma reimpressão de tabuleiros ou peças compartilhadas e verso indistinguível. Corrija e repita qualquer teste que falhar antes de considerar uma tiragem completa.

| Tarefa | Folhas reais / mm² por material; perdidas / reimpressas | Minutos-pessoa ativos / minutos decorridos / minutos para guardar | Erros, verificações, etapa mais lenta, diferenças em relação à alternativa |
| --- | --- | --- | --- |
| Flor | — | — | — |
| Ampliação | — | — | — |
| Jogo completo | — | — | — |
| Uma revisão | — | — | — |

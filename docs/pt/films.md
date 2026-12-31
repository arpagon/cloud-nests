[Ninhos de Nuvem](../../README.pt.md) · [English](../en/films.md) · [Español](../es/films.md) · **Português (Brasil)**

# Vídeos e trailer

No tutorial e no anúncio, o texto aparece na tela. Só há efeitos sonoros originais, sem falas nem música. Dá para ler as transcrições sem um reprodutor. Os arquivos VTT indicam os sons e podem repetir o texto da tela.

<a name="first-move"></a>

## Primeira jogada · 01:00

Usem a missão da Rã e do Gato. Comecem no canto superior esquerdo do jardim de cima. B planta Vento e A segue em frente até Folha. Qualquer pessoa pode apontar Sol em frente ou Gota na diagonal para baixo. Só A pode plantar Sol e só B pode plantar Gota. Em 02:12 A pega Sol de volta. Não podia tirar Folha no lugar de Sol: estava no meio.

[Jogar passo a passo](play.md#first-move) · [Manual e peças](release.md) · [Transcrição](../../media/text/pt/cloud-nests-pt-tutorial.txt)

Os dois vídeos opcionais são fornecidos como fontes editáveis com pôsteres e textos acessíveis. O manual tem prioridade.

## De quem é a semente? · 00:25

O vídeo vertical amplia três colunas do tabuleiro real. Observem a borda escura da semente que sai e da outra que chega.

`cloud-nests-pt-spot.mp4` · [Pôster](../../media/posters/cloud-nests-pt-spot.png) · [Transcrição](../../media/text/pt/cloud-nests-pt-spot.txt) · [Legendas](../../media/text/pt/cloud-nests-pt-spot.vtt) · [Capítulos](../../media/text/pt/cloud-nests-pt-spot.chapters.vtt)

[Como jogar](#first-move) · [Manual](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-pt-manual-letter.pdf) · [Peças](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-pt-components-a4.pdf)

## Como jogar · 03:53

Os sete capítulos vão do desenho em papel comum até uma missão completa e as outras ilhas. Só apontem no desenho. Joguem no tabuleiro normal da Flor.

`cloud-nests-pt-tutorial.mp4` · [Pôster](../../media/posters/cloud-nests-pt-tutorial.png) · [Transcrição](../../media/text/pt/cloud-nests-pt-tutorial.txt) · [Legendas](../../media/text/pt/cloud-nests-pt-tutorial.vtt) · [Capítulos](../../media/text/pt/cloud-nests-pt-tutorial.chapters.vtt)

<a name="trailer"></a>

## A segunda batida · 00:48

No trailer, seis amigos e quatro jardineiros procuram o caminho de casa. O vídeo de 48 segundos tem áudio e legendas em espanhol, inglês e português do Brasil, além de uma faixa de música e efeitos sem falas.

[Baixar o trailer oficial: *A segunda batida*](https://github.com/arpagon/cloud-nests/releases/download/trailer-v1/the-second-knock.mp4) · MP4 · 20,4 MB

No reprodutor, escolha espanhol (áudio padrão), inglês ou português do Brasil. Para ouvir apenas música e efeitos, selecione a quarta faixa de áudio. O título na tela permanece em espanhol.

O trailer contém imagens geradas por IA (MiniMax H3), vozes sintéticas e música gerada por IA. A distribuição é separada. Nem a licença CC BY 4.0 do jogo nem a licença MIT do código concede direitos de reutilização ou redistribuição deste filme. [Direitos do trailer](rights.md#trailer)

As instruções de produção abrangem apenas o anúncio e o tutorial.

## Produção opcional

Na raiz do repositório, usem o ambiente de desenvolvimento com versões fixadas. Só para o vídeo vertical: Node 26.5, npm 11, HyperFrames 0.9.13 e Chrome Headless Shell instalado localmente (testado com 152.0.7977.30). Instalem as dependências e o navegador antes de ficar sem internet. Ambos os vídeos usam FFmpeg e ffprobe (testados com 8.0.1, libx264 e AAC). Não precisam de serviços remotos, GPU, gravações de voz nem imagens externas.

```sh
uv sync --locked
npm ci --prefix media --ignore-scripts --no-audit --no-fund
.venv/bin/python media/build.py
.venv/bin/python media/check.py
```

Para gerar só o tutorial, pulem o npm e executem `.venv/bin/python media/build.py pt tutorial`. Os vídeos e as listas SHA-256 separadas para fontes e arquivos finais ficam em `build/films/`. Após editar os roteiros traduzidos ou os desenhos, gerem de novo os pôsteres e textos do repositório com `.venv/bin/python media/build.py --refresh`.

Os testes verificam jogadas legais, decodificação, tempos, legendas, capítulos, amostras de imagem, volume e picos. A codificação varia conforme o sistema. Antes de distribuir, confirmem os direitos, revisem o ritmo com leitores fluentes, assistam em um celular real com e sem som e acompanhem o tutorial com o jogo impresso. Essas avaliações humanas ainda estão pendentes.

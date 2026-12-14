# intagram-posts

Conteúdo e publicação automática do Instagram **@0_leitor00** (livros e filosofia), gerados pelo Claude.

## Como funciona
1. Todo dia às 6h41 uma tarefa agendada do Claude cria as artes do dia e adiciona os itens em `AGENDA.json`.
2. O GitHub Actions (`.github/workflows/publicar.yml`) roda a cada 10 min e publica, pela API oficial do Instagram, os itens cujo horário já chegou (`scripts/publicar.py`). O resultado de cada item vai para `STATUS.json`.
3. Se algo falhar, o Actions abre uma *issue* neste repositório (o GitHub te avisa por e-mail).
4. Toda segunda o Actions também testa se o token continua válido.

## O que sai por dia (decisão do Vitor, 11/12/2026; vale desde 12/12/2026)
- **07:30:** story com pergunta para responder por DM.
- **08:00 e 12:30:** 2 posts do feed, alternando carrossel e imagem (os reels não contam na alternância).
- **10:00 e 18:00:** 2 Reels (tipo `REEL`), com frases de pensadores e livros e música. São os picos do público no Metricool.
- **21:00:** story chamando para o Reel das 18:00.

Reel: um pensamento com música, de 9 s (gancho de 1,6 s e depois a frase inteira), em `reels/<tema>/post.json` (formato no cabeçalho de `scripts/gerar_post.py`). Pode reaproveitar o pensamento de um story de dias anteriores, mas nunca o de outro Reel; os dois Reels do dia são de autores diferentes. Na AGENDA: `"tipo": "REEL"`, `"midia": ["reels/<tema>/reel.mp4", "reels/<tema>/capa.jpg"]` e legenda como a dos posts. No HISTORICO: formato `reel`.

## Arquivos
- `scripts/gerar_post.py`: gera os slides (feed 1080x1350; story 1080x1920 + vídeo de 15s; reel 1080x1920 de 9s com música)
- `scripts/publicar.py`: publica pela API (precisa dos segredos `IG_ACCESS_TOKEN` e `IG_USER_ID`)
- `AGENDA.json`: fila de publicações (escrita pelo Claude)
- `STATUS.json`: resultado de cada publicação (escrito pelo robô). Para tentar de novo um item com erro, apague a entrada dele aqui.
- `HISTORICO.md`: tudo o que já foi feito, para não repetir temas
- `posts/`, `reels/`, `stories/`: artes de cada publicação
- `fonts/`: Lora (OFL) e DejaVu Sans
- `musicas/`: música de fundo dos reels e dos stories com autor (trechos de 30 s, todos no mesmo volume). Para escolher uma, ponha `"musica": "<nome do arquivo sem .m4a>"` no `post.json`; com `true`, o script escolhe pelo nome da pasta. Não repita a mesma música no mesmo dia. Todas são gravações em domínio público ou CC0, tiradas do Wikimedia Commons:

| Arquivo | Música | Gravação | Licença |
|---|---|---|---|
| `satie_gymnopedie_1` | Satie, Gymnopédie nº 1 | Robin Alciatore, [Musopen](https://musopen.org) | domínio público |
| `satie_gymnopedie_2_violao` | Satie, Gymnopédie nº 2 (violão) | Michael Laucke | domínio público |
| `chopin_noturno_op9_2` | Chopin, Noturno op. 9 nº 2 | Frank Levy, Musopen | domínio público |
| `chopin_preludio_op28_15` | Chopin, Prelúdio op. 28 nº 15 | Giorgi Latsabidze | domínio público |
| `bach_preludio_bwv846` | Bach, Prelúdio em dó maior BWV 846 | Musopen | CC0 |
| `bach_goldberg_aria` | Bach, Ária das Variações Goldberg | Musopen | CC0 |
| `bach_concerto_italiano_andante` | Bach, Concerto Italiano BWV 971, Andante | Musopen | CC0 |
| `schumann_traumerei` | Schumann, Träumerei (Cenas Infantis op. 15 nº 7) | Musopen | domínio público |
| `beethoven_sonata_ao_luar` | Beethoven, Sonata ao Luar, 1º movimento | Paul Pitman, Musopen | domínio público |

## Teste manual
Actions → "Publicar no Instagram" → Run workflow (com "teste" marcado só confere token e conta).

# intagram-posts

Conteúdo e publicação automática do Instagram **@0_leitor00** (livros e filosofia), gerados pelo Claude.

## Como funciona
1. Todo dia às 6h41 uma tarefa agendada do Claude cria as artes do dia e adiciona os itens em `AGENDA.json`.
2. O GitHub Actions (`.github/workflows/publicar.yml`) roda a cada 10 min e publica, pela API oficial do Instagram, os itens cujo horário já chegou (`scripts/publicar.py`). O resultado de cada item vai para `STATUS.json`.
3. Se algo falhar, o Actions abre uma *issue* neste repositório (o GitHub te avisa por e-mail).
4. Toda segunda o Actions também testa se o token continua válido.

## Arquivos
- `scripts/gerar_post.py`: gera os slides (feed 1080x1350; story 1080x1920 + vídeo de 15s)
- `scripts/publicar.py`: publica pela API (precisa dos segredos `IG_ACCESS_TOKEN` e `IG_USER_ID`)
- `AGENDA.json`: fila de publicações (escrita pelo Claude)
- `STATUS.json`: resultado de cada publicação (escrito pelo robô). Para tentar de novo um item com erro, apague a entrada dele aqui.
- `HISTORICO.md`: tudo o que já foi feito, para não repetir temas
- `posts/`, `stories/`: artes de cada publicação
- `fonts/`: Lora (OFL) e DejaVu Sans
- `musicas/`: música de fundo dos stories com autor. Satie, Gymnopédie nº 1, por Robin Alciatore, da [Musopen](https://musopen.org) (domínio público)

## Teste manual
Actions → "Publicar no Instagram" → Run workflow (com "teste" marcado só confere token e conta).

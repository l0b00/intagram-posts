# Sugestões semanais (@0_leitor00)

Registro das sugestões dos relatórios semanais, para não repetir. O Vitor decide quais implementar; marque o status quando decidir.

## 2026-12-14 (1º relatório; conta com ~5 dias de dados)

Base: 6 posts do feed e 4 reels com dados no Metricool (10–13/12). Reels: ~100 de alcance cada (310 no total); posts do feed: 1 a 9 de alcance cada (30 no total). Reels com tempo médio assistido de 3,3–4,6 s em vídeos de 15 s e taxa de pulo de 66–88%. Stories sem dados no Metricool.

| # | Sugestão | Por quê | Esforço | Status |
|---|---|---|---|---|
| 1 | **Gancho nos primeiros 1–2 s dos Reels**: abrir já com a frase (ou uma pergunta provocativa) em letra grande no 1º quadro, sem entrada lenta; testar Reels de 7–10 s em vez de 15 s. | Taxa de pulo de 66–88% e média de 3,3–4,6 s assistidos de 15 s: a maioria sai antes da frase terminar. Reels mais curtos aumentam a % assistida e os replays. Perfis grandes de frases (@filosofo.citouu) põem a frase inteira na primeira tela. | médio (ajustar o modelo de reel em `scripts/gerar_post.py`) | implementada em 14/12 (commit a4dc904; vale nos Reels desde 15/12) |
| 2 | **Dar mais peso aos Reels**: trocar o post do feed das 08:00 por um 3º Reel (ou, se preferir manter, mover esse post para 11:00–12:00). | Reels alcançaram ~15x mais que posts do feed (média ~78 vs ~5 por peça). No "melhor horário" do Metricool, 08h vale cerca de metade de 10–12h. | baixo | pendente |
| 3 | **Story das 21:00 para 19:00–20:00.** | No Metricool, 21h tem ~1/3 da atividade das 18h; o story chama para o Reel das 18:00, então perto das 19h ele pega o pico. Observação: o mapa de horários ainda é mais geral do que da conta (poucos seguidores). | baixo | pendente |
| 4 | **Série "a história por trás da frase"** (ex.: Sócrates no julgamento, Dostoiévski diante do pelotão, Sêneca exilado) e **clássicos brasileiros com pergunta que divide** (ex.: "Capitu traiu?", Brás Cubas). | O único conteúdo com compartilhamentos (11) foi o Reel de Sócrates, que conta a cena do julgamento, não só a frase. O vídeo de BookTok sobre Brás Cubas (~1,3 mi de views) e o debate sobre Capitu levaram jovens a Machado. | baixo (tema; o formato já existe) | parcial: Dom Casmurro/"Capitu traiu?" saiu em 16/12 como carrossel (alcance 4, sem comentários); a série não começou |
| 5 | **Cadastrar 5–8 concorrentes no Metricool** (ex.: @nietzscheaforismo, @filosofo.citouu, @stoabrasil, @book.ster) e checar por que os stories não aparecem nas métricas. | O Metricool não retornou dados de concorrentes nem de stories; com eles cadastrados, o relatório passa a comparar posts e reels reais dos concorrentes toda semana. | baixo (feito pelo Vitor no painel do Metricool) | pendente |

## 2026-12-21 (2º relatório; semana de 14 a 20/12)

Base: 13 reels e 13 posts do feed com dados (faltam no Metricool o carrossel e o Reel das 18:00 de 20/12). Reels: alcance médio 58 por peça (89,8 na semana anterior). Feed: 4,7 por peça (7,6 antes). Seguidores: 6 → 12 (13 a 19/12). Interações: 18, sem comentários.
Efeito da sugestão 1 de 14/12: Reels de 9 s (15 a 19/12, n=10) contra os de 15 s (n=7): taxa de pulo 73,8% x 76,1%; tempo médio 3,0 s x 3,9 s (cerca de 34% x 26% do vídeo); alcance médio 62 x 83. Pulo quase igual e alcance menor: o corte de duração sozinho não resolveu.

| # | Sugestão | Por quê | Esforço | Status |
|---|---|---|---|---|
| 1 | **Reel com imagem de fundo**: pintura ou foto antiga em domínio público, escurecida, com leve movimento desde o 1º quadro, e texto maior. Testar 1 semana só no Reel das 10:00 e comparar a taxa de pulo com o das 18:00. | Todos os Reels abrem com o mesmo fundo escuro liso e texto parado, com metade da tela vazia; ~74% pulam mesmo com 9 s. É hipótese: o teste diz se o visual é a causa. | médio (modelo em `scripts/gerar_post.py` + banco de imagens) | pendente |
| 2 | **Frase do Reel com até 65 letras** (hoje o limite é ~120). | De 11 a 19/12, Reels com frase de até 65 letras: alcance médio 84 (n=9); mais longas: 55 (n=8). Os dois melhores da semana têm 26 e 52 letras; o pior, 99. Amostra pequena. | baixo | pendente |
| 3 | **Mencionar 1 conta relevante por post** (editora, museu, autor da tradução, perfil parceiro), só quando fizer sentido, e buscar 1 collab pequena (ex.: @queridoclassico). | Feed alcança 3 a 9 pessoas porque quase só circula entre os 12 seguidores. Metricool: menção veio com +108% de alcance em contas com menos de 2 mil seguidores. | baixo (menção) / médio (collab, contato do Vitor) | pendente |
| 4 | **Testar menos hashtags**: 0 a 2 em vez de 5, com autor, livro e tema escritos na 1ª linha da legenda. Alternar por dia, por 2 semanas. | Metricool: posts com hashtags têm em média 32% menos visualizações. Usamos 5 em todos. | baixo | pendente |
| 5 | **Corrigir o falso erro do robô**: após o erro 2207051, conferir se o post saiu antes de marcar "erro"; e não aumentar o volume diário por enquanto. | 4 posts de 15 e 16/12 estão como "erro" no STATUS.json, mas foram ao ar (estão no Metricool). Refazer manualmente geraria duplicata. A mensagem também é aviso de restrição do Instagram à conta/app. | baixo (`scripts/publicar.py`) | pendente |

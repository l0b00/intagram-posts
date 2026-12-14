"""Gera as artes de um post do @0_leitor00 a partir de um JSON.

Uso: python3 scripts/gerar_post.py posts/<pasta>/post.json
Saida: slide_1.jpg, slide_2.jpg ... na mesma pasta do JSON.

Formato do JSON (post do feed, 1080x1350):
{
  "slides": [
    {"tipo": "citacao", "texto": "...", "autor": "Seneca", "obra": "Cartas a Lucilio"},
    {"tipo": "capa", "rotulo": "LIVRO", "titulo": "...", "subtitulo": "..."},
    {"tipo": "texto", "titulo": "...", "corpo": "..."},
    {"tipo": "fim", "texto": "Salve para reler depois."}
  ]
}

Story (1080x1920): {"formato": "story", "slides": [{"tipo": "story", "rotulo": "...",
  "texto": "...", "autor": "...", "obra": "...", "apoio": "..."}]}  (so "texto" e obrigatorio)
  Gera slide_1.jpg e story.mp4 (video de 15s; mude com "duracao": N). Publique o story.mp4.
  Musica: story com "autor" ganha a musica de fundo; os outros saem mudos. Para mudar num story,
  ponha "musica": true ou false ao lado de "formato".

Reel (1080x1920, 9s, com musica): {"formato": "reel", "slides": [{"tipo": "reel", "gancho": "...",
  "texto": "...", "autor": "...", "obra": "...", "fim": "..."}]}  ("gancho" e "texto" obrigatorios)
  O gancho (ate ~30 letras) some em 1,6s; depois o texto (ate ~120 letras) entra inteiro, junto com
  autor e obra, para quem sai cedo ja ler a frase. Duracao padrao 9s (mude com "duracao": N).
  Gera reel.mp4 e capa.jpg. Publique os dois: "midia": [".../reel.mp4", ".../capa.jpg"].

Qual musica: ha varias em musicas/ (lista e creditos no README). Para escolher, ponha o nome do
  arquivo sem ".m4a" no lugar do true, ex.: "musica": "chopin_noturno_op9_2". Com true (ou sem o
  campo), o script escolhe uma pelo nome da pasta. Varie: nao repita a mesma musica no mesmo dia.
"""
import json
import subprocess
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
MARGEM = 110
FUNDO = (28, 26, 23)
TEXTO = (239, 230, 214)
SUAVE = (168, 158, 142)
OURO = (201, 164, 92)


RAIZ = Path(__file__).resolve().parent.parent
FONTS = RAIZ / "fonts"
MUSICAS = RAIZ / "musicas"  # trechos de 30s, ja no volume certo


def fonte(nome, tamanho, peso=None):
    f = ImageFont.truetype(str(FONTS / nome), tamanho)
    if peso is not None:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


def serif(t, peso=400):
    return fonte("Lora-Variable.ttf", t, peso)


def italico(t, peso=400):
    return fonte("Lora-Italic-Variable.ttf", t, peso)


def sans(t):
    return fonte("DejaVuSans.ttf", t)


def quebrar(draw, texto, f, largura):
    linhas = []
    for par in texto.split("\n"):
        palavras = par.split()
        atual = ""
        for p in palavras:
            teste = (atual + " " + p).strip()
            if draw.textlength(teste, font=f) <= largura:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = p
        linhas.append(atual)
    return linhas


def ajustar(draw, texto, criar_fonte, largura, altura_max, maior, menor, entrelinha=1.4):
    """Escolhe o maior tamanho de fonte em que o texto cabe."""
    for t in range(maior, menor - 1, -2):
        f = criar_fonte(t)
        linhas = quebrar(draw, texto, f, largura)
        alt = len(linhas) * t * entrelinha
        if alt <= altura_max:
            return f, linhas, t
    f = criar_fonte(menor)
    return f, quebrar(draw, texto, f, largura), menor


def base(n, total):
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)
    # moldura fina
    d.rectangle([40, 40, W - 40, H - 40], outline=(60, 55, 48), width=2)
    # rodape
    f = sans(26)
    if total > 1:
        txt = f"{n}/{total}"
        d.text((W - MARGEM - d.textlength(txt, font=f), H - 110), txt, font=f, fill=SUAVE)
    return img, d


def desenhar_linhas(d, linhas, f, tam, y, cor, entrelinha=1.4, centro=False):
    for l in linhas:
        x = (W - d.textlength(l, font=f)) / 2 if centro else MARGEM
        d.text((x, y), l, font=f, fill=cor)
        y += tam * entrelinha
    return y


def slide_citacao(s, n, total):
    img, d = base(n, total)
    larg = W - 2 * MARGEM
    # aspas decorativas
    d.text((MARGEM - 10, 150), "“", font=serif(220, 700), fill=OURO)
    f, linhas, t = ajustar(d, s["texto"], lambda x: italico(x, 450), larg, 700, 64, 34)
    alt = len(linhas) * t * 1.4
    y = max(380, (H - alt) / 2 - 40)
    y = desenhar_linhas(d, linhas, f, t, y, TEXTO)
    y += 40
    d.line([MARGEM, y, MARGEM + 80, y], fill=OURO, width=3)
    y += 30
    d.text((MARGEM, y), s.get("autor", ""), font=serif(36, 600), fill=TEXTO)
    if s.get("obra"):
        d.text((MARGEM, y + 52), s["obra"], font=italico(30), fill=SUAVE)
    return img


def slide_capa(s, n, total):
    img, d = base(n, total)
    larg = W - 2 * MARGEM
    y = 330
    if s.get("rotulo"):
        f = sans(28)
        d.text((MARGEM, y), s["rotulo"].upper(), font=f, fill=OURO)
        y += 80
    f, linhas, t = ajustar(d, s["titulo"], lambda x: serif(x, 650), larg, 520, 96, 52, 1.2)
    y = desenhar_linhas(d, linhas, f, t, y, TEXTO, 1.2)
    if s.get("subtitulo"):
        y += 40
        d.line([MARGEM, y, MARGEM + 80, y], fill=OURO, width=3)
        y += 40
        f2, l2, t2 = ajustar(d, s["subtitulo"], lambda x: italico(x), larg, 300, 40, 28)
        desenhar_linhas(d, l2, f2, t2, y, SUAVE)
    return img


def slide_texto(s, n, total):
    img, d = base(n, total)
    larg = W - 2 * MARGEM
    y = 170
    if s.get("titulo"):
        f, linhas, t = ajustar(d, s["titulo"], lambda x: serif(x, 650), larg, 260, 60, 40, 1.25)
        y = desenhar_linhas(d, linhas, f, t, y, OURO, 1.25)
        y += 50
    f, linhas, t = ajustar(d, s["corpo"], lambda x: serif(x, 400), larg, H - y - 200, 44, 28, 1.5)
    desenhar_linhas(d, linhas, f, t, y, TEXTO, 1.5)
    return img


def slide_fim(s, n, total):
    img, d = base(n, total)
    larg = W - 2 * MARGEM
    f, linhas, t = ajustar(d, s.get("texto", "Salve para reler depois."), lambda x: italico(x, 450), larg, 400, 58, 36)
    alt = len(linhas) * t * 1.4
    y = (H - alt) / 2 - 60
    desenhar_linhas(d, linhas, f, t, y, TEXTO, 1.4, centro=True)
    return img


TIPOS = {"citacao": slide_citacao, "capa": slide_capa, "texto": slide_texto, "fim": slide_fim}


def slide_story(s, n, total):
    """Story vertical: texto principal centralizado, linha de apoio opcional."""
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)
    d.rectangle([40, 40, W - 40, H - 40], outline=(60, 55, 48), width=2)
    larg = W - 2 * MARGEM
    y = 380
    if s.get("rotulo"):
        f = sans(30)
        r = s["rotulo"].upper()
        d.text(((W - d.textlength(r, font=f)) / 2, y), r, font=f, fill=OURO)
    f, linhas, t = ajustar(d, s["texto"], lambda x: italico(x, 450), larg, 800, 76, 40)
    alt = len(linhas) * t * 1.4
    y = (H - alt) / 2 - 80
    y = desenhar_linhas(d, linhas, f, t, y, TEXTO, 1.4, centro=True)
    if s.get("autor"):
        y += 50
        d.line([W / 2 - 40, y, W / 2 + 40, y], fill=OURO, width=3)
        y += 35
        fa = serif(40, 600)
        d.text(((W - d.textlength(s["autor"], font=fa)) / 2, y), s["autor"], font=fa, fill=TEXTO)
        y += 55
        if s.get("obra"):
            fo = italico(32)
            d.text(((W - d.textlength(s["obra"], font=fo)) / 2, y), s["obra"], font=fo, fill=SUAVE)
    if s.get("apoio"):
        f2, l2, t2 = ajustar(d, s["apoio"], lambda x: serif(x, 400), larg, 260, 40, 28)
        desenhar_linhas(d, l2, f2, t2, H - 300 - len(l2) * t2 * 1.4 / 2, SUAVE, 1.4, centro=True)
    return img


TIPOS["story"] = slide_story


# ---------- Reel: gancho rapido e depois a frase inteira de uma vez (a tela do Instagram cobre o rodape e o lado direito,
# entao tudo fica no miolo, que tambem e o pedaco que aparece na grade do perfil)
MARGEM_REEL = 140
REEL_GANCHO = 1.2  # quando o gancho comeca a sumir (fade de 0,4s: some em 1,6s)
REEL_DURACAO = 9


def camada(linhas, f, cor, entrelinha=1.4):
    """Texto centralizado num PNG transparente da largura do video."""
    passo = int(f.size * entrelinha)
    img = Image.new("RGBA", (W, passo * len(linhas) + f.size // 2), (*cor, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(linhas):
        d.text(((W - d.textlength(l, font=f)) / 2, i * passo), l, font=f, fill=(*cor, 255))
    return img


def montar_reel(s, dur):
    """Devolve as camadas: (imagem, y, entra, sai). sai=None fica ate o fim."""
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    larg = W - 2 * MARGEM_REEL
    borda = Image.new("RGBA", (W, H), (60, 55, 48, 0))  # a mesma dos stories
    ImageDraw.Draw(borda).rectangle([40, 40, W - 40, H - 40], outline=(60, 55, 48, 255), width=2)
    camadas = [(borda, 0, 0, None)]

    f, linhas, t = ajustar(d, s["gancho"], lambda x: serif(x, 650), larg, 520, 96, 56, 1.25)
    img = camada(linhas, f, OURO, 1.25)
    # o gancho abre no 1o quadro e some ate 1,6s (aos 66-86% de pulo, quase todos saem antes de 3s)
    camadas.append((img, int(H / 2 - 60 - len(linhas) * t * 1.25 / 2), 0, REEL_GANCHO))

    f, linhas, t = ajustar(d, s["texto"], lambda x: italico(x, 450), larg, 720, 76, 44)
    passo = int(t * 1.4)
    y = int(H / 2 - 160 - len(linhas) * passo / 2)
    quando = REEL_GANCHO + 0.4  # a frase inteira entra quando o gancho acaba de sumir
    camadas.append((camada(linhas, f, TEXTO), y, quando, None))
    y += passo * len(linhas)

    if s.get("autor"):
        y += 45
        linha = Image.new("RGBA", (W, 4), (*OURO, 0))
        ImageDraw.Draw(linha).rectangle([W // 2 - 40, 0, W // 2 + 40, 2], fill=(*OURO, 255))
        camadas.append((linha, y, quando, None))
        y += 35
        camadas.append((camada([s["autor"]], serif(42, 600), TEXTO), y, quando, None))
        y += 60
        if s.get("obra"):
            camadas.append((camada([s["obra"]], italico(34), SUAVE), y, quando, None))
            y += 50
    if s.get("fim"):
        f, linhas, t = ajustar(d, s["fim"], lambda x: serif(x, 400), larg, 160, 40, 30)
        camadas.append((camada(linhas, f, OURO), max(y + 90, 1340), max(quando + 3, dur - 3.5), None))
    return camadas


def gerar_reel(s, dados, pasta):
    import tempfile
    dur = int(dados.get("duracao", REEL_DURACAO))
    camadas = montar_reel(s, dur)
    # capa: o pensamento, sem o gancho nem a chamada final
    capa = Image.new("RGB", (W, H), FUNDO)
    for img, y, _, sai in (camadas[:-1] if s.get("fim") else camadas):
        if sai is None:
            capa.paste(img, (0, y), img)
    capa.save(pasta / "capa.jpg", "JPEG", quality=92)
    with tempfile.TemporaryDirectory() as tmp:
        cor = "0x%02X%02X%02X" % FUNDO
        entradas = ["-f", "lavfi", "-i", f"color=c={cor}:s={W}x{H}:r=30:d={dur}"]
        filtros, atual = ["[0:v]format=gbrp[v0]"], "v0"
        for i, (img, y, entra, sai) in enumerate(camadas, 1):
            png = Path(tmp) / f"c{i}.png"
            img.save(png)
            entradas += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", str(png)]
            efeito = "format=rgba"
            if entra > 0:
                efeito += f",fade=t=in:st={entra:.2f}:d=0.5:alpha=1"
            if sai is not None:
                efeito += f",fade=t=out:st={sai:.2f}:d=0.4:alpha=1"
            filtros.append(f"[{i}:v]{efeito}[c{i}]")
            filtros.append(f"[{atual}][c{i}]overlay=0:{y}:format=gbrp[v{i}]")
            atual = f"v{i}"
        filtros.append(f"[{atual}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]")
        audio, filtro, taxa = faixa_de_audio(dados.get("musica", True), pasta.name, dur)
        video = pasta / "reel.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", *entradas, *audio,
            "-filter_complex", ";".join(filtros),
            "-map", "[v]", "-map", f"{len(camadas) + 1}:a", "-t", str(dur), *filtro,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", "-g", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", taxa, "-movflags", "+faststart",
            str(video),
        ], check=True)
    return [video, pasta / "capa.jpg"]


def escolher_musica(pedido, semente):
    """pedido: false (sem musica), true (escolhe pela semente) ou o nome de um arquivo de musicas/."""
    if not pedido:
        return None
    faixas = sorted(MUSICAS.glob("*.m4a"))
    if isinstance(pedido, str):
        escolhida = MUSICAS / f"{pedido}.m4a"
        if not escolhida.exists():
            sys.exit(f"Musica '{pedido}' nao existe. Opcoes: {', '.join(f.stem for f in faixas)}")
        return escolhida
    return faixas[zlib.crc32(semente.encode("utf-8")) % len(faixas)] if faixas else None


def faixa_de_audio(pedido, semente, dur):
    """Entrada, filtro e taxa de som para o ffmpeg. Sem musica (ou sem arquivo), faixa muda."""
    musica = escolher_musica(pedido, semente)
    if musica:
        print(f"musica: {musica.stem}")
        return (["-i", str(musica)],
                ["-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={max(dur - 2, 0)}:d=2,apad"], "128k")
    return ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"], [], "64k"


def main(caminho):
    global W, H
    caminho = Path(caminho)
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if dados.get("formato") in ("story", "reel"):
        W, H = 1080, 1920
    if dados.get("formato") == "reel":
        for o in gerar_reel(dados["slides"][0], dados, caminho.parent):
            print(o)
        return
    slides = dados["slides"]
    total = len(slides)
    saidas = []
    for i, s in enumerate(slides, 1):
        img = TIPOS[s["tipo"]](s, i, total)
        out = caminho.parent / f"slide_{i}.jpg"
        img.save(out, "JPEG", quality=92)
        saidas.append(out)
    if dados.get("formato") == "story":
        # Story de imagem fica so ~5s na tela; gera um video de 15s (minimo pedido pelo Vitor).
        dur = int(dados.get("duracao", 15))
        video = caminho.parent / "story.mp4"
        com_musica = dados.get("musica", any(s.get("autor") for s in slides))
        audio, filtro, taxa = faixa_de_audio(com_musica, caminho.parent.name, dur)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-framerate", "30", "-i", str(saidas[0]),
            *audio,
            "-map", "0:v", "-map", "1:a",
            "-t", str(dur),
            *filtro,
            "-vf", "fade=t=in:st=0:d=0.6,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
            "-c:a", "aac", "-b:a", taxa, "-shortest", "-movflags", "+faststart",
            str(video),
        ], check=True)
        saidas.append(video)
    for o in saidas:
        print(o)


if __name__ == "__main__":
    main(sys.argv[1])

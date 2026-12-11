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
"""
import json
import subprocess
import sys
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
MUSICA = RAIZ / "musicas" / "satie_gymnopedie_1.m4a"  # 30s, ja no volume certo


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


def main(caminho):
    global W, H
    caminho = Path(caminho)
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if dados.get("formato") == "story":
        W, H = 1080, 1920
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
        if com_musica and MUSICA.exists():
            audio = ["-i", str(MUSICA)]
            filtro = ["-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={max(dur - 2, 0)}:d=2,apad"]
            taxa = "128k"
        else:  # faixa muda
            audio = ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
            filtro = []
            taxa = "64k"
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

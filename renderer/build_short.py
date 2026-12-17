"""Monta un Short vertical (1080x1920) del canal con la estética de siempre.

Uso:  python3 build_short.py spec.json

spec.json:
{
  "out": "salida.mp4",                 # vídeo final
  "ticker": "99 NIGHTS  •  ROBLOX  •  ",  # texto de la cinta amarilla de abajo
  "scenes": [
    {"head": [["¿99", 160], ["NOCHES?", 130]],   # 1 o 2 líneas de titular y su tamaño
     "tag": "ROBLOX",                           # pastilla azul de arriba
     "card": "¿Sobrevivirías en el bosque?",    # tarjeta crema (se escribe letra a letra)
     "card_size": 56,
     "badge": null,                             # "1".."5" para un ranking, o null
     "wav": "voz/01.wav",                       # narración de la escena
     "icon": "campfire",                        # dibujo animado (ver icons.py) o null
     "photo": null,                             # ruta a una foto -> panel grande con zoom lento
     "focus": [0.5, 0.5],                       # punto de la foto hacia el que hace zoom (x, y de 0 a 1)
     "size": 0.75,                              # tamaño del panel: 1.0 = grande (foto estrella), 0.75 = normal
     "zoom": [1.0, 1.15]}                       # zoom inicial y final (más alto = más cerca)
  ]
}
Una escena con "photo" muestra la foto (borde amarillo, zoom lento) en lugar del icono: 1000x750 con size 1.0,
750x562 con size 0.75 (por defecto). Usa size 1.0 solo para la foto más importante del vídeo.
"""
import json, os, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw, ImageEnhance, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
PAD_AFTER_VOICE = 0.55
PW, PH, BORDER = 1000, 750, 10

def wav_dur(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()

def photo_panel(src, out, dur, fx, fy, z0=1.0, z1=1.15, scale=1.0):
    PW, PH = int(1000 * scale), int(750 * scale)
    im = Image.open(src).convert("RGB")
    # oscurísimas -> un poco más de luz para que se vean en el móvil
    lum = ImageStat.Stat(im.convert("L").resize((64, 64))).mean[0]
    if lum < 70:
        im = ImageEnhance.Brightness(im).enhance(min(1.6, 95 / max(lum, 1)))
    if im.width / im.height > 4 / 3: bh = im.height; bw = bh * 4 / 3
    else: bw = im.width; bh = bw * 3 / 4
    mask = Image.new("L", (PW, PH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=28, fill=255)
    S = (PW + 2 * BORDER, PH + 2 * BORDER)
    om = Image.new("L", S, 0); ImageDraw.Draw(om).rounded_rectangle((0, 0, S[0] - 1, S[1] - 1), radius=34, fill=255)
    n = int(round(dur * 30))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{S[0]}x{S[1]}", "-r", "30",
                           "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    for f in range(n):
        p = f / max(1, n - 1); z = z0 + (z1 - z0) * p
        cw, ch = bw / z, bh / z
        x = min(max(0, im.width * fx - cw / 2), im.width - cw)
        y = min(max(0, im.height * fy - ch / 2), im.height - ch)
        fr = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((PW, PH), Image.LANCZOS).convert("RGBA")
        o = Image.new("RGBA", S, (0, 0, 0, 0))
        o.paste(Image.new("RGBA", S, (255, 213, 0, 255)), (0, 0), om); o.paste(fr, (BORDER, BORDER), mask)
        a = min(1.0, f / 6)
        if a < 1: o.putalpha(o.split()[3].point(lambda v: int(v * a)))
        ff.stdin.write(o.tobytes())
    ff.stdin.close(); ff.wait()

def main(spec_path):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    work = tempfile.mkdtemp(prefix="short_")
    scenes = spec["scenes"]
    for s in scenes:
        s["wav"] = os.path.join(base, s["wav"])
        if s.get("photo"): s["photo"] = os.path.join(base, s["photo"])
        s["dur"] = round(wav_dur(s["wav"]) + PAD_AFTER_VOICE, 2)
    spec["video_only"] = os.path.join(work, "video_only.mp4")
    rspec = os.path.join(work, "spec_resolved.json"); json.dump(spec, open(rspec, "w"), ensure_ascii=False)
    env = dict(os.environ, SHORT_SPEC=rspec)
    subprocess.run([sys.executable, os.path.join(HERE, "short_base.py")], env=env, check=True, cwd=work)
    subprocess.run([sys.executable, os.path.join(HERE, "icons.py"), work], check=True)

    starts, t = [], 0.0
    for s in scenes: starts.append(t); t += s["dur"]
    total = t
    ins = ["-i", spec["video_only"]]; fl = []; cur = "0:v"; idx = 1
    for k, s in enumerate(scenes):
        a, b = starts[k] + 0.35, starts[k] + s["dur"] - 0.1
        if s.get("photo"):
            mov = os.path.join(work, f"panel{k}.mov")
            fx, fy = s.get("focus", [0.5, 0.5]); sc = s.get("size", 0.75)
            z0, z1 = s.get("zoom", [1.0, 1.15])
            photo_panel(s["photo"], mov, s["dur"], fx, fy, z0, z1, sc)
            pw, ph = int(1000 * sc) + 2 * BORDER, int(750 * sc) + 2 * BORDER
            px, py = (1080 - pw) // 2, 1040 + (770 - ph) // 2
            ins += ["-i", mov]
            fl.append(f"[{idx}:v]setpts=PTS+{starts[k]:.3f}/TB[p{idx}];[{cur}][p{idx}]overlay=x={px}:y={py}:eof_action=pass:"
                      f"enable='between(t,{starts[k]:.2f},{starts[k] + s['dur']:.2f})'[v{idx}]")
        elif s.get("icon"):
            y = 1230 if len(s["head"]) > 1 else 1110
            ins += ["-loop", "1", "-i", os.path.join(work, f"icon_{s['icon']}.png")]
            fl.append(f"[{cur}][{idx}:v]overlay=x=320:y='{y}+14*sin(t*2.3)':enable='between(t,{a:.2f},{b:.2f})'[v{idx}]")
        else:
            continue
        cur = f"v{idx}"; idx += 1
    aud, lab = [], []
    for k, s in enumerate(scenes):
        ms = int(round(starts[k] * 1000)); ins += ["-i", s["wav"]]
        aud.append(f"[{idx}:a]adelay={ms}|{ms}[a{k}]"); lab.append(f"[a{k}]"); idx += 1
    fc = ";".join(fl + aud) + ";" + "".join(lab) + f"amix=inputs={len(lab)}:normalize=0,loudnorm=I=-14,apad[a]"
    out = os.path.join(base, spec["out"]); tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc, "-map", f"[{cur}]", "-map", "[a]", "-t", f"{total:.2f}",
                    "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", tmp], check=True)
    os.replace(tmp, out)
    # hoja de control: un fotograma por escena
    thumbs = []
    for k, s in enumerate(scenes):
        f = os.path.join(work, f"chk{k}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{starts[k] + min(2.5, s['dur'] - 0.3):.2f}", "-i", out, "-frames:v", "1", f], check=True)
        thumbs.append(Image.open(f).resize((270, 480)))
    cols = 4; rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 280, rows * 490), (0, 0, 0))
    for i, im in enumerate(thumbs): sheet.paste(im, ((i % cols) * 280, (i // cols) * 490))
    sheet_path = out[:-4] + "_control.png"; sheet.save(sheet_path)
    print(json.dumps({"out": out, "duration": round(total, 2), "control_sheet": sheet_path}))

if __name__ == "__main__":
    main(sys.argv[1])

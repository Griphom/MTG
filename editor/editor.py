#!/usr/bin/env python3
"""
Bancada do Set — Aura e Umbra (editor local de cartas)
Ferramenta do Michel pra micro-ajustes sem intermediário:
editar texto/flavour, ajustar o foco da arte com preview do corte,
importar arte da pasta Downloads, salvar no cartas-db.json (com backup)
e regenerar o render e a folha da cor.

Uso:  python3 editor/editor.py [--porta 8765]
Abre: http://localhost:8765
Só usa biblioteca padrão + Pillow (a mesma do renderizador).
"""
import json, re, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "dados" / "cartas-db.json"
BACKUPS = BASE / "dados" / "backups"
RENDERS = BASE / "cartas-geradas"
DOWNLOADS = Path.home() / "Downloads"
CARD_W, CARD_H = 750, 1050
CAMPOS = ["nome", "custo", "tipo", "raridade", "cor", "palavras_chave",
          "texto", "flavor", "poder", "resistencia", "lealdade",
          "caixa_estendida", "moldura", "caixa", "caixa_alpha"]

_cache_crop = {}

def carregar_db():
    db = json.load(open(DB, encoding="utf-8"))
    for c in db["cartas"]:
        # Termômetro do playtest: power lvl 0–10, padrão 5.0 (materializa ao salvar)
        if c.get("power") is None:
            c["power"] = 5.0
    return db

def salvar_db(db):
    BACKUPS.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(DB, BACKUPS / f"cartas-db-{carimbo}.json")
    tmp = DB.with_suffix(".tmp.json")
    json.dump(db, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    tmp.replace(DB)

def achar(db, cid):
    return next((c for c in db["cartas"] if c["id"] == cid), None)

def cmc_de(custo):
    total = 0
    for tok in re.findall(r"\{([^{}]*)\}", custo or ""):
        t = tok.strip().upper()
        if t.isdigit():
            total += int(t)
        elif t in ("X", "Y", "Z"):
            pass
        else:
            total += 1
    return total

def caminho_arte(carta):
    arq = (carta.get("arte") or {}).get("arquivo")
    return (BASE / arq) if arq else None

_placeholder = None

def placeholder():
    global _placeholder
    if _placeholder is None:
        from PIL import ImageDraw, ImageFont
        im = Image.new("RGB", (CARD_W, CARD_H), (22, 22, 20))
        d = ImageDraw.Draw(im)
        try:
            f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 54)
        except Exception:
            f = ImageFont.load_default()
        t = "SEM ARTE"
        w = d.textlength(t, font=f)
        d.text(((CARD_W - w) / 2, CARD_H / 2 - 30), t, font=f, fill=(150, 150, 145))
        _placeholder = im
    return _placeholder

def corte_preview(carta, fx, fy):
    """Replica a matemática de corte do render_carta.py (sem desenhar a carta)."""
    caminho = caminho_arte(carta)
    if caminho is None or not caminho.exists():
        return placeholder()
    chave = (carta["id"], fx, fy, caminho.stat().st_mtime)
    if chave in _cache_crop:
        return _cache_crop[chave]
    art = Image.open(caminho).convert("RGB")
    esc = max(CARD_W / art.size[0], CARD_H / art.size[1])
    art = art.resize((int(art.size[0] * esc + 0.5), int(art.size[1] * esc + 0.5)), Image.LANCZOS)
    cx = int(art.size[0] * fx - CARD_W / 2); cy = int(art.size[1] * fy - CARD_H / 2)
    cx = max(0, min(art.size[0] - CARD_W, cx)); cy = max(0, min(art.size[1] - CARD_H, cy))
    recorte = art.crop((cx, cy, cx + CARD_W, cy + CARD_H))
    _cache_crop.clear()
    _cache_crop[chave] = recorte
    return recorte

def rodar_render(cid):
    r = subprocess.run([sys.executable, str(BASE / "renderizador" / "render_carta.py"), cid],
                       cwd=BASE, capture_output=True, text=True, timeout=180)
    return {"ok": r.returncode == 0, "saida": (r.stdout + r.stderr).strip()}

def montar_folha(ids, arquivo):
    cel_w, cel_h, cols = 312, 430, 5
    linhas = (len(ids) + cols - 1) // cols
    folha = Image.new("RGB", (cols * cel_w, linhas * cel_h + 10), (22, 22, 20))
    coladas, faltando = 0, []
    for i, cid in enumerate(ids):
        p = RENDERS / f"{cid}.png"
        if not p.exists():
            faltando.append(cid)
            continue
        im = Image.open(p).convert("RGB").resize((cel_w, cel_h), Image.LANCZOS)
        folha.paste(im, ((i % cols) * cel_w, (i // cols) * cel_h + 5))
        coladas += 1
    destino = RENDERS / Path(arquivo).name
    folha.save(destino, quality=95)
    return {"ok": True, "arquivo": destino.name, "cartas": coladas,
            "faltando": faltando,
            "tamanho": f"{folha.size[0]}x{folha.size[1]}"}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _img(self, im, formato="JPEG", qualidade=85):
        import io
        buf = io.BytesIO()
        im.save(buf, formato, quality=qualidade)
        corpo = buf.getvalue()
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg" if formato == "JPEG" else "image/png")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _arquivo(self, caminho, tipo):
        if not caminho or not caminho.exists():
            return self._json({"erro": "arquivo não encontrado"}, 404)
        corpo = caminho.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path == "/":
                corpo = PAGINA.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            elif u.path == "/api/cartas":
                db = carregar_db()
                leves = [{**{k: c.get(k) for k in ("id", "nome", "cor", "raridade", "tipo", "cmc")},
                          "par": c.get("par"),
                          "power": c.get("power", 5.0),
                          "arte": (c.get("arte") or {}).get("status")}
                         for c in db["cartas"]]
                self._json({"cartas": leves, "total": len(leves)})
            elif u.path.startswith("/api/carta/"):
                db = carregar_db()
                c = achar(db, u.path.split("/")[-1])
                self._json(c if c else {"erro": "carta não encontrada"},
                           200 if c else 404)
            elif u.path.startswith("/render/"):
                cid = u.path.split("/")[-1].replace(".png", "")
                self._arquivo(RENDERS / f"{cid}.png", "image/png")
            elif u.path.startswith("/arte/"):
                db = carregar_db()
                c = achar(db, u.path.split("/")[-1])
                self._arquivo(caminho_arte(c) if c else None, "image/jpeg")
            elif u.path == "/api/corte":
                db = carregar_db()
                c = achar(db, q.get("id", [""])[0])
                if not c:
                    return self._json({"erro": "carta não encontrada"}, 404)
                fx = float(q.get("x", ["0.5"])[0]); fy = float(q.get("y", ["0.38"])[0])
                self._img(corte_preview(c, fx, fy))
            elif u.path == "/api/downloads":
                exts = {".jpg", ".jpeg", ".png", ".webp"}
                arquivos = []
                if DOWNLOADS.exists():
                    for p in sorted(DOWNLOADS.iterdir(), key=lambda p: -p.stat().st_mtime):
                        if p.is_file() and p.suffix.lower() in exts:
                            arquivos.append({"nome": p.name,
                                             "kb": round(p.stat().st_size / 1024)})
                self._json({"arquivos": arquivos})
            elif u.path == "/api/folhas":
                folhas = sorted(p.name for p in RENDERS.glob("folha-*.jpg"))
                self._json({"folhas": folhas})
            else:
                self._json({"erro": "rota não encontrada"}, 404)
        except Exception as e:
            self._json({"erro": f"{type(e).__name__}: {e}"}, 500)

    def do_POST(self):
        u = urlparse(self.path)
        try:
            corpo = self._body()
            if u.path == "/api/salvar":
                db = carregar_db()
                c = achar(db, corpo.get("id", ""))
                if not c:
                    return self._json({"erro": "carta não encontrada"}, 404)
                for campo in CAMPOS:
                    if campo in corpo:
                        valor = corpo[campo]
                        if campo in ("poder", "resistencia", "lealdade"):
                            if valor in ("", None):
                                valor = None
                            elif campo in ("poder", "resistencia") and str(valor).strip().upper() in ("*", "X"):
                                valor = str(valor).strip().upper()
                            else:
                                valor = int(valor)
                        if campo == "caixa_estendida":
                            valor = bool(valor)
                        if campo == "moldura" and valor == "":
                            c.pop("moldura", None)
                            continue
                        if campo == "caixa_alpha":
                            if valor in ("", None):
                                c.pop("caixa_alpha", None)
                                continue
                            try:
                                c["caixa_alpha"] = max(0, min(100, int(float(valor))))
                            except (TypeError, ValueError):
                                c.pop("caixa_alpha", None)
                            continue
                        if campo == "caixa":
                            if valor not in ("reforcada", "solida"):
                                c.pop("caixa", None)
                                continue
                            c["caixa"] = valor
                            continue
                        c[campo] = valor
                if "power" in corpo:
                    try:
                        c["power"] = round(max(0.0, min(10.0, float(corpo["power"]))), 1)
                    except (TypeError, ValueError):
                        c["power"] = 5.0
                if "foco" in corpo:
                    c.setdefault("arte", {})["foco"] = {
                        "x": round(float(corpo["foco"]["x"]), 3),
                        "y": round(float(corpo["foco"]["y"]), 3)}
                if corpo.get("fantasma") is not None:
                    c.setdefault("arte", {})["fantasma"] = round(float(corpo["fantasma"]), 2)
                if corpo.get("fantasma2") is not None:
                    c.setdefault("arte", {})["fantasma2"] = round(float(corpo["fantasma2"]), 2)
                if "par" in corpo:
                    novo_par = (corpo.get("par") or "").strip()
                    antigo_par = c.get("par")
                    if antigo_par and antigo_par != novo_par:
                        outro = achar(db, antigo_par)
                        if outro and outro.get("par") == c["id"]:
                            outro.pop("par", None); outro.pop("dupla_face", None)
                    if novo_par and novo_par != c["id"] and achar(db, novo_par):
                        outro = achar(db, novo_par)
                        ex = outro.get("par")
                        if ex and ex != c["id"]:
                            exc = achar(db, ex)
                            if exc and exc.get("par") == outro["id"]:
                                exc.pop("par", None); exc.pop("dupla_face", None)
                        outro["dupla_face"] = True; outro["par"] = c["id"]
                        c["dupla_face"] = True; c["par"] = novo_par
                    else:
                        c.pop("par", None); c.pop("dupla_face", None)
                c["cmc"] = cmc_de(c.get("custo"))
                salvar_db(db)
                self._json({"ok": True, "cmc": c["cmc"]})
            elif u.path == "/api/nova":
                serie = (corpo.get("serie") or "AU-R").strip()
                nome = (corpo.get("nome") or "").strip()
                if not nome:
                    return self._json({"erro": "dê um nome pra carta"}, 400)
                db = carregar_db()
                nums = []
                for c in db["cartas"]:
                    if c["id"].startswith(serie + "-"):
                        try:
                            nums.append(int(c["id"].rsplit("-", 1)[1]))
                        except ValueError:
                            pass
                nid = f"{serie}-{(max(nums) + 1) if nums else 1:03d}"
                sufixo = serie.split("-", 1)[1] if "-" in serie else serie
                nova = {"id": nid, "nome": nome, "aba_origem": sufixo,
                        "raridade": "C",
                        "cor": sufixo if sufixo in ("W", "U", "B", "R", "G") else "",
                        "cmc": 0, "custo": "", "tipo": "",
                        "palavras_chave": None, "texto": None, "poder": None,
                        "resistencia": None, "lealdade": None, "flavor": None,
                        "artista": "Falco", "power": 5.0,
                        "arte": {"arquivo": None, "status": "pendente",
                                 "foco": {"x": 0.5, "y": 0.5}},
                        "fontes": []}
                db["cartas"].append(nova)
                salvar_db(db)
                self._json({"ok": True, "carta": nova})
            elif u.path.startswith("/api/render/"):
                cid = u.path.split("/")[-1]
                self._json(rodar_render(cid))
            elif u.path == "/api/render-lote":
                resultados = {}
                for cid in corpo.get("ids", []):
                    resultados[cid] = rodar_render(cid)["ok"]
                self._json({"ok": all(resultados.values()), "resultados": resultados})
            elif u.path == "/api/importar":
                cid = corpo.get("id", "")
                nome = Path(corpo.get("arquivo", "")).name
                origem = DOWNLOADS / nome
                if not origem.exists():
                    return self._json({"erro": "arquivo não está na Downloads"}, 404)
                db = carregar_db()
                c = achar(db, cid)
                if not c:
                    return self._json({"erro": "carta não encontrada"}, 404)
                destino = BASE / "assets" / "artes" / f"{cid}.jpg"
                if destino.exists():
                    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
                    shutil.copy2(destino, destino.parent / f"reserva-{cid}-{carimbo}.jpg")
                im = Image.open(origem).convert("RGB")
                im.save(destino, quality=95)
                c.setdefault("arte", {})["arquivo"] = f"assets/artes/{cid}.jpg"
                c["arte"]["status"] = "baixada"
                salvar_db(db)
                if corpo.get("apagar", True):
                    origem.unlink()
                self._json({"ok": True, "destino": str(destino.relative_to(BASE))})
            elif u.path == "/api/powers":
                db = carregar_db()
                ajustes = corpo.get("ajustes", {})
                n = 0
                for cid, val in ajustes.items():
                    c = achar(db, cid)
                    if c is None:
                        continue
                    try:
                        c["power"] = round(max(0.0, min(10.0, float(val))), 1)
                        n += 1
                    except (TypeError, ValueError):
                        pass
                salvar_db(db)
                self._json({"ok": True, "ajustadas": n})
            elif u.path == "/api/folha":
                self._json(montar_folha(corpo.get("ids", []), corpo.get("arquivo", "")))
            else:
                self._json({"erro": "rota não encontrada"}, 404)
        except Exception as e:
            self._json({"erro": f"{type(e).__name__}: {e}"}, 500)

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Bancada do Set — Aura e Umbra</title>
<style>
:root{color-scheme:dark}
body{margin:0;font-family:system-ui,sans-serif;background:#17171c;color:#eee}
header{display:flex;gap:10px;align-items:center;padding:10px 14px;background:#202027;position:sticky;top:0;z-index:5;flex-wrap:wrap}
header b{font-size:17px}
input,select,textarea,button{background:#2a2a33;color:#eee;border:1px solid #444;border-radius:6px;padding:6px 8px;font-size:14px}
button{cursor:pointer;background:#3a3f52}
button:hover{background:#49506a}
button.principal{background:#7a4d12;border-color:#a8701f}
button.principal:hover{background:#96630f}
main{display:grid;grid-template-columns:300px 400px 1fr;gap:14px;padding:14px;align-items:start}
#lista{overflow-y:auto;max-height:calc(100vh - 90px);display:flex;flex-direction:column;gap:4px}
#lista button{text-align:left;background:#22222a;white-space:normal;overflow:visible;flex:none;line-height:1.35;padding:7px 9px}
#lista button.sel{background:#4a3a14;border-color:#a8701f}
#lista .meta{opacity:.6;font-size:11px}
img.carta{width:100%;border-radius:10px;background:#000}
label{display:block;font-size:12px;opacity:.85;margin:10px 0 3px}
textarea{width:100%;box-sizing:border-box;min-height:64px}
input[type=text],input[type=number]{width:100%;box-sizing:border-box}
.linha{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.linha2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
input[type=range]{width:100%}
#status{font-size:13px;min-height:18px;color:#9fd49f;white-space:pre-wrap}
.peq{font-size:12px;opacity:.75}
table{border-collapse:collapse;width:100%}
td,th{border-bottom:1px solid #333;padding:4px 6px;font-size:13px;text-align:left}
tr.grp td{background:#26262f;font-weight:bold;border-top:2px solid #444}
.resumo{background:#202027;border:1px solid #3a3a44;border-radius:8px;padding:8px 12px;min-width:110px}
.resumo b{font-size:18px;display:block}
input.pw{width:72px}
.barra{display:flex;align-items:center;gap:8px;margin:3px 0;font-size:12px}
.barra .trilho{flex:1;background:#26262f;border-radius:4px;height:14px;overflow:hidden}
.barra .enche{height:14px;border-radius:4px}
.barra .rot{width:110px;text-align:right;opacity:.85}
.barra .val{width:70px;opacity:.85}
</style></head><body>
<header>
<b>Bancada do Set</b><span class="peq">v1.9</span>
<button id="btnVistaEditor" class="principal">Editor</button>
<button id="btnVistaAnalise">Análise</button>
<select id="filtroCor"></select>
<input id="busca" type="search" placeholder="buscar nome ou id..." style="width:200px">
<span id="contagem" class="peq"></span>
<span id="status"></span>
<br>
<select id="novaSerie"><option>AU-W</option><option>AU-U</option><option>AU-B</option><option selected>AU-R</option><option>AU-G</option><option>AU-L</option><option>AU-I</option><option>AU-BT</option><option>AU-Ciclos</option></select>
<input id="novaNome" type="text" placeholder="nome da carta nova..." style="width:200px">
<button id="btnNova">＋ Adicionar carta</button>
</header>
<main id="vistaEditor">
<div id="lista"></div>
<div>
<img id="preview" class="carta" alt="render" style="visibility:hidden">
<div class="linha2" style="margin-top:8px">
<button id="btnRender" class="principal">Regenerar carta</button>
<button id="btnFolha">Regenerar folha (filtro atual)</button>
</div>
<label>Folha de destino (ou crie uma nova)</label>
<div class="linha2">
<select id="selFolha"></select>
<input id="novaFolha" type="text" placeholder="nova: folha-vermelha.jpg">
</div>
<label>Arte atual / corte pelo foco</label>
<img id="corte" class="carta" alt="corte" style="visibility:hidden">
</div>
<div id="form">
<label>Nome</label><input id="f_nome" type="text">
<div class="linha">
<div><label>Custo</label><input id="f_custo" type="text"></div>
<div><label>CMC (auto)</label><input id="f_cmc" type="text" disabled></div>
<div><label>Raridade</label><select id="f_raridade" style="width:100%">
<option>C</option><option>I</option><option>R</option><option>M</option><option>E</option></select></div>
</div>
<label>Tipo</label><input id="f_tipo" type="text">
<div class="linha">
<div><label>Cor</label><input id="f_cor" type="text"></div>
<div><label>Poder (número, * ou X)</label><input id="f_poder" type="text"></div>
<div><label>Resistência (número, * ou X)</label><input id="f_resistencia" type="text"></div>
</div>
<div class="linha">
<div><label>Lealdade</label><input id="f_lealdade" type="number"></div>
<div><label>Power lvl (0–10, termômetro)</label><input id="f_power" type="number" min="0" max="10" step="0.5"></div>
<div><label>Opacidade da caixa % (vazio = padrao)</label><input id="f_moldura" type="number" min="0" max="100" step="1" placeholder="55"></div>
</div>
<label>Dupla-face: frente/verso (par)</label>
<select id="f_par" style="width:100%"></select>
<label>Palavras-chave (separadas por vírgula)</label><input id="f_palavras" type="text">
<label>Texto</label><textarea id="f_texto"></textarea>
<label>Flavour</label><textarea id="f_flavor"></textarea>
<label>Foco X: <span id="vx"></span></label>
<input id="f_fx" type="range" min="0" max="1" step="0.005">
<label>Foco Y: <span id="vy"></span></label>
<input id="f_fy" type="range" min="0" max="1" step="0.005">
<div id="boxFantasma" style="display:none">
<label>Tamanho do fantasma — <span id="lblFan1"></span>: <span id="vfan"></span></label>
<input id="f_fantasma" type="range" min="0.5" max="1.6" step="0.05" style="width:100%">
</div>
<div id="boxFantasma2" style="display:none">
<label>Tamanho do fantasma — <span id="lblFan2"></span>: <span id="vfan2"></span></label>
<input id="f_fantasma2" type="range" min="0.5" max="1.6" step="0.05" style="width:100%">
</div>
<label style="display:flex;gap:8px;align-items:center;margin-top:12px">
<input id="f_bigbox" type="checkbox" style="width:auto"> Caixa estendida (bigbox)</label>
<div class="linha2" style="margin-top:12px">
<button id="btnSalvar" class="principal">Salvar</button>
<button id="btnSalvarRender" class="principal">Salvar e regenerar</button>
</div>
<label>Importar arte da Downloads</label>
<div class="linha2">
<select id="selDown"></select>
<button id="btnImportar">Importar (apaga da Downloads)</button>
</div>
<button id="btnDownRefresh" style="margin-top:6px">↻ Buscar de novo na Downloads (sem F5)</button>
<p class="peq">Salvar grava no cartas-db.json com backup automático em dados/backups/.
A arte antiga vira reserva-&lt;ID&gt;-&lt;data&gt;.jpg. Commit continua pelo git.</p>
</div>
</main>
<section id="vistaAnalise" style="display:none;padding:14px">
<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
<b style="font-size:16px">Análise do Set</b>
<select id="aGrupo"><option value="cor">Agrupar: Cor</option><option value="tipo">Agrupar: Tipo</option><option value="tribo">Agrupar: Tribo</option><option value="raridade">Agrupar: Raridade</option><option value="nenhum">Sem agrupar</option></select>
<select id="aCor"></select>
<select id="aTipo"></select>
<select id="aTribo"></select>
<input id="aBusca" type="search" placeholder="buscar nome ou id..." style="width:180px">
<button id="btnSalvarPowers" class="principal">Salvar ajustes de power</button>
<span id="aStatus" class="peq"></span>
</div>
<div id="aResumo" style="display:flex;gap:10px;flex-wrap:wrap;margin:12px 0"></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start">
<div><h4 style="margin:4px 0">Curva de mana (empilhada por cor)</h4><div id="aCurva"></div><div id="aLegenda" class="peq" style="margin-top:6px"></div></div>
<div><h4 style="margin:4px 0">Distribuição</h4><div id="aDist"></div></div>
</div>
<div id="aTabela" style="margin-top:16px"></div>
</section>
<script>
let cartas=[], atual=null, filtroIds=[];
const $=id=>document.getElementById(id);
function status(t){$("status").textContent=t}
async function api(url,opt){const r=await fetch(url,opt);return r.json()}
async function iniciar(){
  const d=await api("/api/cartas"); cartas=d.cartas;
  const cores=["Todas",...new Set(cartas.map(c=>c.cor||"—"))];
  $("filtroCor").innerHTML=cores.map(c=>`<option>${c}</option>`).join("");
  const f=await api("/api/folhas");
  $("selFolha").innerHTML=f.folhas.map(x=>`<option>${x}</option>`).join("");
  desenharLista(); atualizarDownloads();
}
function desenharLista(){
  const cor=$("filtroCor").value, q=$("busca").value.toLowerCase();
  filtroIds=cartas.filter(c=>(cor==="Todas"||(c.cor||"—")===cor)&&
    (c.nome.toLowerCase().includes(q)||c.id.toLowerCase().includes(q)));
  $("contagem").textContent=filtroIds.length+" cartas";
  $("lista").innerHTML=filtroIds.map(c=>
    `<button data-id="${c.id}" class="${atual&&atual.id===c.id?"sel":""}">${c.id.replace("AU-","")} · ${c.nome}<br><span class="meta">${c.tipo||""} · ${c.raridade||""}${c.par?" · ⇄ par "+c.par.replace("AU-",""):""}${c.arte!=="baixada"?" · sem arte":""}</span></button>`).join("");
  document.querySelectorAll("#lista button").forEach(b=>b.onclick=()=>abrir(b.dataset.id));
}
$("btnNova").onclick=async()=>{
  const nome=$("novaNome").value.trim();
  if(!nome){status("Dê um nome pra carta nova.");return}
  const r=await api("/api/nova",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({serie:$("novaSerie").value,nome})});
  if(r.erro){status("Erro: "+r.erro);return}
  $("novaNome").value="";
  const d=await api("/api/cartas"); cartas=d.cartas;
  if([...$("filtroCor").options].some(o=>o.value===(r.carta.cor||"—"))) $("filtroCor").value=r.carta.cor||"—";
  desenharLista();
  status("Carta criada: "+r.carta.id+" · "+r.carta.nome+" — edite os campos e salve.");
  abrir(r.carta.id);
};
async function abrir(id){
  atual=await api("/api/carta/"+id);
  const f0=(atual.arte&&atual.arte.foco)||{x:.5,y:.38};
  $("f_fx").value=f0.x; $("f_fy").value=f0.y;
  recarregarPreview(); atualizarCorte();
  $("f_nome").value=atual.nome||""; $("f_custo").value=atual.custo||"";
  $("f_cmc").value=atual.cmc??""; $("f_raridade").value=atual.raridade||"C";
  $("f_tipo").value=atual.tipo||""; $("f_cor").value=atual.cor||"";
  $("f_poder").value=atual.poder??""; $("f_resistencia").value=atual.resistencia??"";
  $("f_lealdade").value=atual.lealdade??""; $("f_moldura").value=atual.caixa_alpha??"";
  $("f_power").value=atual.power??5;
  $("f_palavras").value=atual.palavras_chave||"";
  $("f_texto").value=atual.texto||""; $("f_flavor").value=atual.flavor||"";
  const f=(atual.arte&&atual.arte.foco)||{x:.5,y:.38};
  $("f_fx").value=f.x; $("f_fy").value=f.y;
  const ehTerreno=(atual.tipo||"").startsWith("Terreno");
  const basicos=["Planície","Ilha","Pântano","Montanha","Floresta"].filter(b=>(atual.tipo||"").includes(b));
  $("boxFantasma").style.display=(ehTerreno&&basicos.length>=1)?"block":"none";
  $("boxFantasma2").style.display=(ehTerreno&&basicos.length>=2)?"block":"none";
  $("lblFan1").textContent=basicos[0]||""; $("lblFan2").textContent=basicos[1]||"";
  $("f_fantasma").value=(atual.arte&&atual.arte.fantasma)||1;
  $("f_fantasma2").value=(atual.arte&&atual.arte.fantasma2)||1;
  $("vfan").textContent=$("f_fantasma").value; $("vfan2").textContent=$("f_fantasma2").value;
  $("f_bigbox").checked=!!atual.caixa_estendida;
  $("f_par").innerHTML=`<option value="">— sem par (uma face só) —</option>`+
    cartas.filter(x=>x.id!==atual.id).map(x=>`<option value="${x.id}" ${atual.par===x.id?"selected":""}>${x.id.replace("AU-","")} · ${x.nome}</option>`).join("");
  desenharLista(); atualizarCorte(); recarregarPreview(); atualizarDownloads();
}
function recarregarPreview(){ if(atual){ $("preview").style.visibility="visible"; $("preview").src="/render/"+atual.id+".png?t="+Date.now() } }
let timer=null;
function atualizarCorte(){
  if(!atual) return;
  $("vx").textContent=$("f_fx").value; $("vy").textContent=$("f_fy").value;
  clearTimeout(timer);
  timer=setTimeout(()=>{ $("corte").style.visibility="visible"; $("corte").src=`/api/corte?id=${atual.id}&x=${$("f_fx").value}&y=${$("f_fy").value}&t=`+Date.now() },120);
}
function coletar(){
  return {id:atual.id, nome:$("f_nome").value, custo:$("f_custo").value,
    raridade:$("f_raridade").value, tipo:$("f_tipo").value, cor:$("f_cor").value,
    poder:$("f_poder").value, resistencia:$("f_resistencia").value,
    lealdade:$("f_lealdade").value, caixa_alpha:$("f_moldura").value,
    power:parseFloat($("f_power").value||"5"),
    par:$("f_par").value,
    palavras_chave:$("f_palavras").value.trim()||null,
    texto:$("f_texto").value, flavor:$("f_flavor").value||null,
    caixa_estendida:$("f_bigbox").checked,
    fantasma:($("f_tipo").value||"").startsWith("Terreno")?parseFloat($("f_fantasma").value):null,
    fantasma2:($("boxFantasma2").style.display!=="none")?parseFloat($("f_fantasma2").value):null,
    foco:{x:parseFloat($("f_fx").value), y:parseFloat($("f_fy").value)}};
}
async function salvar(){
  const r=await api("/api/salvar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(coletar())});
  status(r.ok?"Salvo ✓ (backup feito)":"Erro: "+r.erro);
  if(r.ok){ const d=await api("/api/cartas"); cartas=d.cartas; desenharLista(); }
  return r.ok;
}
async function regenerar(){
  status("Regenerando "+atual.id+"...");
  const r=await api("/api/render/"+atual.id,{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"});
  status(r.ok?"Render ok ✓":"Render falhou: "+(r.saida||""));
  recarregarPreview(); return r.ok;
}
async function atualizarDownloads(){
  const d=await api("/api/downloads");
  $("selDown").innerHTML=d.arquivos.map(a=>`<option value="${a.nome}">${a.nome} (${a.kb} KB)</option>`).join("")||"<option value=''>Downloads vazia</option>";
}
$("filtroCor").onchange=desenharLista; $("busca").oninput=desenharLista;
$("f_fx").oninput=atualizarCorte; $("f_fy").oninput=atualizarCorte;
$("f_fantasma").oninput=()=>{ $("vfan").textContent=$("f_fantasma").value };
$("f_fantasma2").oninput=()=>{ $("vfan2").textContent=$("f_fantasma2").value };
$("btnSalvar").onclick=salvar;
$("btnSalvarRender").onclick=async()=>{ if(await salvar()) await regenerar() };
$("btnRender").onclick=regenerar;
$("btnImportar").onclick=async()=>{
  const arq=$("selDown").value; if(!arq) return;
  const r=await api("/api/importar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:atual.id,arquivo:arq,apagar:true})});
  status(r.ok?"Arte importada ✓ "+r.destino:"Erro: "+r.erro);
  if(r.ok){ atualizarDownloads(); atualizarCorte(); }
};
$("btnDownRefresh").onclick=async()=>{ await atualizarDownloads(); status("Downloads verificada: "+$("selDown").options.length+" arquivo(s) na lista.") };
$("btnFolha").onclick=async()=>{
  const ids=filtroIds.map(c=>c.id);
  let arquivo=$("novaFolha").value.trim()||$("selFolha").value;
  if(!arquivo){status("Escolha uma folha existente ou digite um nome novo.");return}
  if(!/\.jpe?g$/i.test(arquivo)) arquivo+=".jpg";
  status("Regenerando "+ids.length+" cartas + folha...");
  const r=await api("/api/render-lote",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ids})});
  const falhas=Object.entries(r.resultados||{}).filter(([k,v])=>!v).map(([k])=>k);
  const f=await api("/api/folha",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ids,arquivo})});
  status(f.ok?("Folha ok ✓ "+f.arquivo+" ("+f.cartas+" cartas, "+f.tamanho+")"
    +(f.faltando&&f.faltando.length?" · sem render: "+f.faltando.join(", "):"")
    +(falhas.length?" · render falhou: "+falhas.join(", "):"")):"Erro na folha: "+f.erro);
  const fl=await api("/api/folhas"); $("selFolha").innerHTML=fl.folhas.map(x=>`<option>${x}</option>`).join("");
  $("selFolha").value=arquivo; $("novaFolha").value="";
  recarregarPreview();
};
// ---------- ABA ANÁLISE (v1.9) ----------
const CORES_NOME={W:"Branco",U:"Azul",B:"Preto",R:"Vermelho",G:"Verde"};
const CORES_HEX={Branco:"#e8e3c8",Azul:"#4a7fb5",Preto:"#5a5a5a",Vermelho:"#b5503f",Verde:"#4f8f57",Multicolor:"#b58a3f",Incolor:"#8a8378",Terrenos:"#7a6a53"};
let aPowers={};
function bucketCor(c){
  const cor=(c.cor||"").trim();
  if(cor==="Terreno") return "Terrenos";
  if(!cor||cor==="I") return "Incolor";
  const letras=cor.replace(/[^WUBRG]/g,"");
  if(letras.length>1) return "Multicolor";
  return CORES_NOME[letras]||"Incolor";
}
function rotuloCor(c){
  const cor=(c.cor||"").trim();
  if(cor==="Terreno") return "Terrenos";
  if(!cor||cor==="I") return "Incolor";
  const letras=cor.replace(/[^WUBRG]/g,"");
  if(letras.length>1) return "Multicolor ("+letras.split("").join("")+")";
  return CORES_NOME[letras]||cor;
}
function tipoPrincipal(c){
  const t=c.tipo||"";
  for(const k of ["Criatura","Planeswalker","Batalha","Encantamento","Mágica Instantânea","Feitiço","Artefato","Terreno"])
    if(t.includes(k)) return k;
  return t.split(" - ")[0]||"—";
}
function tribo(c){
  const t=c.tipo||"";
  const partes=t.split(" - ");
  if(partes.length>1){ const sub=partes[1].trim().split(/\s+/)[0]; if(sub) return sub; }
  return tipoPrincipal(c);
}
function chaveGrupo(c,modo){
  if(modo==="cor") return rotuloCor(c);
  if(modo==="tipo") return tipoPrincipal(c);
  if(modo==="tribo") return tribo(c);
  if(modo==="raridade") return c.raridade||"—";
  return "Todas";
}
function aFiltradas(){
  const cor=$("aCor").value, tp=$("aTipo").value, tr=$("aTribo").value, q=$("aBusca").value.toLowerCase();
  return cartas.filter(c=>(cor==="Todas"||bucketCor(c)===cor)&&(tp==="Todos"||tipoPrincipal(c)===tp)&&
    (tr==="Todas"||tribo(c)===tr)&&(!q||c.nome.toLowerCase().includes(q)||c.id.toLowerCase().includes(q)));
}
function media(a){ return a.length? a.reduce((s,x)=>s+x,0)/a.length : 0 }
function barrasHTML(contagens,total,corFixa){
  const max=Math.max(1,...Object.values(contagens));
  return Object.entries(contagens).sort((a,b)=>b[1]-a[1]).map(([k,v])=>
    `<div class="barra"><span class="rot">${k}</span><span class="trilho"><div class="enche" style="width:${(v/max*100).toFixed(1)}%;background:${corFixa||CORES_HEX[k]||"#6a72a0"}"></div></span><span class="val">${v} · ${(v/total*100).toFixed(1)}%</span></div>`).join("");
}
function desenharAnalise(){
  const lista=aFiltradas();
  const total=lista.length||1;
  const pm=media(lista.map(c=>parseFloat(c.power??5)));
  const cm=media(lista.map(c=>c.cmc||0));
  const porCor={}; lista.forEach(c=>{const b=bucketCor(c); (porCor[b]=porCor[b]||[]).push(parseFloat(c.power??5))});
  $("aResumo").innerHTML=
    `<div class="resumo">Cartas<b>${lista.length}</b></div>`+
    `<div class="resumo">Power médio<b>${pm.toFixed(2)}</b></div>`+
    `<div class="resumo">CMC médio<b>${cm.toFixed(2)}</b></div>`+
    Object.entries(porCor).sort((a,b)=>b[1].length-a[1].length).map(([k,v])=>
      `<div class="resumo">${k} · ${v.length}<b>${media(v).toFixed(2)}</b></div>`).join("");
  // curva empilhada por cor
  const buckets=[...Array(8).keys()].map(i=>i).concat(["8+"]);
  const pilha={}; buckets.forEach(b=>pilha[b]={});
  let maxPilha=1;
  lista.forEach(c=>{ const cmc=Math.min(c.cmc||0,8); const b=cmc===8?"8+":cmc; const cor=bucketCor(c);
    pilha[b][cor]=(pilha[b][cor]||0)+1; });
  buckets.forEach(b=>{ const s=Object.values(pilha[b]).reduce((x,y)=>x+y,0); if(s>maxPilha) maxPilha=s; });
  const alt=170, larg=46, gap=16;
  let svg=`<svg width="${buckets.length*(larg+gap)}" height="${alt+22}">`;
  buckets.forEach((b,i)=>{ let y=alt; const x=i*(larg+gap);
    for(const [cor,v] of Object.entries(pilha[b])){ const h=v/maxPilha*(alt-14); y-=h;
      svg+=`<rect x="${x}" y="${y}" width="${larg}" height="${h}" fill="${CORES_HEX[cor]||"#888"}"><title>${cor}: ${v}</title></rect>`; }
    const tot=Object.values(pilha[b]).reduce((x,y)=>x+y,0);
    svg+=`<text x="${x+larg/2}" y="${y-4}" fill="#eee" font-size="12" text-anchor="middle">${tot||""}</text>`;
    svg+=`<text x="${x+larg/2}" y="${alt+16}" fill="#aaa" font-size="12" text-anchor="middle">${b}</text>`; });
  svg+="</svg>";
  $("aCurva").innerHTML=svg;
  $("aLegenda").innerHTML=Object.keys(CORES_HEX).map(k=>`<span style="color:${CORES_HEX[k]}">■</span> ${k}`).join(" · ");
  // distribuição: cor, cmc, tipos
  const cc={}, cm2={}, tp={};
  lista.forEach(c=>{ cc[bucketCor(c)]=(cc[bucketCor(c)]||0)+1; const k="CMC "+Math.min(c.cmc||0,8)+( (c.cmc||0)>=8?"+":""); cm2[k]=(cm2[k]||0)+1; tp[tipoPrincipal(c)]=(tp[tipoPrincipal(c)]||0)+1; });
  $("aDist").innerHTML="<div class='peq'>Por cor</div>"+barrasHTML(cc,total)+
    "<div class='peq' style='margin-top:8px'>Por CMC</div>"+barrasHTML(cm2,total,"#6a72a0")+
    "<div class='peq' style='margin-top:8px'>Por tipo</div>"+barrasHTML(tp,total,"#7a6a9a");
  // tabela agrupada com power editável
  const modo=$("aGrupo").value;
  const grupos={};
  lista.forEach(c=>{ const k=chaveGrupo(c,modo); (grupos[k]=grupos[k]||[]).push(c); });
  const ordem=Object.keys(grupos).sort((a,b)=>grupos[b].length-grupos[a].length);
  let html="<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>CMC</th><th>Power</th></tr>";
  for(const g of ordem){
    const gs=grupos[g];
    html+=`<tr class="grp"><td colspan="3">${g} — ${gs.length} cartas</td><td>cmc médio ${media(gs.map(c=>c.cmc||0)).toFixed(1)}</td><td>power médio ${media(gs.map(c=>parseFloat(c.power??5))).toFixed(2)}</td></tr>`;
    for(const c of gs.sort((a,b)=>a.id.localeCompare(b.id)))
      html+=`<tr><td>${c.id.replace("AU-","")}</td><td>${c.nome}</td><td>${c.tipo||""}</td><td>${c.cmc??""}</td><td><input class="pw" type="number" min="0" max="10" step="0.5" data-id="${c.id}" value="${c.power??5}"></td></tr>`;
  }
  $("aTabela").innerHTML=html+"</table>";
  document.querySelectorAll("input.pw").forEach(inp=>inp.onchange=()=>{ aPowers[inp.dataset.id]=parseFloat(inp.value||"5"); $("aStatus").textContent=Object.keys(aPowers).length+" ajuste(s) de power pendente(s)"; });
}
function prepararAnalise(){
  const d=api("/api/cartas");
  d.then(r=>{ cartas=r.cartas;
    const encher=(id,vals,def)=>{ $(id).innerHTML=[def,...vals].map(v=>`<option>${v}</option>`).join(""); };
    encher("aCor",[...new Set(cartas.map(bucketCor))].sort(),"Todas");
    encher("aTipo",[...new Set(cartas.map(tipoPrincipal))].sort(),"Todos");
    encher("aTribo",[...new Set(cartas.map(tribo))].sort(),"Todas");
    desenharAnalise();
  });
}
$("btnVistaEditor").onclick=()=>{ $("vistaEditor").style.display="grid"; $("vistaAnalise").style.display="none"; $("btnVistaEditor").className="principal"; $("btnVistaAnalise").className=""; };
$("btnVistaAnalise").onclick=()=>{ $("vistaEditor").style.display="none"; $("vistaAnalise").style.display="block"; $("btnVistaAnalise").className="principal"; $("btnVistaEditor").className=""; prepararAnalise(); };
for(const id of ["aGrupo","aCor","aTipo","aTribo"]) $(id).onchange=desenharAnalise;
$("aBusca").oninput=desenharAnalise;
$("btnSalvarPowers").onclick=async()=>{
  if(!Object.keys(aPowers).length){ $("aStatus").textContent="Nenhum ajuste pendente."; return }
  const r=await api("/api/powers",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ajustes:aPowers})});
  $("aStatus").textContent=r.ok?("Power salvo ✓ "+r.ajustadas+" carta(s) ajustada(s)"):"Erro: "+r.erro;
  if(r.ok){ aPowers={}; prepararAnalise(); }
};
iniciar();
</script></body></html>
"""

if __name__ == "__main__":
    porta = 8765
    if "--porta" in sys.argv:
        porta = int(sys.argv[sys.argv.index("--porta") + 1])
    print(f"Bancada do Set em http://localhost:{porta}  (repo: {BASE})")
    ThreadingHTTPServer(("127.0.0.1", porta), Handler).serve_forever()

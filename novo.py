"""Coloca uma matéria nova no site do Portal Luziense e gera as páginas de novo.
uso:
  python3 novo.py --titulo "..." --fina "..." --texto texto.txt --foto foto.jpg --assunto 0.2,0.1,0.8,0.6 --editoria santa-luzia [--credito "Foto: ..."]
  python3 novo.py --denuncia --titulo "..." --bairro "SÃO BENEDITO" --texto texto.txt --foto foto.jpg --assunto 0.2,0.1,0.8,0.6   (entra também no mural)
editorias: santa-luzia politica esporte cultura regiao-metropolitana minas-gerais negocios mundo
Depois: git add -A && git commit -m "Matéria nova" && git push   (o GitHub Pages publica em 1 a 2 minutos)
O texto pode ser .txt (parágrafos separados por linha em branco) ou .html."""
import argparse, json, os, re, shutil, subprocess, unicodedata, datetime, html
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--titulo', required=True); ap.add_argument('--fina', default=''); ap.add_argument('--texto', required=True)
ap.add_argument('--foto', required=True); ap.add_argument('--editoria', default='santa-luzia'); ap.add_argument('--credito', default='')
ap.add_argument('--assunto', required=True, help='x0,y0,x1,y1 de 0 a 1: o que não pode ser cortado (cabeça e peito, grupo, veículo...)')
ap.add_argument('--denuncia', action='store_true'); ap.add_argument('--bairro', default='Santa Luzia'); ap.add_argument('--status', default='Publicada')
a = ap.parse_args()
ED = 'santa-luzia politica esporte cultura regiao-metropolitana minas-gerais negocios mundo'.split()
if a.editoria not in ED: raise SystemExit('editoria inválida: ' + a.editoria)
s = unicodedata.normalize('NFD', a.titulo.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
slug = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:80]
N = json.load(open(f'{R}/dados/noticias.json'))
if any(n['slug'] == slug for n in N): raise SystemExit('JÁ EXISTE no site: ' + slug)
nid = str(max([int(n['id']) for n in N if str(n['id']).isdigit()] + [30000]) + 1)
# foto: 16:9, 1280x720, sem margem (preenche o quadro)
im = Image.open(a.foto).convert('RGB'); W, H = im.size; alvo = 16 / 9
# Israel, 22/12/2026: a foto ocupa a tela toda e o assunto principal fica sempre inteiro
bx = [float(v) for v in a.assunto.split(',')]
if len(bx) != 4 or not (0 <= bx[0] < bx[2] <= 1 and 0 <= bx[1] < bx[3] <= 1): raise SystemExit('--assunto inválido')
cw, ch = (int(H * alvo), H) if W / H > alvo else (W, int(W / alvo))
x = min(max(int((bx[0] + bx[2]) / 2 * W - cw / 2), 0), W - cw); y = min(max(int((bx[1] + bx[3]) / 2 * H - ch / 2), 0), H - ch)
if bx[0] * W < x - 2 or bx[2] * W > x + cw + 2 or bx[1] * H < y - 2 or bx[3] * H > y + ch + 2:
    raise SystemExit('ASSUNTO CORTADO: não cabe inteiro na horizontal. Troque a foto. Nada foi publicado.')
im = im.crop((x, y, x + cw, y + ch))
im.resize((1280, 720), Image.LANCZOS).save(f'{R}/img/{nid}.jpg', quality=85)
t = open(a.texto, encoding='utf-8').read().strip()
if not t.lstrip().startswith('<'):
    t = ''.join(f'<p>{html.escape(p.strip())}</p>' for p in re.split(r'\n\s*\n', t) if p.strip())
agora = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M:%S')
N.insert(0, dict(id=nid, slug=slug, editoria=a.editoria, titulo=a.titulo, linha_fina=a.fina, data=agora, foto=f'img/{nid}.jpg', texto=t, credito=a.credito))
json.dump(N[:400], open(f'{R}/dados/noticias.json', 'w'), ensure_ascii=False, indent=1)
if a.denuncia:
    D = json.load(open(f'{R}/dados/denuncias.json')) if os.path.exists(f'{R}/dados/denuncias.json') else []
    D.insert(0, dict(titulo=a.titulo, foto=f'img/{nid}.jpg', bairro=a.bairro.title(), status=a.status, data=agora[8:10] + '/' + agora[5:7], link=f'materia/{slug}.html'))
    json.dump(D, open(f'{R}/dados/denuncias.json', 'w'), ensure_ascii=False, indent=1)
subprocess.run(['python3', f'{R}/gerar.py'], check=True)
print('OK', f'https://portalluziense.com.br/materia/{slug}.html')

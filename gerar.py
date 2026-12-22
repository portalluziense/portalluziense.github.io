"""Gera o site do Portal Luziense (páginas estáticas) a partir de dados/noticias.json e dados/denuncias.json.
uso: python3 gerar.py      -> index.html, <editoria>.html, materia/<slug>.html, denuncia.html, mural.html
Tema aprovado pelo Israel em 21/12/2026 (modelo Itatiaia, identidade Portal Luziense). NÃO mudar o desenho sem ordem dele."""
import json, html, os, re, datetime
R = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(f'{R}/dados/noticias.json'))
DEN = json.load(open(f'{R}/dados/denuncias.json')) if os.path.exists(f'{R}/dados/denuncias.json') else []
CFG = json.load(open(f'{R}/dados/config.json'))
e = html.escape
SITE = 'https://portalluziense.com.br'
ED = {  # editoria: (nome, ícone, cor)
    'santa-luzia': ('Santa Luzia', 'santa_luzia', '#004aad'), 'politica': ('Câmara e Política', 'politica', '#111827'),
    'esporte': ('Esporte', 'esporte', '#15803d'), 'cultura': ('Cultura', 'entretenimento', '#7e22ce'),
    'regiao-metropolitana': ('Região Metropolitana', 'regiao_metropolitana', '#1d4ed8'), 'minas-gerais': ('Minas Gerais', 'minas_gerais', '#9f1239'),
    'negocios': ('Negócios', 'comercio', '#ea580c'), 'mundo': ('Mundo', 'mundo', '#0e7490')}
MENU = [('Últimas Notícias', 'ultimas.html'), ('Santa Luzia', 'santa-luzia.html'), ('Câmara e Política', 'politica.html'), ('Esporte', 'esporte.html'),
        ('Cultura', 'cultura.html'), ('Região Metropolitana', 'regiao-metropolitana.html'), ('Minas Gerais', 'minas-gerais.html'), ('Mundo', 'mundo.html'),
        ('Negócios', 'negocios.html'), ('Denúncias', 'mural.html')]
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
DIAS = 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()

def dt(n): return datetime.datetime.fromisoformat(n['data'][:19])
def hora(n): d = dt(n); return f"{d.hour:02d}h{d.minute:02d}"
def quando(n): d = dt(n); return f"{d.day:02d}/{d.month:02d}/{d.year}, {d.hour:02d}h{d.minute:02d}"
def url(n, pre=''): return f"{pre}materia/{n['slug']}.html"
def ed(n): return ED.get(n['editoria'], ED['santa-luzia'])[0]
def fina(n):
    r = (n.get('linha_fina') or '').strip()
    if r.startswith('Denúncia') or len(r) < 40: return 'Morador relata o problema e pede providência. O Portal Luziense procurou o órgão responsável.'
    return re.split(r'(?<=[.!?])\s', r)[0]
def por(cat): return [n for n in N if n['editoria'] == cat]
def wa(texto=''): return CFG.get('link_anuncie') or 'https://ig.me/m/portaluziense'

def topo(pre='', ativo=''):
    hoje = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
    nav = ''.join(f'<a href="{pre}{h}" class="{"on" if t == ativo else ""}">{t}</a>' for t, h in MENU)
    tk = ''.join(f'<a href="{url(n, pre)}"><em>{hora(n)}</em>{e(n["titulo"])}</a>&nbsp;&nbsp;&nbsp;' for n in N[:6])
    return f"""<div class="top"><div class="w"><div class="vivo"><i></i>Tempo real</div><div>Santa Luzia, MG · {DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month-1]} de {hoje.year}</div>
<div class="dir">{f'<a class="bt bt-wa" href="{CFG["canal_whatsapp"]}">Canal no WhatsApp</a>' if CFG.get('canal_whatsapp') else ''}<a class="bt bt-den" href="{pre}denuncia.html">Faça sua denúncia</a></div></div></div>
<div class="hd"><div class="w"><span class="ic l">☰ Menu</span><a href="{pre}index.html"><img src="{pre}logo.png" alt="Portal Luziense"></a><span class="ic r">Buscar ⌕</span></div></div>
<div class="nav"><div class="w">{nav}</div></div><div class="ticker"><div class="w"><b>AGORA</b><span>{tk or 'Portal Luziense: as notícias de Santa Luzia em tempo real'}</span></div></div>"""

def ad(): return f'<div class="ad"><div><small>PUBLICIDADE</small>Anuncie no Portal Luziense<a href="{wa("Quero anunciar no Portal Luziense")}"><span>Fale com a gente</span></a></div></div>'
def adq(): return f'<div class="adq"><small>PUBLICIDADE</small>Sua marca para<br>toda Santa Luzia<a href="{wa("Quero anunciar no Portal Luziense")}"><span>Anuncie</span></a></div>'

def card(n, pre='', bul=None):
    b = ''.join(f'<li><a href="{url(y, pre)}">{e(y["titulo"])}</a></li>' for y in (bul or []))
    return f'<div class="cd"><a href="{url(n, pre)}"><img class="ph" src="{pre}{n["foto"]}" alt=""><div class="ed">{ed(n)}</div><h3>{e(n["titulo"])}</h3></a>{"<ul class=bul>"+b+"</ul>" if b else ""}</div>'

def sec(cat, pre='', n=4):
    nome, ic, cor = ED[cat]; L = por(cat)[:n]
    if not L: return ''
    return f'<section class="sec" style="--c:{cor}"><div class="st"><img src="{pre}icones/{ic}.png" alt=""><h2>{nome}</h2><a class="mais" href="{pre}{cat}.html">Ver tudo</a></div><div class="g4">{"".join(card(x, pre) for x in L)}</div></section>'

def lidas(pre=''):
    L = list(dict.fromkeys(id(x) for x in []))  # placeholder
    L = (por('santa-luzia') + [n for n in N if n['editoria'] != 'santa-luzia'])[:5]
    if not L: return ''
    return '<div class="lidas"><h3>Mais lidas</h3>' + ''.join(f'<a href="{url(x, pre)}"><b>{i}</b>{e(x["titulo"])}</a>' for i, x in enumerate(L, 1)) + '</div>'

def rodape(pre=''):
    return f"""<footer class="ft"><div class="w"><div><img src="{pre}logo.png" alt="Portal Luziense"><p style="margin-top:14px">O portal de notícias de Santa Luzia e região.<br>Jornalismo local, todo dia, em tempo real.</p></div>
<div><h5>Editorias</h5><p>{'<br>'.join(f'<a href="{pre}{c}.html">{ED[c][0]}</a>' for c in ['santa-luzia','politica','esporte','cultura','negocios'])}</p></div>
<div><h5>Região</h5><p>{'<br>'.join(f'<a href="{pre}{c}.html">{ED[c][0]}</a>' for c in ['regiao-metropolitana','minas-gerais','mundo'])}<br><a href="{pre}ultimas.html">Últimas notícias</a></p></div>
<div><h5>Participe</h5><p><a href="{pre}denuncia.html">Faça sua denúncia</a><br><a href="{pre}mural.html">Mural de denúncias</a>{f'<br><a href="{CFG["canal_whatsapp"]}">Canal no WhatsApp</a>' if CFG.get('canal_whatsapp') else ''}<br><a href="https://instagram.com/portaluziense">@portaluziense</a></p></div></div>
<div class="cp">© {datetime.date.today().year} Portal Luziense · @portaluziense</div></footer>"""

def pagina(nome, titulo, corpo, pre='', ativo='', desc='', img=''):
    og = f'<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">' + (f'<meta property="og:image" content="{SITE}/{img}">' if img else '')
    os.makedirs(os.path.dirname(f'{R}/{nome}') or R, exist_ok=True)
    open(f'{R}/{nome}', 'w').write(f'<!doctype html><html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">{og}<link rel="icon" href="{pre}favicon.png"><link rel="stylesheet" href="{pre}estilo.css"></head>'
        f'<body>{topo(pre, ativo)}{corpo}{rodape(pre)}</body></html>')

# ---------- HOME ----------
SL = por('santa-luzia')
P = SL + [n for n in N if n not in SL]   # Santa Luzia primeiro, depois o resto
cta = '<div class="cta"><div><h2>Viu algo errado no seu bairro?</h2><p>Buraco, mato, esgoto, iluminação, falta de remédio: conte para o Portal Luziense. A gente apura e cobra.</p></div><div class="bs"><a class="b1" href="denuncia.html">Fazer denúncia</a><a class="b2" href="mural.html">Ver mural de denúncias</a></div></div>'
wab = f'<div class="wa"><div><h3>Receba as notícias de Santa Luzia antes de todo mundo</h3><p>Entre no canal do Portal Luziense no WhatsApp. É grátis.</p></div><a href="{CFG.get("canal_whatsapp") or "#"}">Entrar no canal</a></div>'
if not P:
    hero = '<div class="vazio"><div class="ed">Portal Luziense</div><h1>As notícias de Santa Luzia, em tempo real</h1><p>Em instantes, as primeiras notícias do Portal Luziense aparecem aqui. Viu algo errado no seu bairro? Conte pra gente.</p><a class="b1" href="denuncia.html">Fazer denúncia</a></div>'
    corpo = f'<div class="w">{ad()}{hero}{cta}</div>'
else:
    h = P[0]; lados = P[1:3]
    lado_html = '<div class="lados">' + ''.join(f'<a class="lado" href="{url(x)}"><img class="ph" src="{x["foto"]}" alt=""><div class="ed">{ed(x)}</div><h3>{e(x["titulo"])}</h3></a>' for x in lados) + '</div>'
    hero = (f'<div class="hero"><div><div class="ed">{ed(h)}</div><a href="{url(h)}"><h1>{e(h["titulo"])}</h1></a><p class="fina">{e(fina(h))}</p>'
            f'<ul class="bul">{"".join(f"<li><a href={chr(34)}{url(x)}{chr(34)}>{e(x[chr(116)+chr(105)+chr(116)+chr(117)+chr(108)+chr(111)])}</a></li>" for x in P[3:6])}</ul></div>'
            f'<a href="{url(h)}"><img class="ph big" src="{h["foto"]}" alt=""></a>{lado_html}</div>')
    resto = P[6:10]
    linha4 = ('<div class="g4">' + ''.join(card(x) for x in resto) + '</div>') if resto else ''
    ult = ''.join(f'<a href="{url(x)}"><span class="h">{hora(x)}</span><div><div class="ed">{ed(x)}</div><h4>{e(x["titulo"])}</h4></div><img class="ph" src="{x["foto"]}" alt=""></a>' for x in N[:6])
    duo = f'<section class="sec"><div class="duo"><div><div class="st"><img src="icones/ultimas.png" alt=""><h2>Últimas notícias</h2><a class="mais" href="ultimas.html">Tempo real</a></div><div class="lista">{ult}</div></div><div>{lidas()}{adq()}</div></div></section>'
    E3 = por('esporte')
    mini = ''.join(f'<a href="{url(x)}"><img class="ph" src="{x["foto"]}" alt=""><h4>{e(x["titulo"])}</h4></a>' for x in E3[3:7])
    esp = (f'<section class="sec" style="--c:#15803d"><div class="st"><img src="icones/esporte.png" alt=""><h2>Esporte</h2><a class="mais" href="esporte.html">Ver tudo</a></div>'
           f'<div class="g3">{"".join(card(x) for x in E3[:3])}</div><div class="mini">{mini}</div></section>') if E3 else ''
    corpo = f'<div class="w">{ad()}{hero}{linha4}{duo}{sec("politica")}{esp}{ad()}{sec("cultura")}{sec("regiao-metropolitana")}{cta}{sec("minas-gerais")}{sec("negocios")}{sec("mundo")}{wab if CFG.get("canal_whatsapp") else ""}</div>'
pagina('index.html', 'Portal Luziense | Notícias de Santa Luzia em tempo real', corpo, desc='Notícias de Santa Luzia, MG, em tempo real. Denúncias, política, esporte, cultura e região.')

# ---------- EDITORIAS ----------
def lista_pg(nome_arq, titulo, L, ic, cor, ativo):
    itens = ''.join(f'<a href="{url(x)}"><span class="h">{quando(x)[:5]}</span><div><div class="ed">{ed(x)}</div><h4>{e(x["titulo"])}</h4></div><img class="ph" src="{x["foto"]}" alt=""></a>' for x in L)
    itens = itens or '<p class="semnada">Em breve, as notícias desta editoria aparecem aqui.</p>'
    corpo = f'<div class="w">{ad()}<section class="sec" style="--c:{cor}"><div class="duo"><div><div class="st"><img src="icones/{ic}.png" alt=""><h2>{titulo}</h2></div><div class="lista">{itens}</div></div><div>{lidas()}{adq()}</div></div></section></div>'
    pagina(nome_arq, f'{titulo} | Portal Luziense', corpo, ativo=ativo, desc=f'Notícias de {titulo} no Portal Luziense.')
for cat, (nome, ic, cor) in ED.items(): lista_pg(f'{cat}.html', nome, por(cat), ic, cor, nome)
lista_pg('ultimas.html', 'Últimas notícias', N[:60], 'ultimas', '#004aad', 'Últimas Notícias')

# ---------- MATÉRIAS ----------
for i, n in enumerate(N):
    rel = [x for x in N if x['editoria'] == n['editoria'] and x is not n][:4]
    link = f"{SITE}/materia/{n['slug']}.html"; q = __import__('urllib.parse').parse.quote
    cred = f'<figcaption>{e(n["credito"])}</figcaption>' if n.get('credito') else ''
    rel_html = f'<section class="sec"><div class="st"><img src="../icones/{ED.get(n["editoria"], ED["santa-luzia"])[1]}.png" alt=""><h2>Leia também</h2></div><div class="g4">{"".join(card(x, "../") for x in rel)}</div></section>' if rel else ''
    corpo = f"""<div class="w"><div class="mt"><article><div class="migalha"><a href="../index.html">Início</a> › <b><a href="../{n['editoria']}.html">{ed(n)}</a></b></div>
<h1>{e(n['titulo'])}</h1><p class="fina">{e(fina(n))}</p>
<div class="aut"><div class="av">PL</div><div><b>Redação Portal Luziense</b><br><span style="color:var(--cinza)">{quando(n)}</span></div>
<div class="sh"><a style="background:#1fa855" href="https://wa.me/?text={q(n['titulo']+' '+link)}">W</a><a style="background:#1877f2" href="https://www.facebook.com/sharer/sharer.php?u={q(link)}">f</a><a style="background:#111" href="https://twitter.com/intent/tweet?url={q(link)}&text={q(n['titulo'])}">X</a><a style="background:#6b7280" href="#" onclick="navigator.share?navigator.share({{title:document.title,url:location.href}}):navigator.clipboard.writeText(location.href);return false">↗</a></div></div>
<div class="ouca"><a class="pl" href="#" id="ouvir">▶</a><div style="font-size:14px;font-weight:700">Ouça esta matéria</div><div class="bar"><i id="pb" style="width:0"></i></div></div>
<figure class="fig"><img class="ph" src="../{n['foto']}" alt="">{cred}</figure><div class="txt" id="txt">{n['texto']}</div>
</article><aside>{lidas('../')}<div class="dn"><b>Tem um problema no seu bairro?</b>Mande foto ou vídeo. A gente apura e cobra.<br><a href="../denuncia.html">Fazer denúncia</a></div>{adq()}</aside></div>{rel_html}</div>
<script>document.getElementById('ouvir').onclick=function(ev){{ev.preventDefault();var s=speechSynthesis;if(s.speaking){{s.cancel();this.textContent='▶';return}}
var u=new SpeechSynthesisUtterance(document.querySelector('h1').innerText+'. '+document.getElementById('txt').innerText);u.lang='pt-BR';var t=u.text.length;
u.onboundary=function(b){{document.getElementById('pb').style.width=(100*b.charIndex/t)+'%'}};u.onend=function(){{document.getElementById('ouvir').textContent='▶'}};s.speak(u);this.textContent='❚❚'}}</script>"""
    pagina(f"materia/{n['slug']}.html", f"{n['titulo']} | Portal Luziense", corpo, '../', ed(n), fina(n), n['foto'])

# ---------- DENÚNCIA (passo a passo) ----------
SV = lambda p: f'<svg viewBox="0 0 48 48" width="40" height="40" fill="none" stroke="#004aad" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
TIPOS = json.load(open(f'{R}/dados/tipos_denuncia.json'))
tiles = ''.join(f'<a href="#" data-t="{e(t["nome"])}">{SV(t["svg"])}{e(t["nome"])}</a>' for t in TIPOS)
bairros = CFG['bairros']
chips = ''.join(f'<a href="#" data-b="{e(b)}">{e(b)}</a>' for b in bairros)
corpo_d = f"""<div class="dh"><div class="w"><div><div class="ed" style="color:#9cc0ff;margin:0 0 8px">CANAL DO LEITOR</div><h1>Viu algo errado em Santa Luzia?<br>Conte pra gente em 1 minuto.</h1>
<p>Escolha o problema, mostre onde é e mande uma foto. O Portal Luziense confere, publica e cobra resposta de quem é responsável.</p></div>
<div class="num"><div><b>{len(DEN)}</b><span>denúncias publicadas</span></div><div><b>{sum(1 for d in DEN if d.get('status')=='Resolvida')}</b><span>problemas resolvidos</span></div><div><b>1 min</b><span>para enviar pelo celular</span></div><div><b>100%</b><span>sigilo se você quiser</span></div></div></div></div>
<div class="w"><div class="pg"><form id="f" onsubmit="return enviar()"><div class="passos"><div id="p1"></div><div id="p2"></div><div id="p3"></div><div id="p4"></div></div>
<div class="cx"><div class="n"><b>1</b><h2>O que está acontecendo?</h2><span>toque em uma opção</span></div><div class="tiles" id="tiles">{tiles}</div></div>
<div class="cx"><div class="n"><b>2</b><h2>Onde é?</h2><span>bairro e rua</span></div><div class="chips" id="chips">{chips}</div>
<div class="in"><input id="rua" placeholder="Rua, número ou ponto de referência"><a href="#" id="gps">📍 Usar minha localização</a></div></div>
<div class="cx"><div class="n"><b>3</b><h2>Mostre pra gente</h2><span>foto ou vídeo</span></div><label class="up" id="upl">📷<b>Toque para enviar fotos ou vídeo</b>Até 5 fotos ou 1 vídeo curto (até 2 min)<input id="arq" type="file" accept="image/*,video/*" multiple hidden></label><div id="lista" style="margin-top:10px;font-size:14px;color:var(--cinza)"></div></div>
<div class="cx"><div class="n"><b>4</b><h2>Conte em poucas palavras</h2><span>quanto tempo, quem é afetado</span></div><textarea class="rel" id="rel" maxlength="1500" placeholder="Desde quando? Quem é afetado? O que já foi feito?"></textarea>
<div class="seg" id="seg"><a href="#" class="sel" data-a="1"><b>🔒 Anônimo</b>Seu nome não aparece em lugar nenhum</a><a href="#" data-a="0"><b>👤 Com meu nome</b>Aparece "denúncia feita por…"</a></div>
<div class="in" style="margin-top:12px"><input id="nome" placeholder="Seu nome (só aparece se você escolher)"></div>
<div class="in" style="margin-top:12px"><input id="contato" placeholder="WhatsApp ou e-mail para a redação falar com você (não é publicado)"></div></div>
<button class="env" type="submit">Enviar denúncia</button><div class="priv">Seus dados ficam só com a redação. Nada é publicado sem conferência.</div></form>
<aside><div class="como"><h3>Como funciona</h3><div class="tl"><div><b>Você envia</b>Em 1 minuto, pelo celular.</div><div><b>A redação confere</b>A gente checa o local e as imagens.</div>
<div><b>Publicamos e cobramos</b>Sai no site e no @portaluziense, e o órgão responsável é procurado.</div><div><b>Você acompanha</b>No mural de denúncias.</div></div></div></aside></div></div>
<script>var st={{t:'',b:'',a:'1'}};function pr(){{['p1','p2','p3','p4'].forEach(function(id,i){{document.getElementById(id).className=[st.t,st.b||document.getElementById('rua').value,(typeof ARQ!='undefined'&&ARQ.length),document.getElementById('rel').value][i]?'f':''}})}}
function grupo(id,k,attr){{document.querySelectorAll('#'+id+' a').forEach(function(a){{a.onclick=function(ev){{ev.preventDefault();document.querySelectorAll('#'+id+' a').forEach(function(x){{x.classList.remove('sel')}});a.classList.add('sel');st[k]=a.getAttribute(attr);pr()}}}})}}
grupo('tiles','t','data-t');grupo('chips','b','data-b');grupo('seg','a','data-a');['rua','rel'].forEach(function(i){{document.getElementById(i).oninput=pr}});
document.getElementById('gps').onclick=function(ev){{ev.preventDefault();navigator.geolocation&&navigator.geolocation.getCurrentPosition(function(p){{document.getElementById('rua').value='Localização: https://maps.google.com/?q='+p.coords.latitude.toFixed(5)+','+p.coords.longitude.toFixed(5);pr()}})}};
var ARQ=[];document.getElementById('arq').onchange=function(){{ARQ=[].slice.call(this.files,0,5);document.getElementById('lista').textContent=ARQ.length?ARQ.length+' arquivo(s): '+ARQ.map(function(f){{return f.name}}).join(', '):'';pr()}};
function ler(f){{return new Promise(function(ok,er){{if(f.type.indexOf('image')==0){{var im=new Image();im.onload=function(){{var k=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement('canvas');c.width=im.width*k;c.height=im.height*k;c.getContext('2d').drawImage(im,0,0,c.width,c.height);ok({{nome:f.name.replace(/\\.[^.]+$/,'')+'.jpg',mime:'image/jpeg',b64:c.toDataURL('image/jpeg',.85).split(',')[1]}})}};im.onerror=er;im.src=URL.createObjectURL(f)}}
else{{if(f.size>30e6){{er('vídeo grande demais (máximo 30 MB)');return}}var r=new FileReader();r.onload=function(){{ok({{nome:f.name,mime:f.type,b64:r.result.split(',')[1]}})}};r.onerror=er;r.readAsDataURL(f)}}}})}}
function enviar(){{if(!st.t||!document.getElementById('rel').value){{alert('Escolha o problema e conte o que aconteceu.');return false}}
var bt=document.querySelector('.env');bt.disabled=true;bt.textContent='Enviando…';
Promise.all(ARQ.map(ler)).then(function(arqs){{return fetch('{CFG.get("api","")}',{{method:'POST',headers:{{'Content-Type':'text/plain;charset=utf-8'}},body:JSON.stringify({{site:'portalluziense',tipo:st.t,bairro:st.b,local:document.getElementById('rua').value,relato:document.getElementById('rel').value,anonimo:st.a=='1',nome:document.getElementById('nome').value,contato:document.getElementById('contato').value,arquivos:arqs}})}})}})
.then(function(r){{return r.json()}}).then(function(j){{if(!j.ok)throw j.erro;document.getElementById('f').innerHTML='<div class="cx" style="text-align:center;padding:40px 20px"><div style="font-size:54px">✅</div><h2 style="margin:10px 0">Denúncia enviada!</h2><p style="font-size:17px">Seu protocolo é <b>'+j.protocolo+'</b>.<br>A redação do Portal Luziense vai conferir e você acompanha no <a href="mural.html" style="color:var(--azul);font-weight:700">mural de denúncias</a>.</p></div>';scrollTo(0,0)}})
.catch(function(e){{bt.disabled=false;bt.textContent='Enviar denúncia';alert('Não foi possível enviar agora ('+e+'). Tente de novo em instantes.')}});return false}}pr()</script>"""
pagina('denuncia.html', 'Faça sua denúncia | Portal Luziense', corpo_d, ativo='Denúncias', desc='Viu algo errado em Santa Luzia? Conte para o Portal Luziense em 1 minuto.')

# ---------- MURAL ----------
CL = {'Recebida': 's4', 'Em apuração': 's1', 'Publicada': 's2', 'Resolvida': 's3'}
cards = ''.join(f'<div class="mc" data-s="{e(d["status"])}"><a href="{d.get("link") or "#"}"><img class="ph" src="{d["foto"]}" alt=""><div class="bd"><span class="sb {CL.get(d["status"],"s2")}">{e(d["status"]).upper()}</span><h3>{e(d["titulo"])}</h3><div class="meta"><span>📍 {e(d["bairro"])}</span><span>{e(d.get("data",""))}</span></div></div></a></div>' for d in DEN)
fil = ''.join(f'<a href="#" data-f="{s}" class="{"sel" if s=="Todas" else ""}">{s}</a>' for s in ['Todas', 'Em apuração', 'Publicada', 'Resolvida'])
corpo_mu = f"""<div class="dh"><div class="w"><div><div class="ed" style="color:#9cc0ff;margin:0 0 8px">MURAL DE DENÚNCIAS</div><h1>O que Santa Luzia está cobrando</h1>
<p>As denúncias publicadas pelo Portal Luziense, bairro por bairro, com a situação de cada uma.</p></div>
<div class="num"><div><b>{len(DEN)}</b><span>publicadas</span></div><div><b>{sum(1 for d in DEN if d['status']=='Resolvida')}</b><span>resolvidas</span></div><div><b>{len(set(d['bairro'] for d in DEN))}</b><span>bairros</span></div><div><b>1 min</b><span>para denunciar</span></div></div></div></div>
<div class="w"><div class="fil"><div class="chips" id="fil">{fil}</div><a href="denuncia.html" style="margin-left:auto;background:var(--azul);color:#fff;padding:11px 18px;border-radius:22px;font-weight:700;font-size:14px">+ Fazer denúncia</a></div><div class="mg">{cards or '<p class="semnada">Nenhuma denúncia publicada ainda. <a href="denuncia.html">Seja o primeiro a denunciar</a>.</p>'}</div></div>
<script>document.querySelectorAll('#fil a').forEach(function(a){{a.onclick=function(ev){{ev.preventDefault();document.querySelectorAll('#fil a').forEach(function(x){{x.classList.remove('sel')}});a.classList.add('sel');var f=a.dataset.f;
document.querySelectorAll('.mc').forEach(function(c){{c.style.display=(f=='Todas'||c.dataset.s==f)?'':'none'}})}}}})</script>"""
pagina('mural.html', 'Mural de denúncias | Portal Luziense', corpo_mu, ativo='Denúncias', desc='As denúncias de Santa Luzia publicadas pelo Portal Luziense.')
open(f'{R}/CNAME', 'w').write('portalluziense.com.br\n')
print('site gerado:', len(N), 'matérias,', len(DEN), 'denúncias')

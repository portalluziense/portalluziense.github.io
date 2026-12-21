// PORTAL LUZIENSE — Sistema de denúncias do site (portalluziense.com.br)
// Grátis (Google Apps Script), na conta do próprio Portal Luziense: vai junto se o portal for vendido.
//
// Como funciona:
//  1. O leitor envia pelo site -> entra uma linha na planilha "Portal Luziense - Denuncias" (Status = Recebida)
//     e as fotos/vídeo vão para a pasta "Portal Luziense - Denuncias (arquivos)" no Drive.
//  2. A redação confere e muda o Status para "Aprovada" (para postar) ou "Descartada".
//  3. O robô (Muse) busca as aprovadas (?fila=1&chave=...), posta no @portaluziense e no site,
//     e marca como "Publicada" (preenchendo título, link e foto do mural).
//  4. O mural do site mostra as Publicadas e Resolvidas.
// A CHAVE do robô fica só nas Propriedades do script (Configurações do projeto) e no prompt do Muse. Nunca no GitHub.

var PASTA_NOME = 'Portal Luziense - Denuncias (arquivos)';
var PLANILHA_NOME = 'Portal Luziense - Denuncias';
var COL = ['Data', 'Protocolo', 'Tipo', 'Bairro', 'Local', 'Relato', 'Anônima', 'Nome', 'Contato', 'Arquivos', 'Status', 'Título no mural', 'Link da matéria', 'Foto do mural'];
var STATUS = ['Recebida', 'Aprovada', 'Publicada', 'Resolvida', 'Descartada'];

function _base() {
  var p = PropertiesService.getScriptProperties();
  var sid = p.getProperty('PLANILHA'), fid = p.getProperty('PASTA'), ss = null, pasta = null;
  try { if (sid) ss = SpreadsheetApp.openById(sid); } catch (e) {}
  if (!ss) {
    ss = SpreadsheetApp.create(PLANILHA_NOME);
    var sh = ss.getSheets()[0]; sh.setName('Denúncias'); sh.appendRow(COL); sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, COL.length).setFontWeight('bold').setBackground('#004aad').setFontColor('#ffffff');
    sh.getRange('K2:K').setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).build());
    sh.setColumnWidth(6, 420);
    p.setProperty('PLANILHA', ss.getId());
  }
  try { if (fid) pasta = DriveApp.getFolderById(fid); } catch (e) {}
  if (!pasta) { pasta = DriveApp.createFolder(PASTA_NOME); p.setProperty('PASTA', pasta.getId()); }
  if (!p.getProperty('CHAVE')) p.setProperty('CHAVE', Utilities.getUuid().replace(/-/g, ''));
  return { sh: ss.getSheetByName('Denúncias'), pasta: pasta, chave: p.getProperty('CHAVE') };
}

function _json(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function _c(s, m) { return String(s || '').slice(0, m || 300); }

function doPost(e) {
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var d = JSON.parse(e.postData.contents), b = _base();
    // robô marcando como publicada
    if (d.acao === 'publicada') {
      if (d.chave !== b.chave) return _json({ ok: false, erro: 'chave' });
      var v = b.sh.getDataRange().getValues();
      for (var i = 1; i < v.length; i++) if (v[i][1] === d.protocolo) {
        b.sh.getRange(i + 1, 11, 1, 4).setValues([['Publicada', _c(d.titulo, 120), _c(d.link, 500), _c(d.foto, 500)]]);
        return _json({ ok: true });
      }
      return _json({ ok: false, erro: 'protocolo não encontrado' });
    }
    // leitor enviando denúncia pelo site
    if (d.site !== 'portalluziense' || !d.relato || !d.tipo) return _json({ ok: false, erro: 'dados incompletos' });
    var prot = 'LZ-' + new Date().getFullYear() + '-' + ('00000' + b.sh.getLastRow()).slice(-5);
    var sub = b.pasta.createFolder(prot), links = [];
    (d.arquivos || []).slice(0, 6).forEach(function (a, i) {
      var f = sub.createFile(Utilities.newBlob(Utilities.base64Decode(a.b64), a.mime, prot + '-' + (i + 1) + '-' + _c(a.nome, 80)));
      f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
      links.push('https://drive.google.com/uc?export=download&id=' + f.getId());
    });
    b.sh.appendRow([new Date(), prot, _c(d.tipo), _c(d.bairro), _c(d.local), _c(d.relato, 3000), d.anonimo ? 'Sim' : 'Não',
      d.anonimo ? '' : _c(d.nome), _c(d.contato), links.join('\n'), 'Recebida', '', '', '']);
    return _json({ ok: true, protocolo: prot });
  } catch (err) {
    return _json({ ok: false, erro: String(err) });
  } finally { lock.releaseLock(); }
}

function doGet(e) {
  var b = _base(), v = b.sh.getDataRange().getValues(), out = [], q = (e && e.parameter) || {};
  // fila do robô: só as Aprovadas, com tudo (precisa da chave)
  if (q.fila) {
    if (q.chave !== b.chave) return _json({ ok: false, erro: 'chave' });
    for (var i = 1; i < v.length; i++) if (v[i][10] === 'Aprovada') {
      var r = v[i]; out.push({ protocolo: r[1], data: r[0], tipo: r[2], bairro: r[3], local: r[4], relato: r[5], anonima: r[6] === 'Sim', nome: r[7], arquivos: String(r[9]).split('\n').filter(String) });
    }
    return _json({ ok: true, fila: out });
  }
  // mural público: Publicadas e Resolvidas (sem dados pessoais)
  for (var j = v.length - 1; j >= 1 && out.length < 60; j--) {
    var s = v[j][10];
    if ((s === 'Publicada' || s === 'Resolvida') && v[j][11])
      out.push({ titulo: v[j][11], bairro: v[j][3], status: s, data: Utilities.formatDate(new Date(v[j][0]), 'America/Sao_Paulo', 'dd/MM'), link: v[j][12], foto: v[j][13] });
  }
  return _json({ ok: true, denuncias: out });
}

// Rode uma vez pelo editor: cria a planilha, a pasta e a chave do robô (e pede a autorização do Google).
function configurar() { var b = _base(); Logger.log('Planilha: ' + b.sh.getParent().getUrl()); Logger.log('Pasta: ' + b.pasta.getUrl()); Logger.log('CHAVE do robô: ' + b.chave); }

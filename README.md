# Site do Portal Luziense — portalluziense.com.br

Site estático (GitHub Pages, grátis). Tudo é gerado pelo `gerar.py` a partir de `dados/`.

- Matéria nova: `python3 novo.py --titulo "..." --fina "..." --texto texto.txt --foto foto.jpg --editoria santa-luzia` e depois `git add -A && git commit -m "Matéria" && git push`.
- Denúncia publicada (entra no mural): `python3 novo.py --denuncia --bairro "PALMITAL" ...`.
- Denúncias dos leitores: chegam pelo `denuncia.html` no sistema do Google Apps Script (código em `backend/Codigo.gs`), na planilha "Portal Luziense - Denuncias" da conta do Luziense.
- Configuração: `dados/config.json` (endereço do sistema de denúncias, link do "Anuncie", canal do WhatsApp quando existir).

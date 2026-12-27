# Deploy seguro da UnLibrary — nunca quebrar pra quem acessa

Regra do Anthony (2026-12-27, depois do print do acervo sem estilo):
**atualizar nunca pode quebrar o site pra quem está acessando.**
Só publica íntegro. Este arquivo é o processo; o portão é
`ferramentas/verificar-deploy.py`.

## O que quebrou em 2026-12-27 (pra nunca repetir)

O commit `84cade2` (v.2026-12-27.2) editou o `<style>` inline do
`index.html` e **não regenerou o hash no CSP** (`site/vercel.json`).
O navegador bloqueou o estilo crítico inteiro: acervo sem estilo.
As 177 páginas de autor já estavam assim desde 25/12 pelo mesmo
motivo. A ferramenta existia (`ferramentas/csp-hashes.py`), ninguém
era obrigado a rodar, e nenhum teste barrava o push.

Bônus achados na mesma auditoria: `sw.js` ficou 3 dias só com a linha
da versão (sem fetch/push/sync) e `carregador.js`/`pagina-estatica.js`
eram editados no lugar sob cache `immutable` de 1 ano.

## Processo (toda frente, sem exceção)

1. **Uma frente publica por vez.** Quem vai publicar cria
   `TRAVA-DEPLOY-URGENTE.md` na raiz da fonte local se houver outras
   frentes andando, e só remove depois de conferir produção. As
   outras preparam localmente e **não fazem push**.
2. **Nada de push direto na `main` sem portão.** Antes de publicar:
   ```
   python3 ferramentas/csp-hashes.py        # se mexeu em inline
   python3 ferramentas/verificar-deploy.py --render
   ```
   Falhou = não publica. Screenshot gerado tem que ser **olhado**
   (mobile 390×844 e desktop 1440×900: início, acervo, autor/livro).
3. **Preview antes de produção.** Publique numa branch
   (ex.: `deploy/2026-12-27-3`), a Vercel gera o deployment de
   preview dela; confira o preview por HTTP (versão, CSP, assets
   200, headers de cache) e renderizado local com o CSP real.
   Só então promova: fast-forward da `main` pro mesmo commit.
   Um commit só = um deployment atômico: ou entra tudo, ou nada.
4. **Assets imutáveis de verdade.**
   - JS/CSS novo = nome novo com hash do conteúdo
     (`app.<sha256-8>.js`). **Nunca editar arquivo hashado no lugar.**
   - Deploy novo **mantém os assets antigos** no repo. HTML em cache
     de quem já abriu ainda pede os nomes velhos; apagar quebra essa
     pessoa. Limpeza de asset morto é frente separada, depois de
     conferir que nenhuma página referencia mais.
   - `immutable` no `vercel.json` só pra nome com hash. Legado sem
     hash (`carregador.js`, `conta-cabeca.js`, `pagina-estatica.js`)
     fica `must-revalidate` pra sempre; código novo entra hashado.
   - CSS e JS da mesma versão sobem no mesmo commit que o HTML que
     os referencia. Nunca HTML novo apontando pra asset que ainda
     não subiu, nem asset novo com HTML velho.
5. **CSP é parte do deploy.** Mexeu em `<script>`/`<style>` inline de
   qualquer página (index, livro/, autor/, gênero/…), regenera os
   hashes no mesmo commit. O gerador faz **união** com os hashes
   antigos: tirar hash velho no mesmo deploy quebra HTML em cache.
6. **Versão em sincronia:** `site/versao.json`, meta
   `unlibrary-versao` do index e `VERSAO` do `sw.js` sempre iguais,
   subindo a cada publicação. É isso que faz a página aberta se
   atualizar sozinha, uma vez, calada.
7. **SW:** HTML e asset sem hash = rede primeiro; só nome hashado vem
   do cache. Nunca servir HTML velho tendo rede. `sw.js` sem handler
   de fetch/push/activate = arquivo truncado, o portão barra.
8. **Conferir produção depois:** `versao.json` novo, CSP com os
   hashes, assets referenciados 200, e render mobile/desktop.
   Commit feito e deployment READY não são prova; a página
   renderizada em produção é.

## Rollback (se algo quebrar mesmo assim)

- **Rápido (segundos):** Vercel → projeto `unlibrary` → Deployments →
  deployment anterior íntegro → **Promote to Production** (todo
  deployment anterior é rollback candidate). Isso volta o domínio
  pro conjunto HTML+assets+CSP daquela versão, atômico.
- **Definitivo:** revert do commit na `main` (novo commit, nunca
  force-push apagando histórico) e novo deploy pelo processo acima.
- Depois do rollback, a versão em `versao.json` precisa ser **maior**
  que a quebrada (ex.: quebrada .3 → volta o conteúdo da .2 como .4),
  senão a página aberta de quem pegou a quebrada não se atualiza.

## O que nunca fazer

- Push na `main` de várias frentes ao mesmo tempo.
- Editar `carregador.js`/`pagina-estatica.js`/asset hashado no lugar
  e confiar em `?v=` manual.
- Apagar asset antigo no mesmo deploy que troca a referência.
- Publicar sem olhar screenshot mobile + desktop.
- Chamar de pronto com "HTTP 200" ou "deployment READY".

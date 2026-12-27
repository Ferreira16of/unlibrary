(function(){if(window.__unlibApoiar)return;window.__unlibApoiar=!0;var n="50020044828",d="ANTHONY FERREIRA AZEVEDO",l="MOGI DAS CRUZES",s="Anthony Ferreira Azevedo",E="https://unlib.vercel.app/apoiar";function L(f,p){return f+String(p.length).padStart(2,"0")+p}function N(f){for(var p=65535,o=0;o<f.length;o++){p^=f.charCodeAt(o)<<8;for(var u=0;u<8;u++)p=p&32768?(p<<1^4129)&65535:p<<1&65535}return p.toString(16).toUpperCase().padStart(4,"0")}function z(f){var p=L("00","br.gov.bcb.pix")+L("01",n),o=L("00","01")+L("26",p)+L("52","0000")+L("53","986")+(f?L("54",(f/100).toFixed(2)):"")+L("58","BR")+L("59",d)+L("60",l)+L("62",L("05","UNLIBRARY"));return o+"6304"+N(o+"6304")}var Y=z(null),B=Y,K=null;function ra(f){var p=new TextEncoder().encode(f),o=[null,[10,[[1,16]]],[16,[[1,28]]],[26,[[1,44]]],[18,[[2,32]]],[24,[[2,43]]],[16,[[4,27]]],[18,[[4,31]]],[22,[[2,38],[2,39]]],[22,[[3,36],[2,37]]],[26,[[4,43],[1,44]]]],u=[null,[],[6,18],[6,22],[6,26],[6,30],[6,34],[6,22,38],[6,24,42],[6,26,46],[6,28,50]],i=0,m=0,y,t;for(y=1;y<=10;y++)if(t=o[y][1].reduce(function(v,b){return v+b[0]*b[1]},0),4+(y<10?8:16)+p.length*8<=t*8){i=y,m=t;break}if(!i)return null;var e=i*4+17,r=new Uint8Array(512),c=new Uint8Array(256),a,g=1;for(a=0;a<255;a++)r[a]=g,c[g]=a,g<<=1,g&256&&(g^=285);for(a=255;a<512;a++)r[a]=r[a-255];function A(v,b){return v&&b?r[c[v]+c[b]]:0}var q=[];function h(v,b){for(var T=b-1;T>=0;T--)q.push(v>>T&1)}for(h(4,4),h(p.length,i<10?8:16),p.forEach(function(v){h(v,8)}),h(0,Math.min(4,m*8-q.length));q.length%8;)q.push(0);var R=[];for(a=0;a<q.length;a+=8)R.push(q.slice(a,a+8).reduce(function(v,b){return v<<1|b},0));for(var U=0;R.length<m;U++)R.push(U%2?17:236);var M=o[i][0],H=o[i][1],_=[1];for(a=0;a<M;a++){var S=new Array(_.length+1).fill(0);_.forEach(function(v,b){S[b]^=v,S[b+1]^=A(v,r[a])}),_=S}var D=[],X=0;H.forEach(function(v){for(var b=0;b<v[0];b++){var T=R.slice(X,X+v[1]);X+=v[1];var k=new Array(M).fill(0);T.forEach(function(x){var V=x^k.shift();k.push(0),V&&_.slice(1).forEach(function(ca,G){k[G]^=A(ca,V)})}),D.push({dados:T,ec:k})}});var va=[],ga=Math.max.apply(null,D.map(function(v){return v.dados.length}));for(a=0;a<ga;a++)D.forEach(function(v){a<v.dados.length&&va.push(v.dados[a])});for(a=0;a<M;a++)D.forEach(function(v){va.push(v.ec[a])});var P=Array.from({length:e},function(){return new Array(e).fill(null)});function ia(v,b,T){v>=0&&v<e&&b>=0&&b<e&&(P[b][v]=T)}function O(v,b){for(var T=-4;T<=4;T++)for(var k=-4;k<=4;k++){var x=Math.max(Math.abs(k),Math.abs(T));ia(v+k,b+T,x!==2&&x!==4)}}for(O(3,3),O(e-4,3),O(3,e-4),a=8;a<e-8;a++)P[6][a]===null&&(P[6][a]=a%2===0),P[a][6]===null&&(P[a][6]=a%2===0);for(u[i].forEach(function(v){u[i].forEach(function(b){if(!(b===6&&v===6||b===6&&v===e-7||b===e-7&&v===6))for(var T=-2;T<=2;T++)for(var k=-2;k<=2;k++)P[v+T][b+k]=Math.max(Math.abs(k),Math.abs(T))!==1})}),P[e-8][8]=!0,a=0;a<9;a++)P[8][a]===null&&(P[8][a]=!1),P[a][8]===null&&(P[a][8]=!1);for(a=0;a<8;a++)P[8][e-1-a]===null&&(P[8][e-1-a]=!1),P[e-1-a][8]===null&&(P[e-1-a][8]=!1);if(i>=7){var w=i;for(a=0;a<12;a++)w=w<<1^(w>>11)*7973;var ha=i<<12|w&4095;for(a=0;a<18;a++){var ba=(ha>>a&1)===1;P[Math.floor(a/3)][e-11+a%3]=ba,P[e-11+a%3][Math.floor(a/3)]=ba}}function Q(v){for(var b=P.map(function(La){return La.slice()}),T=0,k=va.length*8,x=e-1;x>=1;x-=2){x===6&&(x=5);for(var V=0;V<e;V++)for(var ca=0;ca<2;ca++){var G=x-ca,Sa=(x+1&2)===0,J=Sa?e-1-V:V;if(P[J][G]===null){var j=T<k?va[T>>3]>>7-(T&7)&1:0;T++;var I=[(G+J)%2===0,J%2===0,G%3===0,(G+J)%3===0,(Math.floor(J/2)+Math.floor(G/3))%2===0,G*J%2+G*J%3===0,(G*J%2+G*J%3)%2===0,((G+J)%2+G*J%3)%2===0][v];b[J][G]=j===1!==I}}}for(var ea=v,C=0;C<10;C++)ea=ea<<1^(ea>>9)*1335;var qa=(v<<10|ea&1023)^21522;function da(La){return(qa>>La&1)===1}for(C=0;C<=5;C++)b[C][8]=da(C);for(b[7][8]=da(6),b[8][8]=da(7),b[8][7]=da(8),C=9;C<15;C++)b[8][14-C]=da(C);for(C=0;C<8;C++)b[8][e-1-C]=da(C);for(C=8;C<15;C++)b[e-15+C][8]=da(C);return b[e-8][8]=!0,b}function ya(v){var b=0;function T(j){for(var I=1,ea=j(0),C=1;C<e;C++)j(C)===ea?I++:(I>=5&&(b+=I-2),I=1,ea=j(C));I>=5&&(b+=I-2)}var k,x,V;for(k=0;k<e;k++)(function(j){T(function(I){return v[j][I]})})(k);for(x=0;x<e;x++)(function(j){T(function(I){return v[I][j]})})(x);for(k=0;k<e-1;k++)for(x=0;x<e-1;x++)v[k][x]===v[k][x+1]&&v[k][x]===v[k+1][x]&&v[k][x]===v[k+1][x+1]&&(b+=3);var ca=[!0,!1,!0,!0,!0,!1,!0,!1,!1,!1,!1],G=ca.slice().reverse();function Sa(j,I){return ca.every(function(ea,C){return j(I+C)===ea})||G.every(function(ea,C){return j(I+C)===ea})}for(k=0;k<e;k++)for(V=0;V+11<=e;V++)Sa((function(j){return function(I){return v[j][I]}})(k),V)&&(b+=40);for(x=0;x<e;x++)for(V=0;V+11<=e;V++)Sa((function(j){return function(I){return v[I][j]}})(x),V)&&(b+=40);var J=0;return v.forEach(function(j){j.forEach(function(I){I&&J++})}),b+=Math.floor(Math.abs(J*100/(e*e)-50)/5)*10,b}for(var Aa=null,Ea=1/0,_a=0;_a<8;_a++){var ka=Q(_a),U=ya(ka);U<Ea&&(Ea=U,Aa=ka)}return Aa}function Z(f,p){var o=ra(f);if(!o)return"";for(var u=o.length,i=4,m=u+i*2,y="",t=0;t<u;t++)for(var e=0;e<u;e++)o[t][e]&&(y+="M"+(e+i)+" "+(t+i)+"h1v1h-1z");return'<svg viewBox="0 0 '+m+" "+m+'" role="img" aria-label="'+p+'" xmlns="http://www.w3.org/2000/svg"><rect width="'+m+'" height="'+m+'" fill="#fffdf7"/><path d="'+y+'" fill="#0c2d1b"/></svg>'}function pa(){return n.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/,"$1.$2.$3-$4")}function na(){if(!document.getElementById("pagina-apoiar")){var f=document.createElement("div");f.className="pagina",f.id="pagina-apoiar",f.innerHTML='<main class="envoltura apoiar-main"><header class="apoiar-cabeca"><div><p class="sobrelinha">Apoio voluntário · Pix</p><h1>Você mantém a <em>estante de pé</em>.</h1></div><p class="apoiar-lede">Os <strong>512 clássicos</strong> seguem gratuitos pra todo mundo, sem assinatura e sem paywall. Seu Pix paga livro novo editado, revisão e o site no ar — e quem não pode pagar lê do mesmo jeito.</p></header><section class="apoiar-painel" aria-label="Apoiar a UnLibrary com Pix"><span class="apoiar-selo">Obrigado</span><div class="apoiar-escolha"><p class="apoiar-passo"><span aria-hidden="true">1</span>Escolha o valor</p><p class="apoiar-escolha-sub">Ele já vai travado no QR e no copia e cola. Pra decidir no banco, deixe em “sem valor fixo”.</p><div class="apoiar-valores" role="group" aria-label="Valor do Pix"><button type="button" data-valor="" aria-pressed="true">Sem valor fixo</button><button type="button" data-valor="500" aria-pressed="false">R$ 5</button><button type="button" data-valor="1000" aria-pressed="false">R$ 10</button><button type="button" data-valor="2000" aria-pressed="false">R$ 20</button><button type="button" data-valor="5000" aria-pressed="false">R$ 50</button><div class="apoiar-outro-valor"><label class="apoiar-rotulo-oculto" for="apoiar-valor-livre">Outro valor, em reais</label><div class="apoiar-campo-valor" id="apoiar-campo-valor"><span aria-hidden="true">R$</span><input id="apoiar-valor-livre" type="text" inputmode="decimal" autocomplete="off" placeholder="outro valor" aria-describedby="apoiar-valor-erro"></div></div></div><p class="apoiar-valor-erro" id="apoiar-valor-erro" aria-live="polite"></p><p class="apoiar-dica" id="apoiar-dica">Sem valor fixo: você digita o valor na hora de confirmar no banco.</p><p class="apoiar-nota">Apoio voluntário, uma vez só: sem assinatura, sem cobrança recorrente e sem recompensa prometida. O que volta é a leitura aberta pra todo mundo.</p></div><div class="apoiar-pagamento"><p class="apoiar-passo"><span aria-hidden="true">2</span>Aponte a câmera ou copie</p><div class="apoiar-qr" id="apoiar-qr">'+Z(Y,"QR code do Pix da UnLibrary, sem valor fixo")+'</div><p class="apoiar-valor-atual" id="apoiar-valor-atual" aria-live="polite"><strong>Sem valor fixo</strong>Você digita o valor no app do seu banco.</p></div><div class="apoiar-confirmar"><p class="apoiar-quem">Quem recebe<strong>'+s+'</strong>Confere esse nome na tela do banco antes de confirmar.</p><div class="apoiar-acoes"><button class="botao-principal" id="apoiar-copiar-codigo" type="button">Copiar código Pix</button><button class="botao-secundario" id="apoiar-compartilhar" type="button">Compartilhar</button></div><p class="apoiar-retorno" id="apoiar-retorno" aria-live="polite"></p><details class="apoiar-codigo-caixa"><summary>Ver o código copia e cola</summary><p class="apoiar-codigo" id="apoiar-codigo" aria-label="Código Pix copia e cola">'+Y+'</p></details></div><div class="apoiar-chave-caixa"><div class="apoiar-chave-linha"><span>Prefere a chave direta? É o CPF de quem recebe:<code>'+pa()+'</code></span><button class="botao-link" id="apoiar-copiar-chave" type="button">Copiar chave</button></div></div><div class="apoiar-destino" aria-label="Para onde vai o apoio"><p class="apoiar-destino-titulo">Para onde vai</p><ul><li><strong>Livro novo no acervo</strong><span>Edição com a ortografia de hoje, pronta pra ler no navegador e no Kindle.</span></li><li><strong>Revisão do que já está no ar</strong><span>Correção do que escapa nas 416 edições publicadas.</span></li><li><strong>Site rápido e aberto</strong><span>Leitura gratuita pra todo mundo, sem assinatura e sem paywall.</span></li></ul></div></section></main>';var p=document.querySelector("footer");p.parentNode.insertBefore(f,p),sa(f)}}function la(f){var p=document.getElementById("apoiar-retorno");p&&(p.textContent=f)}function oa(f,p,o){function u(){if(la(p),o){var m=o.textContent;o.textContent="Copiado ✓",setTimeout(function(){o.textContent=m},2200)}}function i(){la("Não consegui copiar sozinho — seleciona o código aqui em cima e copia na mão.")}navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(f).then(u,function(){aa(f)?u():i()}):aa(f)?u():i()}function aa(f){var p=document.createElement("textarea");p.value=f,p.style.position="fixed",p.style.opacity="0",document.body.appendChild(p),p.select();var o=!1;try{o=document.execCommand("copy")}catch{o=!1}return p.remove(),o}var ua=100,W=1e6;function F(f){var p=Math.floor(f/100),o=f%100,u=String(p).replace(/\B(?=(\d{3})+(?!\d))/g,".");return"R$ "+u+","+String(o).padStart(2,"0")}function ta(f){var p=String(f).replace(/R\$/gi,"").replace(/\s/g,"");if(!p)return 0;if(!/^[\d.,]+$/.test(p))return null;var o,u="";if(p.indexOf(",")>=0){var i=p.split(",");if(i.length!==2)return null;o=i[0].replace(/\./g,""),u=i[1]}else if(p.indexOf(".")>=0){var m=p.split("."),y=m[m.length-1];m.length===2&&y.length>=1&&y.length<=2?(o=m[0],u=y):o=m.join("")}else o=p;return!/^\d+$/.test(o||"0")||!/^\d{0,2}$/.test(u)?null:parseInt(o||"0",10)*100+parseInt((u+"00").slice(0,2),10)}function sa(f){var p=f.querySelector("#apoiar-dica"),o=f.querySelector("#apoiar-valor-livre"),u=f.querySelector("#apoiar-campo-valor"),i=f.querySelector("#apoiar-valor-erro"),m=f.querySelectorAll(".apoiar-valores button");function y(e){i.textContent=e||"",u.classList.toggle("erro",!!e),o.setAttribute("aria-invalid",e?"true":"false")}function t(e,r){K=e,B=z(e);var c=e?"QR code do Pix da UnLibrary no valor de "+F(e):"QR code do Pix da UnLibrary, sem valor fixo";f.querySelector("#apoiar-qr").innerHTML=Z(B,c),f.querySelector("#apoiar-codigo").textContent=B,f.querySelector("#apoiar-valor-atual").innerHTML=e?"<strong>"+F(e)+" travado no QR</strong>No banco o valor já vem preenchido: é só conferir e confirmar.":"<strong>Sem valor fixo</strong>Você digita o valor no app do seu banco.",m.forEach(function(a){a.setAttribute("aria-pressed",a===r?"true":"false")}),p.textContent=e?F(e)+" já está no QR e no copia e cola. Obrigado!":"Sem valor fixo: você digita o valor na hora de confirmar no banco."}m.forEach(function(e){e.addEventListener("click",function(){y(""),o.value="",t(e.dataset.valor?parseInt(e.dataset.valor,10):null,e)})}),o.addEventListener("input",function(){var e=ta(o.value);e===0?(y(""),t(null,m[0])):e===null?(y("Confira o valor digitado: use apenas números, como 20 ou 20,50. O QR permanece sem valor fixo."),t(null,null)):e<ua?(y("O valor mínimo para fixar no QR é "+F(ua)+". Para apoiar com outro valor, use o QR sem valor fixo e informe o valor no banco."),t(null,null)):e>W?(y("O valor máximo para fixar no QR é "+F(W)+". Confira o valor digitado; o QR permanece sem valor fixo."),t(null,null)):(y(""),t(e,null))}),o.addEventListener("blur",function(){K&&ta(o.value)===K&&(o.value=F(K).replace("R$ ",""))}),f.querySelector("#apoiar-copiar-codigo").addEventListener("click",function(){oa(B,K?"Código de "+F(K)+" copiado. É só colar no Pix copia e cola do seu banco.":"Código copiado. É só colar no Pix copia e cola do seu banco.",this)}),f.querySelector("#apoiar-copiar-chave").addEventListener("click",function(){oa(n,"Chave copiada: é o CPF de "+s+".",this)}),f.querySelector("#apoiar-compartilhar").addEventListener("click",function(){var e=this;navigator.share?navigator.share({title:"Apoie a UnLibrary",text:"A UnLibrary mantém clássicos gratuitos com a ortografia de hoje. "+(K?"Se quiser apoiar o projeto com um Pix de "+F(K)+", é por aqui:":"Se quiser apoiar o projeto com um Pix de qualquer valor, é por aqui:"),url:E}).then(function(){la("Valeu por espalhar a palavra.")},function(){}):oa(E,"Link da página de apoio copiado, pronto pra colar onde quiser.",e)})}function fa(){var f=rotaAtualURL().split("/")[0];if(f==="apoiar"){na();try{rotaAtual="apoiar"}catch{}document.querySelectorAll(".pagina").forEach(function(p){p.classList.toggle("ativa",p.id==="pagina-apoiar")}),document.querySelectorAll("[data-rota]").forEach(function(p){p.setAttribute("aria-current",p.dataset.rota==="apoiar"?"page":"false")}),document.title="Apoie a UnLibrary · UnLibrary",window.scrollTo({top:0})}}if(window.addEventListener("rota",fa),typeof desenharSobre=="function"){var ma=desenharSobre;desenharSobre=function(f){if(ma(f),!(!f||f.querySelector(".sobre-apoio"))){var p=document.createElement("div");p.className="sobre-apoio",p.innerHTML="<h2>Quem mantém a UnLibrary</h2><p>Projeto independente de "+s+', mantido também por quem lê aqui. Cada apoio vira livro novo no acervo e edição revisada, com a leitura continuando gratuita para todo mundo.</p><a class="botao-secundario" href="/apoiar">Apoiar a UnLibrary</a>',f.appendChild(p)}}}fa()})(),(function(){if(window.__unlibSocial)return;window.__unlibSocial=!0;const n=["lendo","lido","quero-ler"],d={lendo:"Lendo agora",lido:"Já leu","quero-ler":"Quer ler"};let l=null,s=null,E=null,L;const N=t=>{const e=new Date(t),r=new Date,c=e.toLocaleTimeString("pt-BR",{hour:"2-digit",minute:"2-digit"});return e.toDateString()===r.toDateString()?"hoje, "+c:e.toLocaleDateString("pt-BR",{day:"numeric",month:"short"})+", "+c},z=t=>(t&&t.nome||"").trim()||t&&t.apelido||"leitor da UnLibrary",Y=t=>(String(t||"U").trim().charAt(0)||"U").toUpperCase(),B=(t,e,r)=>t+" "+(t===1?e:r);function K(t){if(!CATALOGO.length)return[];const e=semAcento(t.genero);return CATALOGO.filter(r=>{const c=semAcento(r.genero);return t.slug==="terror"?c.includes("terror")||c.includes("horror"):t.slug==="contos"?c==="conto"||c==="contos":c===e}).sort((r,c)=>(c.destaque?1:0)-(r.destaque?1:0)||(r.ordem??9999)-(c.ordem??9999))}const ra=t=>CATALOGO.find(e=>e.slug===t)||null;async function Z(t){if(!sessao)return L=null,null;if(L!==void 0&&!t&&L&&L.user_id===sessao.user.id)return L;try{L=(await lerAutenticado("perfis_publicos?select=*&user_id=eq."+sessao.user.id))[0]||null}catch{L=null}return L}async function pa(){const t=await Z(!1);return t&&(t.nome||"").trim()?t.nome.trim().slice(0,80):(await nomeAutorAtual()||"leitor da UnLibrary").slice(0,80)}async function na(){const t=$("#conteudo-grupos");if(!t)return;t.innerHTML='<div class="social-cabeca"><p class="sobrelinha">Grupos de leitura</p><h1>Um grupo para <em>cada gênero</em>.</h1><p class="intro">Romance, poesia, terror, conto de fadas: entra no grupo do que você gosta de ler, conta o que achou e pega a próxima leitura na conversa. <strong>Sem pressa e sem spoiler sem aviso.</strong></p></div><div id="social-grupos-corpo">'+skCartoesLista(6)+'</div><section class="social-secao"><p class="sobrelinha">Leitores</p><h2>Leitores com <em>perfil público</em></h2><div id="social-leitores-corpo">'+skLinhas(3)+"</div></section>";let e,r,c,a,g=[];try{if([e,r,c,a]=await Promise.all([buscarPublicoUmaVez("grupos?select=*&order=nome.asc"),buscarPublicoUmaVez("grupo_membros?select=grupo_id"),buscarPublicoUmaVez("grupo_mensagens?select=grupo_id"),buscarPublicoUmaVez("perfis_publicos?select=user_id,apelido,nome,bio&order=atualizado_em.desc&limit=24")]),sessao)try{g=(await lerAutenticado("grupo_membros?select=grupo_id&user_id=eq."+sessao.user.id)).map(_=>_.grupo_id)}catch{}}catch{if(rotaAtual!=="grupos")return;t.innerHTML='<div class="social-vazio"><strong>Não consegui abrir os grupos agora.</strong>Verifique sua conexão e tente de novo daqui a pouco.</div>';return}if(rotaAtual!=="grupos")return;const A=_=>_.reduce((S,D)=>(S[D.grupo_id]=(S[D.grupo_id]||0)+1,S),{}),q=A(r),h=A(c),R=e.map(_=>{const S=K(_),D=S.slice(0,5).map(X=>capaImg(X,' loading="lazy"')).join("");return'<a class="social-grupo-cartao" href="/grupo/'+escapar(_.slug)+'"><span class="social-grupo-capas" aria-hidden="true">'+D+'</span><span class="social-grupo-corpo">'+(g.includes(_.id)?'<span class="social-selo-entrou">Você está neste grupo</span>':"")+"<h2>"+escapar(_.nome)+"</h2><p>"+escapar(_.descricao)+'</p><span class="social-numeros"><span><strong>'+(CATALOGO.length?S.length:"—")+"</strong> "+(S.length===1?"livro no acervo":"livros no acervo")+"</span><span><strong>"+(q[_.id]||0)+"</strong> "+((q[_.id]||0)===1?"leitor":"leitores")+"</span><span><strong>"+(h[_.id]||0)+"</strong> "+((h[_.id]||0)===1?"mensagem":"mensagens")+"</span></span></span></a>"}).join(""),U=a.length?'<div class="social-leitores">'+a.map(_=>'<a class="social-leitor-cartao" href="/@'+escapar(_.apelido)+'"><span class="social-avatar" aria-hidden="true">'+escapar(Y(z(_)))+'</span><span class="quem"><span class="nome">'+escapar(z(_))+'</span><br><span class="apelido">@'+escapar(_.apelido)+"</span>"+(_.bio?'<span class="bio">'+escapar(_.bio)+"</span>":"")+"</span></a>").join("")+"</div>":'<div class="social-vazio"><strong>Nenhum perfil público ainda.</strong>O perfil nasce privado e só aparece se a pessoa tornar público. '+(sessao?'Quer ser o primeiro? <a href="/conta">Abre o seu na sua conta</a>.':'<a href="/criar-conta">Cria sua conta</a> e abre o seu quando quiser.')+"</div>",M=$("#social-grupos-corpo");M&&(M.innerHTML='<div class="social-grade-grupos">'+R+"</div>",entrarSuave(M));const H=$("#social-leitores-corpo");H&&(H.innerHTML='<p class="intro">Estes leitores ligaram o perfil público por vontade própria. Abra o perfil, veja o que a pessoa deixou público e siga para acompanhar a leitura dela.</p>'+U,entrarSuave(H))}const la='<div class="social-cartao"><h2>Convivência da mesa</h2><ul class="social-regras"><li><strong>Spoiler só com aviso.</strong> Conta até que capítulo vai antes de entregar o final.</li><li><strong>Discorda do livro, não da pessoa.</strong> Gosto não se discute no grito.</li><li><strong>Sem spam nem link solto.</strong> Indicação boa vem com o porquê.</li><li><strong>Mensagem sua, você apaga.</strong> Errou, escreveu no grupo errado, mudou de ideia: apaga e pronto.</li></ul></div>';async function oa(t){const e=$("#conteudo-grupo");if(!e)return;s=null,E=null,e.innerHTML='<div class="sk-topo-lista" aria-hidden="true">'+skLinha("curta")+skLinha("titulo")+skLinha("")+'</div><div style="margin-top:30px">'+skMensagens(3)+"</div>";const r=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(t);let c=null;try{c=(await lerPublico("grupos?select=*&"+(r?"id=eq."+encodeURIComponent(t):"slug=eq."+encodeURIComponent(t))))[0]||null}catch{}if(rotaAtual!=="grupo")return;if(!c){e.innerHTML='<div class="social-vazio"><strong>Esse grupo não existe.</strong>O endereço parece incompleto. <a href="/grupos">Volta pros grupos</a> e escolhe uma mesa.</div>';return}document.title=c.nome+" · Grupo de leitura · UnLibrary";const a=K(c);e.innerHTML='<p class="migalha"><a href="/grupos">Grupos</a> · '+escapar(c.genero)+'</p><section class="social-grupo-topo"><p class="sobrelinha">Grupo de leitura</p><h1>'+escapar(c.nome)+'</h1><p class="descricao">'+escapar(c.descricao)+'</p><div class="social-numeros" id="social-grupo-numeros"><span><strong>'+(CATALOGO.length?a.length:"—")+"</strong> "+(a.length===1?"livro deste gênero no acervo":"livros deste gênero no acervo")+'</span><span id="social-grupo-membros-conta"></span></div><div class="social-grupo-acoes" id="social-grupo-acoes"></div><p class="social-status" id="social-grupo-status" role="status"></p></section><div class="social-grupo-grade"><div class="social-grupo-coluna"><h2 class="social-conversa-titulo">A conversa</h2><p class="social-conversa-intro">O que o pessoal anda lendo, relendo e discutindo. A conversa se atualiza sozinha enquanto você está aqui.</p><div class="clube-conversa"><div class="clube-mensagens" id="social-grupo-mensagens" aria-live="polite">'+skMensagens(3)+'</div><div id="social-grupo-form-area"></div></div>'+(a.length?'<section class="social-secao"><p class="sobrelinha">Pra puxar assunto</p><h2>Do acervo, <em>pra esta mesa</em></h2><p class="intro">Alguns livros de '+escapar(c.genero.toLowerCase())+" que já estão na casa. Leu algum? Conta na conversa.</p>"+gradeHTML(a.slice(0,8))+"</section>":"")+'</div><aside class="social-grupo-lateral"><div class="social-cartao"><h2>Quem está na mesa</h2><div id="social-grupo-membros">'+skLinhas(2)+"</div></div>"+la+"</aside></div>",s={dados:c,souMembro:!1},await aa(!0)}async function aa(t){if(!s||rotaAtual!=="grupo")return;const e=s.dados;let r,c;try{[r,c]=await Promise.all([lerPublico("grupo_membros?select=user_id,entrou_em&grupo_id=eq."+e.id+"&order=entrou_em.asc"),lerPublico("grupo_mensagens?select=id,user_id,nome,texto,criado_em&grupo_id=eq."+e.id+"&order=criado_em.asc&limit=200")])}catch{return}if(rotaAtual!=="grupo"||!s||s.dados.id!==e.id)return;s.souMembro=!!(sessao&&r.some(g=>g.user_id===sessao.user.id)),ua(),ta();const a=$("#social-grupo-membros-conta");a&&(a.innerHTML="<strong>"+r.length+"</strong> "+(r.length===1?"leitor na mesa":"leitores na mesa")+" · <strong>"+c.length+"</strong> "+(c.length===1?"mensagem":"mensagens")),F(c,t),W(r)}function ua(){const t=$("#social-grupo-acoes");if(!t||!s)return;if(!sessao){t.innerHTML='<a class="botao-principal" href="/entrar">Entrar pra participar</a><a class="botao-secundario" href="/criar-conta">Criar conta</a>';return}t.innerHTML=s.souMembro?'<button type="button" class="botao-secundario" id="social-sair-grupo">Sair do grupo</button>':'<button type="button" class="botao-principal" id="social-entrar-grupo">Entrar no grupo</button>';const e=$("#social-entrar-grupo"),r=$("#social-sair-grupo"),c=$("#social-grupo-status");e&&e.addEventListener("click",async()=>{e.disabled=!0,e.textContent="Entrando…";try{await escreverBanco("grupo_membros","POST",{grupo_id:s.dados.id,user_id:sessao.user.id},"return=minimal"),c&&(c.textContent="Pronto, você sentou na mesa. Conta o que anda lendo."),await aa(!1)}catch{e.disabled=!1,e.textContent="Entrar no grupo",c&&(c.className="social-status erro",c.textContent="Não consegui te colocar no grupo agora. Tenta de novo.")}}),r&&r.addEventListener("click",async()=>{if(r.dataset.confirmando!=="1"){r.dataset.confirmando="1",r.textContent="Sair mesmo? Suas mensagens ficam";return}r.disabled=!0,r.textContent="Saindo…";try{await escreverBanco("grupo_membros?grupo_id=eq."+s.dados.id+"&user_id=eq."+sessao.user.id,"DELETE",null,"return=minimal"),c&&(c.textContent="Você saiu do grupo. A mesa continua aqui se quiser voltar."),await aa(!1)}catch{r.disabled=!1,r.dataset.confirmando="",r.textContent="Sair do grupo"}})}async function W(t){const e=$("#social-grupo-membros");if(!e)return;if(!t.length){e.innerHTML="<p>Ninguém sentou ainda. A primeira cadeira é de quem chegar.</p>";return}let r=[];try{r=await lerPublico("perfis_publicos?select=user_id,apelido,nome&user_id=in.("+t.map(A=>A.user_id).join(",")+")")}catch{}if(rotaAtual!=="grupo")return;const c={};r.forEach(A=>{c[A.user_id]=A});const a=t.filter(A=>c[A.user_id]),g=t.length-a.length;e.innerHTML=(a.length?'<ul class="social-membros">'+a.map(A=>{const q=c[A.user_id];return'<li><span class="social-avatar-mini" aria-hidden="true">'+escapar(Y(z(q)))+'</span><a href="/@'+escapar(q.apelido)+'">'+escapar(z(q))+'</a><span class="apelido">@'+escapar(q.apelido)+"</span></li>"}).join("")+"</ul>":"")+(g?'<p class="social-membros-nota">'+(a.length?"E mais ":"")+B(g,"leitor","leitores")+" com o perfil fechado — participa da conversa, mas não abre a ficha pra ninguém. Direito de cada um.</p>":"")}function F(t,e){const r=$("#social-grupo-mensagens");if(!r)return;const c=t.map(a=>a.id).join(",");if(!(c===E&&!e)){if(E=c,!t.length){r.innerHTML='<div class="clube-vazio"><strong>A mesa está quieta por enquanto.</strong>Ninguém escreveu ainda. Quem entra primeiro puxa o assunto: o que você anda lendo?</div>';return}r.innerHTML=t.map(a=>{const g=sessao&&a.user_id===sessao.user.id;return'<article class="clube-mensagem"><span class="clube-avatar" aria-hidden="true">'+escapar(Y(a.nome))+'</span><div class="clube-mensagem-corpo"><div class="clube-mensagem-cabeca"><span class="quem">'+escapar(a.nome)+'</span><span class="quando">'+escapar(N(a.criado_em))+'</span></div><p class="social-msg-texto">'+escapar(a.texto)+"</p>"+(g?'<div class="clube-acoes-item"><button type="button" class="clube-acao perigo" data-social-apagar-msg="'+escapar(a.id)+'">Apagar</button></div>':"")+"</div></article>"}).join(""),r.querySelectorAll("[data-social-apagar-msg]").forEach(a=>a.addEventListener("click",async()=>{if(a.dataset.confirmando!=="1"){a.dataset.confirmando="1",a.classList.add("confirmando"),a.textContent="Apagar mesmo?";return}a.disabled=!0,a.textContent="Apagando…";try{await escreverBanco("grupo_mensagens?id=eq."+a.dataset.socialApagarMsg,"DELETE",null,"return=minimal"),E=null,await aa(!1)}catch{a.disabled=!1,a.dataset.confirmando="",a.classList.remove("confirmando"),a.textContent="Apagar"}})),r.scrollTop=r.scrollHeight}}function ta(){const t=$("#social-grupo-form-area");if(!(!t||!s)&&!(t.dataset.estado===(sessao?s.souMembro?"membro":"fora":"sem-conta")&&t.innerHTML)){if(t.dataset.estado=sessao?s.souMembro?"membro":"fora":"sem-conta",!sessao){t.innerHTML='<div class="clube-form">'+conviteEntrarHTML("Pra escrever na conversa, entra na sua conta. Ler, todo mundo lê.")+"</div>";return}if(!s.souMembro){t.innerHTML='<div class="clube-vazio"><strong>Você ainda não está neste grupo.</strong>Entra no grupo pra escrever na conversa. Ler, você já está lendo.</div>';return}t.innerHTML='<form class="clube-form" id="social-form-msg"><label class="sr-only" for="social-texto-msg">Sua mensagem pro grupo</label><textarea id="social-texto-msg" maxlength="1000" required placeholder="O que você anda lendo? Conta sem entregar o final…"></textarea><div class="clube-form-linha"><button type="submit" class="botao-principal">Mandar pra mesa</button><span class="social-status" id="social-msg-status" role="status"></span></div></form>',$("#social-form-msg").addEventListener("submit",async e=>{e.preventDefault();const r=$("#social-texto-msg"),c=r.value.trim(),a=$("#social-msg-status");if(!c)return;const g=e.target.querySelector('[type="submit"]');g.disabled=!0,g.textContent="Mandando…";try{await escreverBanco("grupo_mensagens","POST",{grupo_id:s.dados.id,user_id:sessao.user.id,nome:await pa(),texto:c.slice(0,1e3)},"return=minimal"),r.value="",E=null,await aa(!1)}catch{a&&(a.className="social-status erro",a.textContent="Não consegui mandar agora. Sua mensagem continua aí, tenta de novo.")}finally{g.disabled=!1,g.textContent="Mandar pra mesa"}})}}async function sa(t){const e=$("#conteudo-leitor");if(!e)return;e.innerHTML='<div class="sk-ficha" aria-hidden="true"><div class="sk sk-avatar"></div><div>'+skLinha("titulo")+skLinha("")+skLinha("curta")+'</div></div><div style="margin-top:36px">'+ESQUELETO_GRADE+"</div>";let r=null;try{r=(await lerPublico("perfis_publicos?select=user_id,apelido,nome,bio,estante_publica,mostrar_lendo&apelido=eq."+encodeURIComponent(String(t||"").toLowerCase())))[0]||null}catch{}if(rotaAtual!=="leitor")return;if(!r){e.innerHTML='<div class="social-vazio"><strong>Este perfil não está público.</strong>Ou o apelido não existe, ou a pessoa mantém o perfil fechado — aqui, perfil nasce privado e só abre se o dono ligar. <a href="/grupos">Veja quem tem perfil público</a>.</div>';return}document.title=z(r)+" (@"+r.apelido+") · UnLibrary";let c={seguidores:0,seguindo:0},a=[],g=[],A=!1;try{const[S,D,X]=await Promise.all([lerPublico("seguir_contagens?select=seguidores,seguindo&user_id=eq."+r.user_id),lerPublico("estante_publica_leitor?select=slug,estado,atualizado_em&user_id=eq."+r.user_id+"&order=atualizado_em.desc"),lerPublico("listas?select=id,titulo,descricao&user_id=eq."+r.user_id+"&publica=eq.true&order=atualizado_em.desc")]);S[0]&&(c=S[0]),a=D,g=X}catch{}if(sessao&&sessao.user.id!==r.user_id)try{A=(await lerAutenticado("seguir_leitores?select=seguido_id&seguidor_id=eq."+sessao.user.id+"&seguido_id=eq."+r.user_id)).length>0}catch{}if(rotaAtual!=="leitor")return;const q=sessao&&sessao.user.id===r.user_id,h=a.filter(S=>S.estado==="lendo").map(S=>ra(S.slug)).filter(Boolean),R=a.filter(S=>S.estado!=="lendo"),U=n.filter(S=>S!=="lendo").map(S=>{const D=R.filter(X=>X.estado===S).map(X=>ra(X.slug)).filter(Boolean);return D.length?'<section class="social-estado-bloco"><h2>'+d[S]+'<span class="conta">'+B(D.length,"livro","livros")+"</span></h2>"+gradeHTML(D)+"</section>":""}).join(""),M=r.estante_publica||r.mostrar_lendo?(h.length?'<div class="social-lendo">'+capaImg(h[0])+'<div><p class="rotulo">Lendo agora</p><h2><a href="/livro/'+escapar(h[0].slug)+'">'+escapar(h[0].titulo)+'</a></h2><p class="autor">'+escapar(h[0].autor)+(h.length>1?" · e mais "+B(h.length-1,"livro","livros")+" em andamento":"")+"</p></div></div>":"")+(U||(h.length?"":'<div class="social-vazio"><strong>Estante aberta, mas ainda vazia por aqui.</strong>'+z(r)+" ligou a estante pública e ainda não guardou livro nela — ou guardou e o catálogo ainda está carregando.</div>")):'<div class="social-vazio"><strong>A estante deste perfil é privada.</strong>'+z(r)+" abriu o perfil, mas não a estante. Cada coisa é uma escolha: perfil, estante e o que está lendo ligam e desligam separados.</div>";e.innerHTML='<p class="migalha"><a href="/grupos">Grupos e leitores</a> · @'+escapar(r.apelido)+'</p><section class="social-ficha"><p class="sobrelinha">Perfil do leitor</p><div class="social-ficha-topo"><span class="social-ficha-selo" aria-hidden="true">'+escapar(Y(z(r)))+"</span><div><h1>"+escapar(z(r))+'</h1><p class="apelido">@'+escapar(r.apelido)+"</p>"+(r.bio?'<p class="bio">'+escapar(r.bio)+"</p>":"")+'</div></div><dl class="social-ficha-dados"><div><dt>Seguidores</dt><dd id="social-conta-seguidores">'+c.seguidores+"</dd></div><div><dt>Segue</dt><dd>"+c.seguindo+"</dd></div>"+(r.estante_publica||r.mostrar_lendo?"<div><dt>Na estante pública</dt><dd>"+a.length+"</dd></div>":"")+'</dl><div class="social-ficha-acoes">'+(q?'<a class="botao-principal" href="/conta">Editar meu perfil</a><span style="align-self:center;color:rgba(255,253,247,.8)">É você. Assim os outros te veem.</span>':sessao?'<button type="button" class="'+(A?"botao-secundario":"botao-principal")+'" id="social-seguir-botao" aria-pressed="'+A+'">'+(A?"Seguindo ✓ — tocar pra deixar de seguir":"Seguir "+escapar(z(r).split(" ")[0]))+"</button>":'<a class="botao-principal" href="/entrar">Entrar pra seguir</a><a class="botao-secundario" href="/criar-conta">Criar conta</a>')+'<button type="button" class="botao-secundario" id="social-copiar-ficha">Copiar link do perfil</button></div><p class="social-status" id="social-leitor-status" role="status" style="color:#a8dcb8"></p></section>'+M+(g.length?'<section class="social-secao"><p class="sobrelinha">Listas abertas</p><h2>Listas de <em>'+escapar(z(r).split(" ")[0])+'</em></h2><div class="social-listas-leitor">'+g.map(S=>'<a href="/lista/'+escapar(S.id)+'"><strong>'+escapar(S.titulo)+"</strong>"+(S.descricao?"<span>"+escapar(S.descricao)+"</span>":"")+"</a>").join("")+"</div></section>":"");const H=$("#social-copiar-ficha");H&&H.addEventListener("click",async()=>{const S=location.origin+"/@"+r.apelido;try{await navigator.clipboard.writeText(S),H.textContent="Link copiado ✓"}catch{H.textContent=S}setTimeout(()=>{H.textContent="Copiar link do perfil"},2600)});const _=$("#social-seguir-botao");_&&_.addEventListener("click",async()=>{const S=$("#social-leitor-status");_.disabled=!0;try{A?(await escreverBanco("seguir_leitores?seguidor_id=eq."+sessao.user.id+"&seguido_id=eq."+r.user_id,"DELETE",null,"return=minimal"),A=!1,c.seguidores=Math.max(0,c.seguidores-1),S&&(S.textContent="Você deixou de seguir "+z(r)+". Sem drama.")):(await escreverBanco("seguir_leitores","POST",{seguidor_id:sessao.user.id,seguido_id:r.user_id},"return=minimal"),A=!0,c.seguidores+=1,S&&(S.textContent="Seguindo. O que "+z(r).split(" ")[0]+" deixar público aparece na sua conta, em “Quem você segue”."));const D=$("#social-conta-seguidores");D&&(D.textContent=c.seguidores),_.className=A?"botao-secundario":"botao-principal",_.setAttribute("aria-pressed",String(A)),_.textContent=A?"Seguindo ✓ — tocar pra deixar de seguir":"Seguir "+z(r).split(" ")[0]}catch{S&&(S.textContent="Não consegui agora. Tenta de novo daqui a pouco.")}finally{_.disabled=!1}})}const fa=t=>/^[a-z0-9][a-z0-9_.-]{2,29}$/.test(t);function ma(t){const e=semAcento(t).replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"").slice(0,24);return e.length>=3?e:""}async function f(t){if(!sessao||rotaAtual!=="conta")return;const e=document.querySelector(".conta-detalhes");if(!e){(t||0)<25&&setTimeout(()=>f((t||0)+1),200);return}if(e.querySelector("#social-bloco-conta"))return;const r=document.createElement("div");r.className="conta-bloco",r.id="social-bloco-conta",r.innerHTML="<h2>Seu perfil de leitor</h2>"+skLinhas(3);const c=document.querySelector("#conta-comunidade-social")||document.querySelector("#conta-comunidade");if(c)c.appendChild(r);else{const O=[...e.querySelectorAll(".conta-bloco")].find(w=>w.querySelector("#habito-conta"));O?e.insertBefore(r,O):e.appendChild(r)}const a=await Z(!0);if(rotaAtual!=="conta"||!document.body.contains(r))return;let g="";try{g=await nomeAutorAtual()||""}catch{}const A=normalizarApelido((sessao.user.user_metadata||{}).apelido||""),q=a?a.apelido:A||ma(g);r.innerHTML='<h2>Seu perfil de leitor</h2><p class="social-conta-nota">Seu perfil nasce <strong>fechado</strong> e continua assim até você ligar. Ligando, outros leitores veem seu nome, apelido e bio — <strong>seu email nunca aparece</strong>, pra ninguém. Estante e o que você está lendo são escolhas separadas, e desligar qualquer uma some na hora.</p><form id="social-form-perfil"><label class="social-campo">Seu @ de leitor<span class="campo-apelido"><span class="arroba" aria-hidden="true">@</span><input name="apelido" value="'+escapar(q)+'" maxlength="30" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="ex.: marina-le" aria-describedby="social-apelido-status"></span><span class="apelido-status" id="social-apelido-status" role="status"></span><span class="dica">Letras minúsculas, números, ponto, hífen ou underline, de 3 a 30. Seu endereço fica <code>unlib.vercel.app/@<span id="social-apelido-previa">'+escapar(q||"seu-apelido")+'</span></code></span></label><label class="social-campo">Bio curta <span style="font-weight:500;color:var(--texto-suave)">(opcional)</span><textarea name="bio" maxlength="280" placeholder="O que você anda lendo, relendo, procurando…">'+escapar(a&&a.bio?a.bio:"")+'</textarea><span class="dica"><span id="social-bio-conta">'+(a&&a.bio?a.bio.length:0)+'</span> de 280 caracteres</span></label><div class="social-interruptores"><label class="social-interruptor"><input type="checkbox" name="perfil_publico"'+(a&&a.perfil_publico?" checked":"")+'><span><span class="rotulo">Perfil público</span><span class="explica">Nome, apelido e bio visíveis pra qualquer pessoa, e outros leitores podem te seguir. Desligou, a ficha some na hora.</span></span></label><label class="social-interruptor"><input type="checkbox" name="estante_publica"'+(a&&a.estante_publica?" checked":"")+'><span><span class="rotulo">Estante pública</span><span class="explica">Quem abrir seu perfil vê os livros que você guardou, já leu e quer ler. Só vale com o perfil público ligado.</span></span></label><label class="social-interruptor"><input type="checkbox" name="mostrar_lendo"'+(a&&a.mostrar_lendo?" checked":"")+'><span><span class="rotulo">Mostrar o que estou lendo</span><span class="explica">O livro em andamento aparece no seu perfil e para quem segue você. Desligou, some na hora.</span></span></label></div><div class="social-conta-acoes"><a class="botao-secundario" id="social-ver-perfil" href="/@'+escapar(a?a.apelido:q)+'"'+(a&&a.perfil_publico?"":" hidden")+'>Ver meu perfil</a></div><p class="auto-status" id="social-conta-status" role="status" aria-live="polite"></p></form><div id="social-quem-sigo"></div><div id="social-meus-grupos"></div>';const h=r.querySelector("#social-form-perfil"),R=h.querySelector('[name="apelido"]'),U=h.querySelector('[name="bio"]'),M=r.querySelector("#social-conta-status"),H=ligarValidacaoApelido(R,r.querySelector("#social-apelido-status"),{dica:a?"":"Você ainda não tem @: escolhe um e ele salva sozinho assim que estiver livre. O perfil continua privado até você ligar.",apelidoAtual:a?a.apelido:""});R.addEventListener("input",()=>{r.querySelector("#social-apelido-previa").textContent=normalizarApelido(R.value)||"seu-apelido"}),!a&&q&&H.conferirAgora(),U.addEventListener("input",()=>{r.querySelector("#social-bio-conta").textContent=U.value.length});let _=a?{apelido:a.apelido,bio:a.bio||"",perfil_publico:!!a.perfil_publico,estante_publica:!!a.estante_publica,mostrar_lendo:!!a.mostrar_lendo}:null,S=!1,D=!1;const X=()=>({apelido:normalizarApelido(R.value),bio:U.value.trim().slice(0,280),perfil_publico:h.querySelector('[name="perfil_publico"]').checked,estante_publica:h.querySelector('[name="estante_publica"]').checked,mostrar_lendo:h.querySelector('[name="mostrar_lendo"]').checked}),va=(O,w)=>!!w&&O.apelido===w.apelido&&O.bio===w.bio&&O.perfil_publico===w.perfil_publico&&O.estante_publica===w.estante_publica&&O.mostrar_lendo===w.mostrar_lendo;function ga(){_&&["perfil_publico","estante_publica","mostrar_lendo"].forEach(O=>{h.querySelector('[name="'+O+'"]').checked=_[O]})}async function P(O){const w=X();if(va(w,_))return!0;const ha=problemaApelido(w.apelido);if(ha)return ga(),pintarAutoStatus(M,"erro","Não salvou: "+ha.charAt(0).toLowerCase()+ha.slice(1)),!1;if(!_||_.apelido!==w.apelido){const Q=await H.conferirAgora();if(Q!=="livre"&&Q!=="atual")return ga(),pintarAutoStatus(M,"erro",Q==="ocupado"?"Não salvou: esse @ já é de outro leitor. Escolhe uma variação aqui em cima.":Q==="limite"?"Não salvou: muita conferência seguida por aqui. Espera um minutinho e mexe no campo de novo.":"Não salvou: não consegui conferir se esse @ está livre agora. Confere a conexão e mexe no campo de novo."),!1}if(S)return D=!0,!1;S=!0,pintarAutoStatus(M,"salvando","Salvando…");const ba={user_id:sessao.user.id,apelido:w.apelido,nome:g?g.slice(0,80):null,bio:w.bio||null,perfil_publico:w.perfil_publico,estante_publica:w.estante_publica,mostrar_lendo:w.mostrar_lendo,atualizado_em:new Date().toISOString()};try{await escreverBanco("perfis_publicos?on_conflict=user_id","POST",ba,"resolution=merge-duplicates,return=representation"),_=w,L=ba,H.definirAtual(w.apelido);const Q=h.querySelector("#social-ver-perfil");Q&&(Q.href="/@"+w.apelido,Q.hidden=!w.perfil_publico);const ya=document.querySelector(".conta2-apelido");return ya&&(ya.textContent="@"+w.apelido+(w.perfil_publico?" · perfil público":" · perfil privado")),pintarAutoStatus(M,"salvo",O||(w.perfil_publico?"Salvo. Perfil público em unlib.vercel.app/@"+w.apelido:"Salvo. Perfil privado — ninguém vê, ninguém segue.")),!0}catch(Q){return ga(),pintarAutoStatus(M,"erro",Q&&Q.codigo==="23505"?"Não salvou: esse @ acabou de ficar com outro leitor. Escolhe outro, vai que o próximo é o seu.":Q&&Q.codigo==="23514"?"Não salvou: esse nome é reservado pra própria UnLibrary. Escolhe outro @.":"Não consegui salvar agora. Confere a conexão e tenta de novo; o que você escreveu continua aqui.",()=>P(O)),!1}finally{S=!1,D&&(D=!1,P())}}const ia=agendadorAuto(1e3,()=>P());R.addEventListener("input",()=>ia.agendar()),R.addEventListener("blur",()=>ia.agora()),U.addEventListener("input",()=>ia.agendar()),U.addEventListener("blur",()=>ia.agora()),h.addEventListener("submit",O=>{O.preventDefault(),ia.agora(),document.activeElement&&document.activeElement.blur()}),window.addEventListener("pagehide",()=>{document.body.contains(h)&&ia.pendente()&&ia.agora()}),h.querySelectorAll(".social-interruptor input").forEach(O=>O.addEventListener("change",()=>{P("Salvo. "+{perfil_publico:"Perfil público",estante_publica:"Estante pública",mostrar_lendo:"Mostrar o que estou lendo"}[O.name]+(O.checked?" ligada — já está valendo.":" desligada — já sumiu."))})),p(r),o(r)}async function p(t){const e=t.querySelector("#social-quem-sigo");if(!e||!sessao)return;let r=[];try{const c=await lerAutenticado("seguir_leitores?select=seguido_id&seguidor_id=eq."+sessao.user.id);if(c.length){const a=c.map(q=>q.seguido_id),[g,A]=await Promise.all([lerPublico("perfis_publicos?select=user_id,apelido,nome&user_id=in.("+a.join(",")+")"),lerPublico("estante_publica_leitor?select=user_id,slug,estado&estado=eq.lendo&user_id=in.("+a.join(",")+")&order=atualizado_em.desc")]);r=g.map(q=>({perfil:q,lendo:A.filter(h=>h.user_id===q.user_id).map(h=>ra(h.slug)).filter(Boolean)[0]||null}))}}catch{}document.body.contains(e)&&(e.innerHTML='<h3 style="font-size:24px;margin:36px 0 8px">Quem você segue</h3>'+(r.length?'<p class="social-conta-nota" style="margin-bottom:16px">Só aparece aqui o que cada pessoa deixou público.</p><div class="social-seguindo-lista">'+r.map(({perfil:c,lendo:a})=>'<div class="social-seguindo-item">'+(a?capaImg(a,' loading="lazy"'):'<span class="social-avatar" aria-hidden="true">'+escapar(Y(z(c)))+"</span>")+'<div class="quem"><div class="nome"><a href="/@'+escapar(c.apelido)+'">'+escapar(z(c))+`</a> <span style="font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--verde);font-weight:500">@`+escapar(c.apelido)+'</span></div><div class="lendo-agora">'+(a?'Lendo <a href="/livro/'+escapar(a.slug)+'">'+escapar(a.titulo)+"</a>":"Não está mostrando o que está lendo agora.")+"</div></div></div>").join("")+"</div>":'<p class="social-conta-nota">Você ainda não segue ninguém. <a href="/grupos" style="color:var(--verde);font-weight:800">Veja quem tem perfil público</a> e segue quem lê parecido com você.</p>'))}async function o(t){const e=t.querySelector("#social-meus-grupos");if(!e||!sessao)return;let r=[];try{const c=await lerAutenticado("grupo_membros?select=grupo_id&user_id=eq."+sessao.user.id);c.length&&(r=await lerPublico("grupos?select=slug,nome&id=in.("+c.map(a=>a.grupo_id).join(",")+")&order=nome.asc"))}catch{}document.body.contains(e)&&(e.innerHTML='<h3 style="font-size:24px;margin:36px 0 8px">Seus grupos</h3>'+(r.length?'<div class="social-meus-grupos">'+r.map(c=>'<a href="/grupo/'+escapar(c.slug)+'">'+escapar(c.nome)+"</a>").join("")+"</div>":'<p class="social-conta-nota">Você ainda não sentou em nenhuma mesa. <a href="/grupos" style="color:var(--verde);font-weight:800">Escolhe um grupo por gênero</a> e entra na conversa.</p>'))}function u(){const t=rotaAtualURL().split("/"),e=t[0]||"";return["leitor","grupos","grupo"].includes(e)?(rotaAtual=e,document.querySelectorAll(".pagina").forEach(r=>r.classList.toggle("ativa",r.id==="pagina-"+e)),document.querySelectorAll("[data-rota]").forEach(r=>r.setAttribute("aria-current",r.dataset.rota===(e==="grupo"?"grupos":e)?"page":"false")),window.scrollTo({top:0}),l&&(clearInterval(l),l=null),e==="grupos"?(document.title="Grupos de leitura · UnLibrary",na()):e==="grupo"?(oa(decodeURIComponent(t[1]||"")),l=setInterval(()=>{rotaAtual==="grupo"&&!document.hidden&&aa(!1)},8e3)):sa(decodeURIComponent(t[1]||"")),!0):(l&&(clearInterval(l),l=null),s=null,!1)}window.addEventListener("rota",u);const i=desenharConta;desenharConta=async function(){await i(),f()},sessao&&rotaAtual==="conta"&&f();const m=desenharTudo;let y=!1;desenharTudo=function(){m(),!y&&CATALOGO.length&&(y=!0,rotaAtual==="grupos"?na():rotaAtual==="grupo"&&s?oa(s.dados.slug):rotaAtual==="leitor"&&sa(decodeURIComponent(rotaAtualURL().replace(/^leitor\//,""))))},queueMicrotask(u)})();const SYNC={db:null,filaCache:[],enviando:null,relogio:null,ultimoOk:0,aplicandoRemoto:!1};function syncAbrirDb(){return SYNC.db||(SYNC.db=new Promise((n,d)=>{const l=indexedDB.open("unlib-sync",1);l.onupgradeneeded=()=>{const s=l.result;s.objectStoreNames.contains("fila")||s.createObjectStore("fila",{keyPath:"chave"}),s.objectStoreNames.contains("sessao")||s.createObjectStore("sessao",{keyPath:"id"})},l.onsuccess=()=>n(l.result),l.onerror=()=>d(l.error)})),SYNC.db}async function syncLoja(n,d,l){const s=await syncAbrirDb();return new Promise((E,L)=>{const N=s.transaction(n,d),z=l(N.objectStore(n));N.oncomplete=()=>E(z?z.result:void 0),N.onerror=()=>L(N.error),N.onabort=()=>L(N.error)})}const syncGuardarSessaoIdb=()=>{if(!("indexedDB"in window))return Promise.resolve();const n=temConta()?{id:"atual",user_id:sessao.user.id,access_token:sessao.access_token,refresh_token:sessao.refresh_token,expires_at:sessao.expires_at,supa_url:SUPA_URL,supa_key:SUPA_KEY}:null;return syncLoja("sessao","readwrite",d=>n?d.put(n):d.delete("atual")).catch(()=>{})};async function syncAtualizarCache(){try{SYNC.filaCache=await syncLoja("fila","readonly",n=>n.getAll())||[]}catch{SYNC.filaCache=[]}return syncDesenharEstado(),SYNC.filaCache}function syncPendentes(){return temConta()?SYNC.filaCache.filter(n=>n.user_id===sessao.user.id).length:0}function syncDesenharEstado(){const n=document.querySelector("#continuar-sync");if(!n)return;const d=syncPendentes();let l="ok",s;temConta()?d&&!navigator.onLine?(l="espera",s="Sem conexão: seu progresso será salvo na conta quando a internet voltar."):d?(l="espera",s="Salvando seu progresso…"):s="Progresso salvo na sua conta.":(l="local",s='Crie uma <a href="/criar-conta">conta gratuita</a> para continuar a leitura em outro aparelho.'),n.className="continuar-sync "+l,n.innerHTML='<span class="ponto" aria-hidden="true"></span><span>'+s+"</span>"}async function syncEnfileirar(n,d,l,s,E){if(!temConta()||!("indexedDB"in window))return;const L={chave:sessao.user.id+"|"+n,user_id:sessao.user.id,metodo:d,caminho:l,corpo:s??null,prefer:E||"resolution=merge-duplicates,return=minimal",quando:Date.now()},N=SYNC.filaCache.findIndex(z=>z.chave===L.chave);N>=0?SYNC.filaCache[N]=L:SYNC.filaCache.push(L);try{await syncLoja("fila","readwrite",z=>z.put(L)),await syncGuardarSessaoIdb()}catch{return}syncDesenharEstado(),syncRegistrarBackground(),clearTimeout(SYNC.relogio),SYNC.relogio=setTimeout(()=>syncEnviarFila(),350)}async function syncRegistrarBackground(){try{if(!("serviceWorker"in navigator))return;const n=await navigator.serviceWorker.ready;n.sync&&await n.sync.register("unlib-sync")}catch{}}async function syncEnviarFila(){if(SYNC.enviando)return SYNC.enviando;if(!temConta()||!navigator.onLine)return syncDesenharEstado(),!1;SYNC.enviando=(async()=>{await syncAtualizarCache();const n=SYNC.filaCache.filter(l=>l.user_id===sessao.user.id).sort((l,s)=>l.quando-s.quando);let d=!0;for(const l of n){let s;try{s=await fetchAutenticado(SUPA_URL+l.caminho,{method:l.metodo,headers:{"Content-Type":"application/json",Prefer:l.prefer},body:l.corpo!=null?JSON.stringify(l.corpo):void 0})}catch{d=!1;break}if(s.ok||s.status===404)await syncLoja("fila","readwrite",E=>E.delete(l.chave)).catch(()=>{});else if(s.status===401||s.status===429||s.status>=500){d=!1;break}else await syncLoja("fila","readwrite",E=>E.delete(l.chave)).catch(()=>{})}return d&&(SYNC.ultimoOk=Date.now()),await syncGuardarSessaoIdb(),await syncAtualizarCache(),d})();try{return await SYNC.enviando}finally{SYNC.enviando=null}}function syncEnviarAoFechar(){if(!(!temConta()||!navigator.onLine))for(const n of SYNC.filaCache.filter(d=>d.user_id===sessao.user.id).slice(0,20))try{fetch(SUPA_URL+n.caminho,{method:n.metodo,keepalive:!0,headers:{apikey:SUPA_KEY,Authorization:"Bearer "+sessao.access_token,"Content-Type":"application/json",Prefer:n.prefer},body:n.corpo!=null?JSON.stringify(n.corpo):void 0}).catch(()=>{})}catch{}}const chavePrefsEm="unlib-prefs-em";function syncPrefsLocais(){return{leitor:prefsLeitor(),tema:modoTemaAtual()}}function syncEnfileirarPrefs(){if(!temConta()||SYNC.aplicandoRemoto)return;const n=Date.now();try{localStorage.setItem(chavePrefsEm,String(n))}catch{}syncEnfileirar("prefs","PATCH","/rest/v1/perfis?id=eq."+sessao.user.id,{preferencias:syncPrefsLocais(),preferencias_em:new Date(n).toISOString()},"return=minimal")}async function syncPuxarPrefs(){if(temConta())try{const n=await fetchAutenticado(SUPA_URL+"/rest/v1/perfis?select=preferencias,preferencias_em&id=eq."+sessao.user.id);if(!n.ok)return;const d=(await n.json())[0];if(!d)return;const l=instanteDe(d.preferencias_em),s=Number(localStorage.getItem(chavePrefsEm))||0;if(d.preferencias&&l>s){SYNC.aplicandoRemoto=!0;try{d.preferencias.leitor&&(localStorage.setItem("unlib-leitor-prefs",JSON.stringify({...LEITOR_PREFS_PADRAO,...d.preferencias.leitor})),aplicarPrefsLeitor(),atualizarControlesLeitor(prefsLeitor())),MODOS_TEMA.includes(d.preferencias.tema)&&aplicarTema(d.preferencias.tema),localStorage.setItem(chavePrefsEm,String(l))}catch{}finally{SYNC.aplicandoRemoto=!1}}else s>l&&syncEnfileirarPrefs()}catch{}}enviarProgressoRemoto=function(n){if(!temConta())return;const d=n&&n.slug||LEITOR.slug;if(!d)return;const l=lerMapaLocal(chaveProgresso)[d]||{},s={user_id:sessao.user.id,slug:d,capitulo:n.cap??l.cap??null,total_capitulos:n.total??l.total??null,pct:pctValido(n.pct??l.pct),atualizado_em:new Date(instanteDe(n.atualizado)||Date.now()).toISOString()},E=n.rolagem??l.rolagem;E!=null&&(s.rolagem=+Number(E).toFixed(4)),syncEnfileirar("progresso:"+d,"POST","/rest/v1/progresso_leitura?on_conflict=user_id,slug",s),naEstante(d)&&syncEnfileirar("estante:"+d,"POST","/rest/v1/estante_usuario",{user_id:sessao.user.id,slug:d,estado:estadoDe(d),progresso:pctDe(d),atualizado_em:s.atualizado_em})},enviarLeituraRemota=function(n){if(!temConta())return;const d=progressoDe(n),l=new Date(Math.max(Date.now(),d.atualizado||0)).toISOString();naEstante(n)&&syncEnfileirar("estante:"+n,"POST","/rest/v1/estante_usuario",{user_id:sessao.user.id,slug:n,estado:estadoDe(n),progresso:pctDe(n),atualizado_em:l});const s=lerMapaLocal(chaveProgresso)[n]||{},E={user_id:sessao.user.id,slug:n,pct:pctDe(n),atualizado_em:l};d.cap!=null&&(E.capitulo=d.cap),d.total!=null&&(E.total_capitulos=d.total),s.rolagem!=null&&(E.rolagem=+Number(s.rolagem).toFixed(4)),syncEnfileirar("progresso:"+n,"POST","/rest/v1/progresso_leitura?on_conflict=user_id,slug",E)};const alternarEstanteSync=alternarEstante;alternarEstante=function(n){const d=alternarEstanteSync(n),l=lerMapaLocal("unlib-estante-removidos");return d?(delete l[n],salvarMapaLocal("unlib-estante-removidos",l),temConta()&&syncEnfileirar("estante:"+n,"POST","/rest/v1/estante_usuario",{user_id:sessao.user.id,slug:n,estado:estadoDe(n),progresso:pctDe(n),atualizado_em:new Date().toISOString()})):(l[n]=Date.now(),salvarMapaLocal("unlib-estante-removidos",l),temConta()&&syncEnfileirar("estante:"+n,"DELETE","/rest/v1/estante_usuario?user_id=eq."+sessao.user.id+"&slug=eq."+encodeURIComponent(n),null,"return=minimal")),d},subirCaderno=async function(){if(!temConta())return!1;try{const n=(JSON.parse(localStorage.getItem(chaveApagados))||[]).slice(-200);localStorage.setItem(chaveApagados,JSON.stringify(n));for(const d of n){const l=d.tipo==="grifo"?"grifos":"notas";syncEnfileirar("apagar:"+l+":"+d.id,"DELETE","/rest/v1/"+l+"?id=eq."+encodeURIComponent(d.id),null,"return=minimal")}}catch{}for(const[n,d]of Object.entries(lerMapaLocal(chaveGrifos)))for(const l of d)syncEnfileirar("grifo:"+l.id,"POST","/rest/v1/grifos",{id:l.id,user_id:sessao.user.id,slug:n,capitulo:l.capitulo,trecho:l.trecho,contexto:l.contexto||null,cor:l.cor||"verde",criado_em:l.criado_em});for(const[n,d]of Object.entries(lerMapaLocal(chaveNotas)))for(const l of d)syncEnfileirar("nota:"+l.id,"POST","/rest/v1/notas",{id:l.id,user_id:sessao.user.id,slug:n,capitulo:l.capitulo??null,texto:l.texto,criado_em:l.criado_em,atualizado_em:l.atualizado_em||l.criado_em});return!0},enviarHabitoRemoto=function(n,d,l){if(!usuarioHabito())return;const E=l&&l.metodo||"POST",L=l&&l.consulta||"",N="habito:"+n+":"+E+":"+(Array.isArray(d)?"lote":JSON.stringify(d||L));syncEnfileirar(N,E,"/rest/v1/"+n+L,d??null)};const salvarPrefsLeitorSync=salvarPrefsLeitor;salvarPrefsLeitor=function(n){salvarPrefsLeitorSync(n),syncEnfileirarPrefs()};const aplicarTemaSync=aplicarTema;aplicarTema=function(n){aplicarTemaSync(n),SYNC.aplicandoRemoto||syncEnfileirarPrefs()};const sincronizarEstanteSync=sincronizarEstante;sincronizarEstante=async function(){if(!temConta())return;await syncEnviarFila();const n=lerMapaLocal("unlib-estante-removidos"),d=lerEstante();await sincronizarEstanteSync();let l=!1;const s=lerEstante().filter(E=>n[E]&&!d.includes(E)?(l=!0,!1):!0);l&&(salvarEstante(s),atualizarContador()),await syncPuxarPrefs(),desenharContinuarLendo()};async function sincronizarTudo(n){if(!temConta()){syncDesenharEstado();return}if(await syncGuardarSessaoIdb(),await syncAtualizarCache(),!navigator.onLine){syncDesenharEstado();return}await syncEnviarFila(),await sincronizarEstante(),sincronizarHabito(),rotaAtual==="ler"&&LEITOR.slug&&(await puxarProgressoRemoto(LEITOR.slug),await sincronizarCaderno(LEITOR.slug),aplicarGrifosDoCapitulo(),desenharCaderno()),desenharContinuarLendo(),syncDesenharEstado()}window.addEventListener("online",()=>sincronizarTudo("online")),window.addEventListener("offline",()=>syncDesenharEstado()),window.addEventListener("pageshow",()=>sincronizarTudo("abriu")),window.addEventListener("focus",()=>sincronizarTudo("foco")),document.addEventListener("visibilitychange",()=>{document.visibilityState==="hidden"?(rotaAtual==="ler"&&salvarPosicaoAgora(),syncEnviarAoFechar()):sincronizarTudo("voltou")}),window.addEventListener("pagehide",()=>{rotaAtual==="ler"&&salvarPosicaoAgora(),syncEnviarAoFechar()}),"serviceWorker"in navigator&&navigator.serviceWorker.addEventListener("message",n=>{n.data&&n.data.tipo==="unlib-sincronizar"&&sincronizarTudo("background-sync")}),(function(){const d=$("#continuar-lendo"),l=Object.values(lerMapaLocal(chaveProgresso)).some(s=>s&&Number(s.pct)>=1&&Number(s.pct)<=99&&Number(s.cap)>0);d&&(l||temConta())&&rotaAtual==="inicio"&&desenharContinuarEsqueleto(),syncAtualizarCache().then(()=>sincronizarTudo("abertura"))})(),(function () {
  /* Kindle na Estante (unificado) + bloco em Minha conta.
     Um estado so, bonito e discreto, nas duas telas: sincronizando,
     sincronizado, freio anti-bloqueio segurando (estado normal, nunca
     erro) e motivo real quando a Amazon nao deixa. Nunca duas caixas
     de erro, sucesso nunca em vermelho. A sincronizacao acontece ao
     abrir conta/estante e ao voltar pra aba, respeitando a janela do
     servidor (automatica 10 min, manual 60 s): quem manda no ritmo e
     o servidor, a tela so mostra. */
  const chamar = async (acao, extra) => {
    // Teto de tempo por acao: sincronizar pode demorar (posicao de
    // varios livros), mas nunca pode ficar pendurado pra sempre
    // com a tela dizendo "sincronizando".
    const teto = acao === "sincronizar" || acao === "concluir" ? 120000 : 30000;
    let r;
    try {
      r = await fetchAutenticado("/api/kindle-conta", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ acao, ...(extra || {}) }),
        signal: AbortSignal.timeout(teto),
      });
    } catch (e) {
      const semRede = !navigator.onLine;
      const err = new Error(semRede
        ? "Você está sem conexão agora. O progresso sincroniza sozinho quando a internet voltar; nada do que já está aqui se perde."
        : "A Amazon demorou demais pra responder agora. A gente tenta de novo sozinho daqui a pouco; seu progresso guardado continua aqui.");
      err.tipo = semRede ? "rede" : "demora";
      throw err;
    }
    const dados = await r.json().catch(() => ({}));
    if (!r.ok) {
      const err = new Error(dados.erro || "Não foi possível concluir agora. Tente de novo daqui a pouco.");
      err.tipo = dados.erroTipo || null;
      throw err;
    }
    return dados;
  };
  const hora = iso => iso ? new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : "";
  const quandoFoi = iso => {
    if (!iso) return "";
    const min = Math.round((Date.now() - Date.parse(iso)) / 60000);
    if (min < 1) return "agora";
    if (min < 60) return "há " + min + (min === 1 ? " minuto" : " minutos");
    const d = new Date(iso);
    return "em " + d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short" }) + ", às " + hora(iso);
  };
  const rotaKindle = () => {
    const p = location.pathname.replace(/\/+$/, "") || "/";
    if (p === "/conta" || p === "/entrar" || p === "/criar-conta") return "conta";
    if (p === "/estante") return "estante";
    return "";
  };

  let estado = null;          // ultimo estado vindo do servidor
  let biblioteca = null;      // titulos da biblioteca (acao biblioteca)
  let sincronizando = null;   // promessa em andamento
  let ultimoEstadoEm = 0;
  let relogioFreio = null;
  let avisoOk = "";           // sucesso transitorio (ex.: progresso novo)

  function faseAtual() {
    if (sincronizando) return "sincronizando";
    if (!estado || !estado.conectado) return "ocioso";
    if (estado.ultimoErro) return "erro";
    // Freio segurando a proxima automatica depois de um sucesso e
    // estado normal: check verde, nunca cara de alerta.
    return "ok";
  }
  function textoStatus() {
    const fase = faseAtual();
    if (fase === "sincronizando") return { fase, texto: "Sincronizando com a Amazon…" };
    if (!estado || !estado.conectado) return { fase, texto: "" };
    const proxima = estado.proximaAutomaticaEm;
    if (fase === "erro") {
      const tipo = estado.ultimoErroTipo;
      if (tipo === "sessao")
        return { fase, texto: "A Amazon recusou a sessão guardada, então a sincronização parou. Reconecte pra voltar a atualizar; seu progresso guardado continua aqui.", reconectar: true };
      if (tipo === "protecao")
        return { fase: "freio", texto: "A Amazon pediu uma pausa nas consultas (proteção dela). A gente tenta de novo sozinho" + (proxima ? " às " + hora(proxima) : " daqui a pouco") + "; seu progresso guardado continua aqui." };
      return { fase, texto: estado.ultimoErro + (proxima ? " Nova tentativa automática às " + hora(proxima) + "." : "") };
    }
    if (avisoOk) return { fase: "ok", texto: avisoOk };
    if (estado.ultimaSync)
      return { fase, texto: "Sincronizado " + quandoFoi(estado.ultimaSync) + "." };
    return { fase, texto: "A primeira sincronização já alinha o progresso dos seus livros daqui." };
  }
  function htmlStatus() {
    const { fase, texto, reconectar } = textoStatus();
    if (!texto) return "";
    const icone = fase === "sincronizando"
      ? '<span class="kc-girando" aria-hidden="true"></span>'
      : fase === "ok"
        ? '<span class="kc-ponto ok" aria-hidden="true">✓</span>'
        : '<span class="kc-ponto ' + fase + '" aria-hidden="true"></span>';
    const acao = reconectar
      ? (rotaKindle() === "conta"
        ? ' <button class="kc-status-acao" type="button" data-kc-reconectar>Reconectar conta Kindle</button>'
        : ' <a class="kc-status-acao" href="/conta" data-kc-reconectar-link>Reconectar em Minha conta</a>')
      : "";
    return '<div class="kc-status kc-status-' + fase + '" role="status" aria-live="polite">' + icone +
      '<p>' + escapar(texto) + acao + "</p></div>";
  }
  function pintarStatus() {
    document.querySelectorAll("[data-kc-status]").forEach(el => { el.innerHTML = htmlStatus(); ligarAcoesStatus(el); });
    const manualBloqueado = estado && estado.proximaManualEm && Date.parse(estado.proximaManualEm) > Date.now();
    document.querySelectorAll("[data-kc-sincronizar]").forEach(b => {
      b.disabled = !!sincronizando || !!manualBloqueado;
      b.textContent = sincronizando ? "Sincronizando…" : manualBloqueado ? "Aguardando a Amazon…" : "Sincronizar agora";
    });
  }
  function ligarAcoesStatus(raiz) {
    const link = raiz.querySelector("[data-kc-reconectar-link]");
    link && link.addEventListener("click", () => {
      try { sessionStorage.setItem("unlibrary-kindle-reconectar", "1"); } catch {}
    });
    const botao = raiz.querySelector("[data-kc-reconectar]");
    botao && botao.addEventListener("click", () => iniciarConexao(document.getElementById("bloco-kindle-conta")));
  }
  function agendarFreio() {
    clearTimeout(relogioFreio);
    if (!estado || !estado.conectado || sincronizando) return;
    const proxima = estado.proximaAutomaticaEm ? Date.parse(estado.proximaAutomaticaEm) : 0;
    if (proxima > Date.now()) {
      relogioFreio = setTimeout(() => { if (rotaKindle()) aoAbrir(true); }, Math.min(proxima - Date.now() + 800, 11 * 60 * 1000));
    }
  }

  async function buscarEstado(forcar) {
    if (!sessao) return null;
    if (!forcar && estado && Date.now() - ultimoEstadoEm < 15000) return estado;
    const novo = await chamar("estado");
    ultimoEstadoEm = Date.now();
    if (novo.ativo === false) { estado = { ativo: false, conectado: false }; return estado; }
    estado = novo;
    return estado;
  }

  async function sincronizar(manual) {
    if (sincronizando) return sincronizando;
    avisoOk = "";
    sincronizando = (async () => {
      const r = await chamar("sincronizar", manual ? {} : { automatico: true });
      if (r.freio) {
        estado = { ...(estado || {}), ...r };
        ultimoEstadoEm = Date.now();
        return r;
      }
      estado = {
        ...(estado || {}), conectado: true,
        ultimaSync: r.ultimaSync, total: r.total, casados: r.casados,
        ultimoErro: null, ultimoErroTipo: null,
        proximaAutomaticaEm: r.proximaAutomaticaEm ||
          new Date(Date.now() + 10 * 60 * 1000).toISOString(),
        proximaManualEm: new Date(Date.now() + 60 * 1000).toISOString(),
      };
      ultimoEstadoEm = Date.now();
      const novos = Array.isArray(r.progressoAtualizado) ? r.progressoAtualizado.length : 0;
      avisoOk = "Progresso sincronizado com seu Kindle" +
        (novos ? " · atualizado em " + novos + (novos === 1 ? " livro da sua estante" : " livros da sua estante") : "") + ".";
      biblioteca = null;
      setTimeout(() => { avisoOk = ""; pintarStatus(); }, 2 * 60 * 1000);
      if (typeof sincronizarEstante === "function") await sincronizarEstante().catch(() => {});
      if (rotaKindle() === "estante" && typeof mostrarEstante === "function") {
        const rolagem = window.scrollY;
        mostrarEstante();
        window.scrollTo(0, rolagem);
      }
      if (typeof sincronizarHabito === "function") sincronizarHabito().catch(() => {});
      return r;
    })();
    pintarStatus();
    if (rotaKindle() === "estante") desenharSecaoEstante();
    try {
      const r = await sincronizando;
      sincronizando = null;
      await redesenhar();
      return r;
    } catch (err) {
      sincronizando = null;
      await buscarEstado(true).catch(() => {});
      if (estado && !estado.ultimoErro) {
        estado.ultimoErro = err.message;
        estado.ultimoErroTipo = err.tipo || "outro";
      }
      await redesenhar();
      throw err;
    } finally {
      agendarFreio();
    }
  }

  async function aoAbrir(forcar) {
    if (!sessao || document.hidden || !navigator.onLine || !rotaKindle() || sincronizando) return;
    let atual;
    try { atual = await buscarEstado(forcar); } catch { return; }
    if (!atual || atual.ativo === false) { await redesenhar(); return; }
    await redesenhar();
    if (!atual.conectado) return;
    if (atual.proximaAutomaticaEm && Date.parse(atual.proximaAutomaticaEm) > Date.now()) {
      pintarStatus(); agendarFreio(); return; // freio segurando: estado calmo, sem martelar
    }
    sincronizar(false).catch(() => {});
  }
  let relogioAbrir = null;
  const aoAbrirLogo = () => { clearTimeout(relogioAbrir); relogioAbrir = setTimeout(() => aoAbrir(false), 300); };

  async function redesenhar() {
    if (rotaKindle() === "conta") desenharBlocoConta();
    if (rotaKindle() === "estante") await desenharSecaoEstante();
    pintarStatus();
  }

  /* ---------- Minha conta › Kindle e dados ---------- */
  function htmlBlocoConta() {
    if (!estado) return '<div class="kindle-cabeca"><h2>Progresso do seu Kindle</h2></div><div class="kc-skeleton" aria-hidden="true"><span></span><span></span><span class="curta"></span></div>';
    if (estado.ativo === false) return "";
    if (!estado.conectado)
      return '<div class="kindle-cabeca"><h2>Progresso do seu Kindle</h2><span class="kindle-estado">não conectado</span></div>' +
        '<p class="kc-texto">Leia no Kindle e a estante acompanha: o progresso dos livros da UnLibrary aparece aqui, e livro terminado vira “lido” sozinho, contando pra sua meta. Só isso é sincronizado — sua biblioteca da Amazon não aparece aqui. O login é na Amazon e você desconecta quando quiser; o combinado inteiro está nos <a href="/termos" target="_blank" rel="noopener">Termos e Condições</a>.</p>' +
        '<div class="kindle-acoes kc-conectar-linha"><button class="botao-conta-acao principal" id="kc-conectar" type="button">Conectar conta Kindle</button></div>' +
        '<div id="kc-fluxo"></div><p class="conta-erro" id="kc-erro" role="alert"></p>';
    return '<div class="kindle-cabeca"><h2>Progresso do seu Kindle</h2><span class="kindle-estado conectado">conta conectada</span></div>' +
      '<div class="kindle-conectado"><div class="kindle-selo" aria-hidden="true">✓</div><div class="kindle-conectado-corpo">' +
      '<strong>Sua leitura no Kindle conta aqui.</strong>' +
      '<p>O progresso dos livros da UnLibrary sincroniza sozinho entre o Kindle e esta estante. Nada da sua biblioteca da Amazon aparece aqui.</p>' +
      '<div data-kc-status></div>' +
      '<div class="kindle-acoes"><a class="botao-conta-acao principal" href="/estante">Ver na sua estante</a>' +
      '<button class="botao-conta-acao" type="button" data-kc-sincronizar>Sincronizar agora</button>' +
      '<button class="botao-conta-acao perigo" id="kc-desconectar" type="button">Desconectar</button></div>' +
      '<div id="kc-fluxo"></div><p class="conta-erro" id="kc-erro" role="alert"></p>' +
      "</div></div>";
  }
  function desenharBlocoConta() {
    const bloco = document.getElementById("bloco-kindle-conta");
    if (!bloco || !sessao) return;
    if (bloco.dataset.kcMontado === "1" && document.getElementById("kc-fluxo") &&
        document.getElementById("kc-fluxo").innerHTML) { pintarStatus(); return; }
    bloco.dataset.kcMontado = "1";
    bloco.innerHTML = htmlBlocoConta();
    ligarBlocoConta(bloco);
    pintarStatus();
    let reconectar = false;
    try {
      reconectar = sessionStorage.getItem("unlibrary-kindle-reconectar") === "1";
      if (reconectar) sessionStorage.removeItem("unlibrary-kindle-reconectar");
    } catch {}
    if (reconectar && estado && estado.conectado) iniciarConexao(bloco);
  }
  function ligarBlocoConta(bloco) {
    const conectar = bloco.querySelector("#kc-conectar");
    conectar && conectar.addEventListener("click", () => iniciarConexao(bloco));
    const sync = bloco.querySelector("[data-kc-sincronizar]");
    sync && sync.addEventListener("click", () => sincronizar(true).catch(() => {}));
    const desconectar = bloco.querySelector("#kc-desconectar");
    desconectar && desconectar.addEventListener("click", async () => {
      if (!confirm("Desconectar sua conta Kindle? A chave guardada é apagada daqui e a sincronização para. Seu progresso já marcado na estante fica.")) return;
      desconectar.disabled = true; desconectar.textContent = "Desconectando…";
      try {
        await chamar("desconectar");
        biblioteca = null; avisoOk = "";
        await buscarEstado(true);
        avisoOk = "";
        desenharBlocoConta();
        const fluxo = document.getElementById("kc-fluxo");
        if (fluxo) fluxo.innerHTML = '<p class="kc-nota-final">Conta Kindle desconectada. Pra encerrar de vez, cancele o registro do aparelho “UnLibrary” em “Gerencie seu conteúdo e dispositivos”, na Amazon.</p>';
      } catch (err) {
        const erro = bloco.querySelector("#kc-erro");
        if (erro) erro.textContent = err.message;
        desconectar.disabled = false; desconectar.textContent = "Desconectar";
      }
    });
  }

  async function iniciarConexao(bloco) {
    if (!bloco) return;
    const erro = bloco.querySelector("#kc-erro");
    const mostrarErro = msg => { if (erro) erro.textContent = msg || ""; };
    mostrarErro("");
    const botao = bloco.querySelector("#kc-conectar");
    if (botao) { botao.disabled = true; botao.textContent = "Preparando a ida pra Amazon…"; }
    let inicio;
    try {
      inicio = await chamar("iniciar");
      if (!inicio.disponivel) throw new Error(inicio.erro || "A conexão não está disponível agora.");
    } catch (err) {
      mostrarErro(err.message);
      if (botao) { botao.disabled = false; botao.textContent = "Conectar conta Kindle"; }
      return;
    }
    const fluxo = bloco.querySelector("#kc-fluxo") || bloco;
    fluxo.innerHTML =
      '<div class="kc-aviso-cachorro"><span class="kc-cachorro" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="8" r="2.4"/><circle cx="17" cy="8" r="2.4"/><path d="M4.5 13.5c0-2 3.4-3.5 7.5-3.5s7.5 1.5 7.5 3.5c0 2.8-3.4 5-7.5 5s-7.5-2.2-7.5-5Z"/><circle cx="12" cy="15" r="1.4" fill="currentColor" stroke="none"/></svg></span>' +
      '<p><strong>Antes de ir:</strong> depois de entrar, a Amazon mostra uma página com um cachorro, parecendo erro. <strong>Não é erro: é o sinal de que deu certo.</strong> Copia o endereço daquela página e volta pra cá — a gente reconhece e conclui sozinho.</p></div>' +
      '<ol class="passos-kindle kc-passos">' +
      '<li><span class="num">1</span><div><strong class="passo-titulo">Entre na Amazon</strong><p>Login numa aba nova, com código de verificação se ela pedir.</p><p class="kc-acao-linha"><a class="botao-conta-acao principal" href="' + escapar(inicio.loginUrl) + '" target="_blank" rel="noopener">Abrir login da Amazon</a></p></div></li>' +
      '<li><span class="num">2</span><div><strong class="passo-titulo">Viu o cachorro? Copia o endereço</strong><p>É a página final da Amazon. Copia o endereço inteiro da barra do navegador e volta pra esta aba.</p></div></li>' +
      '<li><span class="num">3</span><div><strong class="passo-titulo">A gente conclui sozinho</strong><p>Ao voltar, reconhecemos o endereço copiado e terminamos a conexão sem você colar nada. Se o navegador não deixar ler a cópia, é só colar no campo abaixo.</p></div></li></ol>' +
      '<label class="kc-campo">Endereço da página final da Amazon<span class="kc-campo-dica">Cola aqui se a conclusão automática não acontecer.</span>' +
      '<input id="kc-codigo" type="text" autocomplete="off" spellcheck="false" placeholder="https://www.amazon.com.br/…"></label>' +
      '<p class="kc-reconhecido-msg" id="kc-reconhecido" role="status"></p>' +
      '<div class="kindle-acoes"><button class="botao-conta-acao principal" id="kc-concluir" type="button">Concluir conexão</button></div>';
    if (botao) { botao.disabled = false; botao.textContent = "Conectar conta Kindle"; }
    const campo = fluxo.querySelector("#kc-codigo");
    const reconhecido = fluxo.querySelector("#kc-reconhecido");
    let concluindo = false;
    const codigoDe = texto => {
      try {
        const url = new URL(String(texto || "").trim());
        return /(^|\.)amazon\.com\.br$/.test(url.hostname)
          ? (url.searchParams.get("openid.oa2.authorization_code") || "") : "";
      } catch { return ""; }
    };
    const concluir = async texto => {
      if (concluindo) return;
      const bruto = String(texto || "").trim();
      if (!bruto) { mostrarErro("Cola o endereço da página final da Amazon, aquela do cachorro, no campo acima."); return; }
      concluindo = true; mostrarErro("");
      const btn = fluxo.querySelector("#kc-concluir");
      btn.disabled = true; btn.textContent = "Conectando e sincronizando seu progresso…";
      try {
        const r = await chamar("concluir", { codigo: bruto });
        biblioteca = null;
        await buscarEstado(true);
        if (r.erroSync && estado && !estado.ultimoErro) {
          estado.ultimoErro = r.erroSync; estado.ultimoErroTipo = r.erroSyncTipo || "outro";
        }
        if (!r.erroSync) {
          const total = estado && estado.total;
          avisoOk = "Conta conectada. O progresso dos seus livros da UnLibrary já sincroniza com o Kindle.";
        }
        const blocoAtual = document.getElementById("bloco-kindle-conta");
        if (blocoAtual) { blocoAtual.dataset.kcMontado = ""; desenharBlocoConta(); }
        if (typeof sincronizarEstante === "function") sincronizarEstante().catch(() => {});
      } catch (err) {
        concluindo = false;
        mostrarErro(err.message);
        btn.disabled = false; btn.textContent = "Concluir conexão";
      }
    };
    campo.addEventListener("paste", () => setTimeout(() => {
      if (codigoDe(campo.value)) {
        campo.classList.add("kc-reconhecido");
        reconhecido.textContent = "Endereço reconhecido. Concluindo…";
        concluir(campo.value);
      } else if (campo.value.trim()) {
        mostrarErro("Esse endereço não é o da página final da Amazon. É o da página do cachorro, depois de entrar.");
      }
    }, 30));
    campo.addEventListener("input", () => {
      const ok = !!codigoDe(campo.value);
      campo.classList.toggle("kc-reconhecido", ok);
      reconhecido.textContent = ok ? "Endereço reconhecido." : "";
      if (ok) mostrarErro("");
    });
    campo.addEventListener("keydown", e => {
      if (e.key === "Enter") { e.preventDefault(); concluir(campo.value); }
    });
    fluxo.querySelector("#kc-concluir").addEventListener("click", () => concluir(campo.value));
    const lerCopia = async () => {
      if (concluindo || document.hidden || !document.hasFocus() || !navigator.clipboard || !navigator.clipboard.readText) return;
      try {
        const texto = await navigator.clipboard.readText();
        if (codigoDe(texto)) {
          campo.value = texto.trim();
          campo.classList.add("kc-reconhecido");
          reconhecido.textContent = "Endereço reconhecido. Concluindo…";
          document.removeEventListener("visibilitychange", lerCopia);
          window.removeEventListener("focus", lerCopia);
          concluir(texto);
        }
      } catch {}
    };
    document.addEventListener("visibilitychange", lerCopia);
    window.addEventListener("focus", lerCopia);
  }

  /* ---------- Estante unificada: biblioteca Kindle dentro ---------- */
  function secaoEstante() {
    let secao = document.getElementById("kc-estante");
    if (secao) return secao;
    const conteudo = document.getElementById("conteudo-estante");
    if (!conteudo) return null;
    secao = document.createElement("section");
    secao.id = "kc-estante";
    secao.className = "kc-estante";
    conteudo.before(secao);
    return secao;
  }
  async function desenharSecaoEstante() {
    const secao = secaoEstante();
    if (!secao) return;
    if (!sessao || !estado || estado.ativo === false) { secao.innerHTML = ""; secao.hidden = true; return; }
    secao.hidden = false;
    if (!estado.conectado) {
      secao.innerHTML =
        '<div class="kc-estante-convite"><div><h2>Leia no Kindle, <em>continue aqui</em>.</h2>' +
        '<p>Conecte sua conta Amazon e o progresso dos livros da UnLibrary sincroniza sozinho entre o Kindle e esta estante — parou lá, continua aqui; terminou lá, vira “lido” aqui.</p></div>' +
        '<a class="botao-conta-acao principal" href="/conta">Conectar conta Amazon</a></div>';
      return;
    }
    secao.innerHTML =
      '<div class="kc-estante-convite kc-estante-sincronizado"><div><h2>Progresso <em>sincronizado</em> com seu Kindle.</h2>' +
      '<p>Os livros da UnLibrary acompanham sua leitura no Kindle automaticamente. Sua biblioteca da Amazon não aparece aqui — só o progresso dos livros daqui.</p>' +
      '<div data-kc-status></div></div>' +
      '<button class="botao-conta-acao" type="button" data-kc-sincronizar>Sincronizar agora</button></div>';
    const sync = secao.querySelector("[data-kc-sincronizar]");
    sync && sync.addEventListener("click", () => sincronizar(true).catch(() => {}));
    pintarStatus();
  }

  /* /meu-kindle virou a Estante: link antigo cai aqui dentro. */
  window.desenharMeuKindle = function () {
    history.replaceState(history.state, "", "/estante");
    window.dispatchEvent(new Event("rota"));
  };
  window.addEventListener("rota", () => {
    if (location.pathname.replace(/\/+$/, "") === "/meu-kindle") { window.desenharMeuKindle(); return; }
    aoAbrirLogo();
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) aoAbrirLogo(); });
  window.addEventListener("focus", aoAbrirLogo);
  window.addEventListener("pageshow", aoAbrirLogo);
  window.addEventListener("online", aoAbrirLogo);
  new MutationObserver(() => {
    if (rotaKindle() === "conta" && document.getElementById("bloco-kindle-conta") &&
        !document.getElementById("bloco-kindle-conta").dataset.kcMontado) aoAbrirLogo();
    if (rotaKindle() === "estante" && document.getElementById("conteudo-estante") &&
        !document.getElementById("kc-estante")) aoAbrirLogo();
  }).observe(document.body, { childList: true, subtree: true });
  aoAbrirLogo();
})();

/* Avatar da conta, foto de perfil e pesquisa no header (v2026-12-26.3) */
(function(){
  if(window.__unlibAvatarBusca)return; window.__unlibAvatarBusca=true;
  const MOTIVOS=[
    ['livro-aberto','#0e3b2a','#f3e7cd','<path d="M32 20c-6-4-14-5-20-3v28c6-2 14-1 20 3 6-4 14-5 20-3V17c-6-2-14-1-20 3Z" fill="none" stroke="#c99a4a" stroke-width="3"/><path d="M32 20v28" stroke="#c99a4a" stroke-width="3"/>'],
    ['lua','#14231c','#f3e7cd','<path d="M42 14a18 18 0 1 0 8 30A20 20 0 0 1 42 14Z" fill="#c99a4a"/><circle cx="46" cy="18" r="2.4" fill="#f3e7cd"/>'],
    ['pena','#f3e7cd','#0e3b2a','<path d="M46 12C32 16 20 30 17 48l-2 6 6-2C39 49 50 34 46 12Z" fill="#1d6b4a"/><path d="M18 52C26 38 36 26 46 16" stroke="#f3e7cd" stroke-width="2.6" fill="none"/>'],
    ['marcador','#1d6b4a','#f3e7cd','<path d="M24 10h16v38l-8-7-8 7Z" fill="#c99a4a"/>'],
    ['coruja','#0e3b2a','#f3e7cd','<circle cx="24" cy="28" r="7" fill="none" stroke="#f3e7cd" stroke-width="3"/><circle cx="40" cy="28" r="7" fill="none" stroke="#f3e7cd" stroke-width="3"/><circle cx="24" cy="28" r="2.4" fill="#c99a4a"/><circle cx="40" cy="28" r="2.4" fill="#c99a4a"/><path d="M28 42h8l-4 5Z" fill="#c99a4a"/>'],
    ['chave','#f3e7cd','#0e3b2a','<circle cx="24" cy="32" r="11" fill="none" stroke="#1d6b4a" stroke-width="4"/><path d="M33 25 50 10M42 18l6 6M36 24l5 5" stroke="#c99a4a" stroke-width="4" stroke-linecap="round"/>'],
    ['vela','#14231c','#f3e7cd','<path d="M32 10c5 7 5 12 0 17-5-5-5-10 0-17Z" fill="#c99a4a"/><rect x="25" y="30" width="14" height="22" rx="3" fill="#f3e7cd"/>'],
    ['estrela','#1d6b4a','#f3e7cd','<path d="m32 10 6 14 15 2-11 10 3 15-13-8-13 8 3-15L11 26l15-2Z" fill="#c99a4a"/>']
  ];
  const presetURI=m=>'data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="'+m[1]+'"/>'+m[3]+'</svg>');
  const BRANCO='data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#e9e2d2"/><circle cx="32" cy="25" r="11" fill="#b9c4bb"/><path d="M10 58c3-12 12-17 22-17s19 5 22 17Z" fill="#b9c4bb"/></svg>');
  let meuAvatar=null, buscando=false;
  async function carregarAvatar(){
    if(!(typeof sessao!=='undefined'&&sessao)||buscando)return; buscando=true;
    try{
      const r=await fetchAutenticado(SUPA_URL+'/rest/v1/perfis_publicos?select=avatar&user_id=eq.'+sessao.user.id);
      if(r.ok){const j=await r.json(); meuAvatar=(j[0]&&j[0].avatar)||''; try{meuAvatar?localStorage.setItem('unlibrary-avatar',JSON.stringify({u:sessao.user.id,src:meuAvatar})):localStorage.removeItem('unlibrary-avatar');}catch{} pintarHeader();}
    }catch{} buscando=false;
  }
  function pintarHeader(){
    const a=document.getElementById('link-conta'); if(!a)return;
    if(typeof sessao!=='undefined'&&sessao){
      a.href='/conta'; a.classList.add('logado','botao-avatar'); a.setAttribute('aria-label','Minha conta'); a.title='Minha conta';
      const criar=document.getElementById('link-criar'); if(criar)criar.style.display='none';
      a.innerHTML='<img class="avatar-header" alt="" src="'+(meuAvatar||BRANCO)+'">';
    }else{a.classList.remove('botao-avatar');}
  }
  async function salvarAvatar(valor){
    const r=await fetchAutenticado(SUPA_URL+'/rest/v1/perfis_publicos?user_id=eq.'+sessao.user.id,{
      method:'PATCH',headers:{'Content-Type':'application/json',Prefer:'return=representation'},
      body:JSON.stringify({avatar:valor,atualizado_em:new Date().toISOString()})});
    if(!r.ok)throw new Error('Não deu pra salvar agora.');
    const j=await r.json().catch(()=>[]);
    if(!j.length)throw new Error('Complete seu @ em Minha conta primeiro.');
    meuAvatar=valor; try{valor?localStorage.setItem('unlibrary-avatar',JSON.stringify({u:sessao.user.id,src:valor})):localStorage.removeItem('unlibrary-avatar');}catch{} pintarHeader();
  }
  function montarBusca(){
    const acoes=document.querySelector('.topo-acoes'); if(!acoes||document.getElementById('botao-pesquisa'))return;
    const b=document.createElement('button'); b.type='button'; b.id='botao-pesquisa'; b.className='botao-pesquisa';
    b.setAttribute('aria-label','Pesquisar no acervo (Ctrl+K)'); b.title='Pesquisar (Ctrl+K)';
    b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>';
    acoes.prepend(b);
    const fundo=document.createElement('div'); fundo.className='busca-fundo'; fundo.hidden=true;
    fundo.innerHTML='<div class="busca-caixa" role="dialog" aria-modal="true" aria-label="Pesquisar no acervo">'+
      '<button type="button" class="busca-fechar" aria-label="Fechar a pesquisa">×</button>'+
      '<label class="busca-rotulo" for="busca-header-campo">Pesquisar no acervo</label>'+
      '<input id="busca-header-campo" type="search" enterkeyhint="search" placeholder="Título, autor ou tema — pode errar a grafia" autocomplete="off">'+
      '<button type="button" class="busca-ir">Buscar</button>'+
      '</div>';
    document.body.appendChild(fundo);
    const campo=fundo.querySelector('input');
    const fechar=()=>{fundo.hidden=true; b.focus();};
    const abrir=()=>{fundo.hidden=false; campo.value=''; setTimeout(()=>campo.focus(),30);};
    b.addEventListener('click',abrir);
    fundo.addEventListener('click',e=>{if(e.target===fundo)fechar();});
    const buscar=()=>{if(!campo.value.trim()){campo.focus();return;} const q=campo.value.trim(); fechar();
      if(typeof irParaBusca==='function')irParaBusca(q); else location.href='/acervo?q='+encodeURIComponent(q);};
    fundo.querySelector('.busca-fechar').addEventListener('click',fechar);
    fundo.querySelector('.busca-ir').addEventListener('click',buscar);
    campo.addEventListener('keydown',e=>{
      if(e.key==='Escape')fechar();
      if(e.key==='Enter')buscar();
    });
    document.addEventListener('keydown',e=>{
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault(); fundo.hidden?abrir():fechar();}
    });
  }
  function montarPicker(){
    if(location.pathname.replace(/\/+$/,'')!=='/conta'||!window.sessao)return;
    const alvo=document.getElementById('conteudo-conta'); if(!alvo||document.getElementById('bloco-avatar'))return;
    const bloco=document.createElement('section'); bloco.id='bloco-avatar'; bloco.className='bloco-avatar';
    bloco.innerHTML='<h2>Sua foto de perfil</h2><p>É a foto que a comunidade vê nos seus comentários e no seu perfil. Escolhe um avatar da casa ou importa a sua.</p>'+
      '<div class="avatar-atual"><img alt="Sua foto atual" src="'+(meuAvatar||BRANCO)+'"></div>'+
      '<div class="avatar-galeria" role="group" aria-label="Avatares da UnLibrary">'+
      MOTIVOS.map((m,i)=>'<button type="button" class="avatar-opcao" data-avatar="'+i+'" aria-label="Avatar '+m[0]+'"><img alt="" src="'+presetURI(m)+'"></button>').join('')+
      '</div><label class="botao-conta-acao avatar-importar">Importar minha foto<input type="file" accept="image/*" hidden></label>'+
      '<div class="avatar-corte" hidden><div class="corte-palco"><canvas width="280" height="280"></canvas><span class="corte-circulo" aria-hidden="true"></span></div>'+
      '<label class="corte-zoom">Zoom <input type="range" min="1" max="3" step="0.01" value="1"></label>'+
      '<p class="busca-dica">Arrasta a foto pra enquadrar no círculo.</p>'+
      '<div class="kindle-acoes"><button type="button" class="botao-conta-acao principal" data-corte-salvar>Usar esta foto</button>'+
      '<button type="button" class="botao-conta-acao" data-corte-cancelar>Cancelar</button></div></div>'+
      '<p class="conta-erro" role="alert"></p><p class="kc-nota-final" role="status"></p>';
    alvo.prepend(bloco);
    const erro=bloco.querySelector('.conta-erro'), ok=bloco.querySelector('.kc-nota-final');
    const concluir=async v=>{try{await salvarAvatar(v); bloco.querySelector('.avatar-atual img').src=v||BRANCO; ok.textContent='Foto de perfil atualizada.'; erro.textContent='';}
      catch(e){erro.textContent=e.message;}};
    bloco.querySelectorAll('[data-avatar]').forEach(btn=>btn.addEventListener('click',()=>concluir(presetURI(MOTIVOS[+btn.dataset.avatar]))));
    const input=bloco.querySelector('input[type=file]'), corte=bloco.querySelector('.avatar-corte'),
      canvas=bloco.querySelector('canvas'), zoom=bloco.querySelector('.corte-zoom input');
    let img=null,dx=0,dy=0,arrastando=null;
    const desenhar=()=>{
      if(!img)return; const ctx=canvas.getContext('2d'),z=+zoom.value;
      const base=Math.max(280/img.width,280/img.height)*z,w=img.width*base,h=img.height*base;
      dx=Math.min(0,Math.max(280-w,dx)); dy=Math.min(0,Math.max(280-h,dy));
      ctx.clearRect(0,0,280,280); ctx.drawImage(img,dx,dy,w,h);
    };
    input.addEventListener('change',()=>{
      const f=input.files[0]; if(!f)return;
      const url=URL.createObjectURL(f); img=new Image();
      img.onload=()=>{corte.hidden=false; zoom.value=1;
        const base=Math.max(280/img.width,280/img.height);
        dx=(280-img.width*base)/2; dy=(280-img.height*base)/2; desenhar();};
      img.src=url;
    });
    zoom.addEventListener('input',desenhar);
    canvas.addEventListener('pointerdown',e=>{arrastando={x:e.clientX-dx,y:e.clientY-dy}; canvas.setPointerCapture(e.pointerId);});
    canvas.addEventListener('pointermove',e=>{if(arrastando){dx=e.clientX-arrastando.x; dy=e.clientY-arrastando.y; desenhar();}});
    canvas.addEventListener('pointerup',()=>arrastando=null);
    bloco.querySelector('[data-corte-cancelar]').addEventListener('click',()=>{corte.hidden=true; input.value='';});
    bloco.querySelector('[data-corte-salvar]').addEventListener('click',()=>{
      const saida=document.createElement('canvas'); saida.width=saida.height=256;
      saida.getContext('2d').drawImage(canvas,0,0,256,256);
      concluir(saida.toDataURL('image/webp',0.85)).then(()=>{corte.hidden=true;});
    });
  }
  async function pintarComunidade(){
    const alvos=document.querySelectorAll('.comentario-avatar:not([data-avatar-feito]),.clube-avatar:not([data-avatar-feito])');
    if(!alvos.length)return;
    try{
      const r=await fetch(SUPA_URL+'/rest/v1/perfis_publicos?select=nome,avatar&avatar=not.is.null&limit=200',
        {headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY}});
      if(!r.ok)return; const mapa=new Map((await r.json()).filter(p=>p.nome&&p.avatar).map(p=>[p.nome.trim(),p.avatar]));
      alvos.forEach(el=>{
        el.dataset.avatarFeito='1';
        const nome=(el.closest('article,li')?.querySelector('.comentario-nome,.quem')?.textContent||'').trim();
        const foto=mapa.get(nome);
        if(foto)el.innerHTML='<img class="avatar-comunidade" alt="" src="'+foto.replace(/"/g,'&quot;')+'">';
      });
    }catch{}
  }
  const ciclo=()=>{montarBusca(); pintarHeader(); if(typeof sessao!=='undefined'&&sessao&&meuAvatar===null)carregarAvatar(); montarPicker(); pintarComunidade();};
  new MutationObserver(()=>setTimeout(ciclo,120)).observe(document.body,{childList:true,subtree:true});
  ciclo();
})();

/* Ritmo de leitura: gamificacao gentil (autonomia, protecao, sem punicao) */
(function(){
  if(window.__unlibRitmo)return; window.__unlibRitmo=true;
  const CHAVE='unlibrary-ritmo';
  const FRASES=[
    '“A leitura é uma conversa com os homens mais ilustres dos séculos passados.” — Descartes',
    '“Um leitor vive mil vidas antes de morrer.” — George R. R. Martin',
    '“Ler é sonhar pela mão de outrem.” — Fernando Pessoa',
    '“Os livros são espelhos: só se vê neles o que já se tem dentro.” — Carlos Ruiz Zafón',
    '“Quem lê vive mais.” — dito de biblioteca, e a ciência concorda',
    '“Um capítulo por dia e o calhamaço vira companhia.” — da casa',
    '“A pressa é inimiga da última página.” — da casa'
  ];
  const ler=()=>{try{return JSON.parse(localStorage.getItem(CHAVE)||'{}')}catch{return{}}};
  const gravar=v=>{try{localStorage.setItem(CHAVE,JSON.stringify(v))}catch{}};
  const hojeISO=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
  function diasLidos(){try{return new Set(typeof lerDiasLeitura==='function'?lerDiasLeitura():[])}catch{return new Set()}}
  function sequenciaProtegida(){
    const dias=diasLidos(); let seq=0,protecoes=2,usadas=0;
    const d=new Date();
    if(!dias.has(hojeISO()))d.setDate(d.getDate()-1);
    for(let i=0;i<365;i++){
      const iso=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
      if(dias.has(iso)){seq++;}
      else if(seq>0&&usadas<protecoes){usadas++;}
      else break;
      d.setDate(d.getDate()-1);
    }
    return {seq,protecoes:protecoes-usadas,leuHoje:dias.has(hojeISO())};
  }
  function montar(){
    if(location.pathname.replace(/\/+$/,'')!=='/estante')return;
    const conteudo=document.getElementById('conteudo-estante');
    if(!conteudo||document.getElementById('ritmo-leitura'))return;
    const cfg=ler(), meta=cfg.meta||'capitulo', momento=cfg.momento||'noite';
    const s=sequenciaProtegida();
    const frase=FRASES[new Date().getDate()%FRASES.length];
    const sec=document.createElement('section'); sec.id='ritmo-leitura'; sec.className='ritmo-leitura';
    sec.innerHTML=
      '<div class="ritmo-cabeca"><div><p class="sobrelinha">Seu ritmo</p><h2>'+(s.leuHoje?'Hoje já teve leitura.':'Um capítulo mantém o fio.')+'</h2>'+
      '<p>'+(s.seq>1?s.seq+' dias de leitura com proteção: pular um dia não apaga nada, você tem '+s.protecoes+' proteções guardadas.':
        'Sem cobrança e sem perder nada por pular um dia: aqui o ritmo é seu, e ler no Kindle conta igual.')+'</p></div>'+
      '<div class="ritmo-anel" role="img" aria-label="'+(s.leuHoje?'Meta de hoje cumprida':'Meta de hoje em aberto')+'"><strong>'+(s.leuHoje?'✓':s.seq)+'</strong><span>'+(s.leuHoje?'hoje feito':'dias de ritmo')+'</span></div></div>'+
      '<div class="ritmo-escolhas"><div><span class="ritmo-rotulo">Minha meta de cada dia</span><div class="ritmo-opcoes" role="group" aria-label="Meta diária">'+
      [['5min','5 minutos'],['10min','10 minutos'],['20min','20 minutos'],['capitulo','1 capítulo']].map(o=>
        '<button type="button" data-ritmo-meta="'+o[0]+'" aria-pressed="'+(meta===o[0])+'" class="'+(meta===o[0]?'ativo':'')+'">'+o[1]+'</button>').join('')+
      '</div></div><div><span class="ritmo-rotulo">Meu momento de ler</span><div class="ritmo-opcoes" role="group" aria-label="Momento de leitura">'+
      [['manha','De manhã'],['almoco','No almoço'],['noite','À noite']].map(o=>
        '<button type="button" data-ritmo-momento="'+o[0]+'" aria-pressed="'+(momento===o[0])+'" class="'+(momento===o[0]?'ativo':'')+'">'+o[1]+'</button>').join('')+
      '</div></div></div>'+
      '<p class="ritmo-plano">Seu plano: <strong>'+({ '5min':'5 minutos','10min':'10 minutos','20min':'20 minutos','capitulo':'1 capítulo'})[meta]+
      ' '+({manha:'de manhã',almoco:'no almoço',noite:'à noite'})[momento]+'</strong>. Quem escolhe a meta cumpre mais — e mudar de ideia também vale, a qualquer hora.</p>'+
      (s.leuHoje?'<blockquote class="ritmo-recompensa">'+frase+'<span>Recompensa de hoje, por ter lido.</span></blockquote>':'')+
      '<p class="ritmo-lembrete">Quer um lembrete gentil no seu momento de ler? <a href="/conta">Ativar avisos em Minha conta</a> — só se você quiser, e desliga quando quiser.</p>';
    const slot=document.getElementById('ritmo-slot'); if(slot)slot.appendChild(sec); else conteudo.appendChild(sec);
    sec.querySelectorAll('[data-ritmo-meta]').forEach(b=>b.addEventListener('click',()=>{const c=ler();c.meta=b.dataset.ritmoMeta;gravar(c);sec.remove();montar();}));
    sec.querySelectorAll('[data-ritmo-momento]').forEach(b=>b.addEventListener('click',()=>{const c=ler();c.momento=b.dataset.ritmoMomento;gravar(c);sec.remove();montar();}));
  }
  new MutationObserver(()=>setTimeout(montar,150)).observe(document.body,{childList:true,subtree:true});
  montar();
})();

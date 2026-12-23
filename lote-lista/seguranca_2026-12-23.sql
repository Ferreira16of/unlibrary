-- UnLibrary seguranca 2026-12-23: grants minimos + politicas + constraints
begin;

-- 1) Grants: zera anon/authenticated e concede so o que cada politica usa
do $$
declare t text;
begin
  for t in select tablename from pg_tables where schemaname='public'
           union select viewname from pg_views where schemaname='public'
  loop
    execute format('revoke all on public.%I from anon, authenticated', t);
  end loop;
end $$;

grant select on public.livros to anon, authenticated;
grant select on public.popularidade_livros, public.estante_publica_leitor, public.seguir_contagens to anon, authenticated;

grant select on public.avaliacoes, public.comentarios, public.resenhas,
  public.grupos, public.grupo_membros, public.grupo_mensagens,
  public.listas, public.lista_livros, public.pedidos_livro, public.votos_pedidos,
  public.perfis_publicos to anon;
grant select, insert, update, delete on public.avaliacoes, public.resenhas, public.listas,
  public.lista_livros, public.perfis_publicos to authenticated;
grant select, insert, delete on public.comentarios, public.grupo_membros, public.grupo_mensagens,
  public.pedidos_livro, public.votos_pedidos, public.seguir_leitores to authenticated;
grant select on public.grupos to authenticated;
grant select, insert, update, delete on public.autores_seguidos, public.dias_leitura,
  public.estante_usuario, public.leituras_concluidas, public.metas_leitura,
  public.preferencias, public.perfis, public.grifos, public.notas,
  public.progresso_leitura, public.push_assinaturas to authenticated;
grant select, insert on public.envios_kindle to authenticated;
grant insert on public.eventos_livro to anon, authenticated;
grant insert on public.buscas_sem_resultado to anon;
grant select, insert, delete on public.buscas_sem_resultado to authenticated;
grant select, insert, update, delete on public.denuncias to authenticated;
-- clube (retirado da interface): so Anthony le, ninguem escreve pela API
grant select on public.clube_participantes, public.clube_mensagens, public.clube_topicos,
  public.clube_topico_respostas, public.clube_denuncias to authenticated;
-- presenca_leitura: sem grant direto (so RPC security definer)

-- padrao futuro: tabela nova nao nasce com truncate/trigger/references pra anon/authenticated
alter default privileges for role postgres in schema public
  revoke truncate, trigger, references on tables from anon, authenticated;

-- 2) Clube: troca politicas publicas/de participante por leitura so do Anthony
drop policy if exists "clube participantes leitura publica" on public.clube_participantes;
drop policy if exists "clube entrar" on public.clube_participantes;
drop policy if exists "clube sair" on public.clube_participantes;
drop policy if exists "clube participante edita nome" on public.clube_participantes;
drop policy if exists "clube mensagens leitura publica" on public.clube_mensagens;
drop policy if exists "clube mensagem de participante" on public.clube_mensagens;
drop policy if exists "clube mensagem propria apaga" on public.clube_mensagens;
drop policy if exists "clube topicos leitura publica" on public.clube_topicos;
drop policy if exists "clube topico de participante" on public.clube_topicos;
drop policy if exists "clube topico proprio apaga" on public.clube_topicos;
drop policy if exists "clube respostas leitura publica" on public.clube_topico_respostas;
drop policy if exists "clube resposta de participante" on public.clube_topico_respostas;
drop policy if exists "clube resposta propria apaga" on public.clube_topico_respostas;
drop policy if exists "clube denuncia propria le" on public.clube_denuncias;
drop policy if exists "clube denuncia propria cria" on public.clube_denuncias;
drop policy if exists "clube denuncia propria apaga" on public.clube_denuncias;
drop policy if exists "clube arquivado so anthony le" on public.clube_participantes;
create policy "clube arquivado so anthony le" on public.clube_participantes
  for select to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "clube arquivado so anthony le" on public.clube_mensagens;
create policy "clube arquivado so anthony le" on public.clube_mensagens
  for select to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "clube arquivado so anthony le" on public.clube_topicos;
create policy "clube arquivado so anthony le" on public.clube_topicos
  for select to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "clube arquivado so anthony le" on public.clube_topico_respostas;
create policy "clube arquivado so anthony le" on public.clube_topico_respostas
  for select to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "clube arquivado so anthony le" on public.clube_denuncias;
create policy "clube arquivado so anthony le" on public.clube_denuncias
  for select to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

-- 3) Presenca: sem acesso direto, politicas mortas fora (RPC continua)
drop policy if exists "presenca entra" on public.presenca_leitura;
drop policy if exists "presenca renova" on public.presenca_leitura;

-- 4) Conteudo publico so pra livro que existe no catalogo
drop policy if exists "eventos registro" on public.eventos_livro;
drop policy if exists "eventos registro" on public.eventos_livro;
create policy "eventos registro" on public.eventos_livro
  for insert to anon, authenticated
  with check (exists (select 1 from public.livros l where l.slug = eventos_livro.slug));

drop policy if exists "avaliacao propria" on public.avaliacoes;
drop policy if exists "avaliacao propria" on public.avaliacoes;
create policy "avaliacao propria" on public.avaliacoes
  for insert to authenticated
  with check ((auth.uid() = user_id) and exists (select 1 from public.livros l where l.slug = avaliacoes.slug));
drop policy if exists "avaliacao propria update" on public.avaliacoes;
drop policy if exists "avaliacao propria update" on public.avaliacoes;
create policy "avaliacao propria update" on public.avaliacoes
  for update to authenticated
  using (auth.uid() = user_id)
  with check ((auth.uid() = user_id) and exists (select 1 from public.livros l where l.slug = avaliacoes.slug));

drop policy if exists "comentario proprio" on public.comentarios;
drop policy if exists "comentario proprio" on public.comentarios;
create policy "comentario proprio" on public.comentarios
  for insert to authenticated
  with check ((auth.uid() = user_id) and exists (select 1 from public.livros l where l.slug = comentarios.slug));

drop policy if exists "resenha propria cria" on public.resenhas;
drop policy if exists "resenha propria cria" on public.resenhas;
create policy "resenha propria cria" on public.resenhas
  for insert to authenticated
  with check ((auth.uid() = user_id) and exists (select 1 from public.livros l where l.slug = resenhas.slug));
drop policy if exists "resenha propria edita" on public.resenhas;
drop policy if exists "resenha propria edita" on public.resenhas;
create policy "resenha propria edita" on public.resenhas
  for update to authenticated
  using (auth.uid() = user_id)
  with check ((auth.uid() = user_id) and exists (select 1 from public.livros l where l.slug = resenhas.slug));

-- 5) Preferencias: email do aviso tem que ser o da propria conta
drop policy if exists "preferencias proprias" on public.preferencias;
drop policy if exists "preferencias proprias le" on public.preferencias;
create policy "preferencias proprias le" on public.preferencias
  for select to authenticated using (auth.uid() = user_id);
drop policy if exists "preferencias proprias cria" on public.preferencias;
create policy "preferencias proprias cria" on public.preferencias
  for insert to authenticated
  with check ((auth.uid() = user_id)
    and (email is null or lower(email) = lower(coalesce(auth.jwt() ->> 'email', ''))));
drop policy if exists "preferencias proprias edita" on public.preferencias;
create policy "preferencias proprias edita" on public.preferencias
  for update to authenticated
  using (auth.uid() = user_id)
  with check ((auth.uid() = user_id)
    and (email is null or lower(email) = lower(coalesce(auth.jwt() ->> 'email', ''))));
drop policy if exists "preferencias proprias apaga" on public.preferencias;
create policy "preferencias proprias apaga" on public.preferencias
  for delete to authenticated using (auth.uid() = user_id);

-- 6) Moderacao do Anthony no conteudo publico (antes so comentarios/denuncias/buscas)
drop policy if exists "resenha anthony modera" on public.resenhas;
create policy "resenha anthony modera" on public.resenhas
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "grupo mensagem anthony modera" on public.grupo_mensagens;
create policy "grupo mensagem anthony modera" on public.grupo_mensagens
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "grupo membro anthony modera" on public.grupo_membros;
create policy "grupo membro anthony modera" on public.grupo_membros
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "lista anthony modera" on public.listas;
create policy "lista anthony modera" on public.listas
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "pedido anthony modera" on public.pedidos_livro;
create policy "pedido anthony modera" on public.pedidos_livro
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "avaliacao anthony modera" on public.avaliacoes;
create policy "avaliacao anthony modera" on public.avaliacoes
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "perfil publico anthony modera" on public.perfis_publicos;
create policy "perfil publico anthony modera" on public.perfis_publicos
  for delete to authenticated using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

-- 7) Roles public -> authenticated nas tabelas pessoais (anon nao tem uid, mas fica explicito)
alter policy "envios proprios registro" on public.envios_kindle to authenticated;
alter policy "envios proprios leitura" on public.envios_kindle to authenticated;
alter policy "grifos proprios" on public.grifos to authenticated;
alter policy "notas proprias" on public.notas to authenticated;
alter policy "progresso proprio" on public.progresso_leitura to authenticated;

-- 8) Constraints de tamanho/formato onde faltava (anti-abuso de armazenamento/SSRF)
alter table public.grifos drop constraint if exists grifos_trecho_check;
alter table public.grifos add constraint grifos_trecho_check check (char_length(trecho) <= 2000);
alter table public.grifos drop constraint if exists grifos_contexto_check;
alter table public.grifos add constraint grifos_contexto_check check (contexto is null or char_length(contexto) <= 2000);
alter table public.grifos drop constraint if exists grifos_slug_check;
alter table public.grifos add constraint grifos_slug_check check (char_length(slug) between 1 and 200);
alter table public.grifos drop constraint if exists grifos_capitulo_check;
alter table public.grifos add constraint grifos_capitulo_check check (capitulo is null or capitulo between 1 and 999);
alter table public.grifos drop constraint if exists grifos_cor_check;
alter table public.grifos add constraint grifos_cor_check check (char_length(cor) <= 30);
alter table public.notas drop constraint if exists notas_texto_check;
alter table public.notas add constraint notas_texto_check check (char_length(texto) <= 10000);
alter table public.notas drop constraint if exists notas_slug_check;
alter table public.notas add constraint notas_slug_check check (char_length(slug) between 1 and 200);
alter table public.notas drop constraint if exists notas_capitulo_check;
alter table public.notas add constraint notas_capitulo_check check (capitulo is null or capitulo between 1 and 999);
alter table public.perfis drop constraint if exists perfis_nome_check;
alter table public.perfis add constraint perfis_nome_check check (nome is null or char_length(nome) <= 120);
alter table public.perfis drop constraint if exists perfis_kindle_email_check;
alter table public.perfis add constraint perfis_kindle_email_check
  check (kindle_email is null or (char_length(kindle_email) <= 254 and kindle_email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'));
alter table public.preferencias drop constraint if exists preferencias_email_check;
alter table public.preferencias add constraint preferencias_email_check
  check (email is null or (char_length(email) <= 254 and email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'));
alter table public.push_assinaturas drop constraint if exists push_endpoint_check;
alter table public.push_assinaturas add constraint push_endpoint_check check (
  char_length(endpoint) <= 1000 and (
    endpoint like 'https://fcm.googleapis.com/%'
    or endpoint like 'https://updates.push.services.mozilla.com/%'
    or endpoint like 'https://web.push.apple.com/%'
    or endpoint ~ '^https://[a-z0-9-]+\.notify\.windows\.com/'
    or endpoint ~ '^https://[a-z0-9-]+\.wns\.windows\.com/'
  ));
alter table public.push_assinaturas drop constraint if exists push_chaves_check;
alter table public.push_assinaturas add constraint push_chaves_check
  check (char_length(p256dh) <= 200 and char_length(auth) <= 100);
alter table public.push_assinaturas drop constraint if exists push_user_agent_check;
alter table public.push_assinaturas add constraint push_user_agent_check
  check (user_agent is null or char_length(user_agent) <= 500);
alter table public.envios_kindle drop constraint if exists envios_slug_check;
alter table public.envios_kindle add constraint envios_slug_check check (char_length(slug) between 1 and 200);
alter table public.envios_kindle drop constraint if exists envios_titulo_check;
alter table public.envios_kindle add constraint envios_titulo_check check (titulo is null or char_length(titulo) <= 300);
alter table public.progresso_leitura drop constraint if exists progresso_slug_check;
alter table public.progresso_leitura add constraint progresso_slug_check check (char_length(slug) between 1 and 200);
alter table public.progresso_leitura drop constraint if exists progresso_capitulo_check;
alter table public.progresso_leitura add constraint progresso_capitulo_check
  check ((capitulo is null or capitulo between 0 and 9999) and (total_capitulos is null or total_capitulos between 0 and 9999));
alter table public.estante_usuario drop constraint if exists estante_slug_check;
alter table public.estante_usuario add constraint estante_slug_check check (char_length(slug) between 1 and 200);
alter table public.leituras_concluidas drop constraint if exists concluidas_slug_check;
alter table public.leituras_concluidas add constraint concluidas_slug_check check (char_length(slug) between 1 and 200);
alter table public.resenhas drop constraint if exists resenhas_nome_check;
alter table public.resenhas add constraint resenhas_nome_check check (nome is null or char_length(nome) <= 80);
alter table public.resenhas drop constraint if exists resenhas_slug_check;
alter table public.resenhas add constraint resenhas_slug_check check (char_length(slug) between 1 and 200);
alter table public.pedidos_livro drop constraint if exists pedidos_titulo_norm_check;
alter table public.pedidos_livro add constraint pedidos_titulo_norm_check
  check (titulo_norm is null or char_length(titulo_norm) <= 200);

-- 9) Funcoes: numeros so autenticado (e dentro, so Anthony); trigger/event nao sao RPC
revoke execute on function public.numeros_unlibrary(timestamptz, timestamptz) from anon, public;
grant execute on function public.numeros_unlibrary(timestamptz, timestamptz) to authenticated;
revoke execute on function public.presenca_tocar() from anon, authenticated, public;
revoke execute on function public.rls_auto_enable() from anon, authenticated, public;

commit;

-- UnLibrary — painel admin único (2026-12-23)
-- Trava no banco: painel_admin() só responde pro email do Anthony no JWT.
-- Audiência e erros são AGREGADOS: nenhuma linha identifica pessoa,
-- nenhum IP é guardado (a geo vem dos headers da Vercel e o IP é descartado).

create table if not exists public.audiencia_diaria (
  dia date not null default (now() at time zone 'America/Sao_Paulo')::date,
  rota text not null,
  dispositivo text not null,
  navegador text not null,
  sistema text not null,
  pais text not null default '—',
  regiao text not null default '—',
  cidade text not null default '—',
  visitas bigint not null default 0,
  primary key (dia, rota, dispositivo, navegador, sistema, pais, regiao, cidade)
);
alter table public.audiencia_diaria enable row level security;
-- sem policy pública: só a RPC security definer escreve e o painel lê.

create table if not exists public.erros_site (
  dia date not null default (now() at time zone 'America/Sao_Paulo')::date,
  tipo text not null,
  mensagem text not null,
  rota text not null,
  navegador text not null,
  ocorrencias bigint not null default 0,
  ultima_vez timestamptz not null default now(),
  primary key (dia, tipo, mensagem, rota, navegador)
);
alter table public.erros_site enable row level security;

create or replace function public.registrar_audiencia(
  p_rota text, p_dispositivo text, p_navegador text, p_sistema text,
  p_pais text, p_regiao text, p_cidade text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_rota not in ('inicio','acervo','livro','ler','estante','conta','colecoes','colecao',
                    'autor','paises','sobre','listas','lista','pedidos','leitor','grupos','grupo','outra')
     or p_dispositivo not in ('celular','tablet','computador','outro')
     or p_navegador not in ('Chrome','Safari','Firefox','Edge','Samsung Internet','Opera','Outro')
     or p_sistema not in ('Android','iOS','Windows','macOS','Linux','ChromeOS','Outro') then
    return;
  end if;
  insert into public.audiencia_diaria (rota, dispositivo, navegador, sistema, pais, regiao, cidade, visitas)
  values (p_rota, p_dispositivo, p_navegador, p_sistema,
          coalesce(nullif(left(btrim(p_pais), 60), ''), '—'),
          coalesce(nullif(left(btrim(p_regiao), 60), ''), '—'),
          coalesce(nullif(left(btrim(p_cidade), 80), ''), '—'), 1)
  on conflict (dia, rota, dispositivo, navegador, sistema, pais, regiao, cidade)
  do update set visitas = audiencia_diaria.visitas + 1;
end $$;
revoke all on function public.registrar_audiencia(text,text,text,text,text,text,text) from public;
grant execute on function public.registrar_audiencia(text,text,text,text,text,text,text) to anon, authenticated;

create or replace function public.registrar_erro(
  p_tipo text, p_mensagem text, p_rota text, p_navegador text)
returns void language plpgsql security definer set search_path = public as $$
declare msg text;
begin
  if p_tipo not in ('javascript','promessa','recurso') then return; end if;
  -- mensagem normalizada: sem email, sem URL, sem números longos (ids/tokens)
  msg := left(regexp_replace(regexp_replace(regexp_replace(coalesce(p_mensagem,''),
    '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+', '[email]', 'g'),
    'https?://\S+', '[url]', 'g'),
    '[0-9a-f]{16,}', '[id]', 'gi'), 180);
  msg := btrim(regexp_replace(msg, '\s+', ' ', 'g'));
  if length(msg) < 4 then return; end if;
  insert into public.erros_site (tipo, mensagem, rota, navegador, ocorrencias, ultima_vez)
  values (p_tipo, msg,
          case when p_rota in ('inicio','acervo','livro','ler','estante','conta','colecoes','colecao',
                    'autor','paises','sobre','listas','lista','pedidos','leitor','grupos','grupo')
               then p_rota else 'outra' end,
          case when p_navegador in ('Chrome','Safari','Firefox','Edge','Samsung Internet','Opera')
               then p_navegador else 'Outro' end, 1, now())
  on conflict (dia, tipo, mensagem, rota, navegador)
  do update set ocorrencias = erros_site.ocorrencias + 1, ultima_vez = now();
end $$;
revoke all on function public.registrar_erro(text,text,text,text) from public;
grant execute on function public.registrar_erro(text,text,text,text) to anon, authenticated;

-- moderação: Anthony apaga resenha e mensagem de grupo alheias (aditivo)
drop policy if exists "resenha anthony modera" on public.resenhas;
create policy "resenha anthony modera" on public.resenhas for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
drop policy if exists "grupo mensagem anthony modera" on public.grupo_mensagens;
create policy "grupo mensagem anthony modera" on public.grupo_mensagens for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');
create or replace function public.painel_admin(
  desde timestamptz default null, ate timestamptz default null)
returns jsonb language plpgsql security definer set search_path = public as $$
declare resultado jsonb;
begin
  if coalesce(auth.jwt() ->> 'email', '') <> 'thony.ferreira.az@gmail.com' then
    raise exception 'sem acesso: o painel da UnLibrary é só do Anthony' using errcode = '42501';
  end if;

  with
  ev as (select slug, tipo, created_at from public.eventos_livro
         where (desde is null or created_at >= desde) and (ate is null or created_at < ate)),
  env as (select slug, titulo, status, criado_em from public.envios_kindle
          where (desde is null or criado_em >= desde) and (ate is null or criado_em < ate)),
  av as (select slug, estrelas, created_at from public.avaliacoes
         where (desde is null or created_at >= desde) and (ate is null or created_at < ate)),
  co as (select id, slug, nome, texto, created_at from public.comentarios
         where (desde is null or created_at >= desde) and (ate is null or created_at < ate)),
  gu as (select slug, guardado_em from public.estante_usuario
         where (desde is null or guardado_em >= desde) and (ate is null or guardado_em < ate)),
  bu as (select termo, criado_em from public.buscas_sem_resultado
         where (desde is null or criado_em >= desde) and (ate is null or criado_em < ate)),
  aud as (select * from public.audiencia_diaria
          where (desde is null or dia >= (desde at time zone 'America/Sao_Paulo')::date)
            and (ate is null or dia < (ate at time zone 'America/Sao_Paulo')::date)),
  por_livro as (
    select l.slug, l.titulo, l.autor, l.genero,
      (select count(*) from ev where ev.slug = l.slug and ev.tipo = 'abertura') aberturas,
      (select count(*) from ev where ev.slug = l.slug and ev.tipo = 'download_epub') downloads_epub,
      (select count(*) from ev where ev.slug = l.slug and ev.tipo = 'download_pdf') downloads_pdf,
      (select count(*) from env where env.slug = l.slug and env.status = 'enviado') envios_kindle,
      (select count(*) from public.estante_usuario g where g.slug = l.slug) guardados,
      (select count(*) from av where av.slug = l.slug) avaliacoes,
      (select round(avg(av.estrelas),1) from av where av.slug = l.slug) avaliacao_media,
      (select count(*) from co where co.slug = l.slug) comentarios
    from public.livros l)
  select jsonb_build_object(
    'desde', desde, 'ate', ate, 'gerado_em', now(),
    'totais', jsonb_build_object(
      'contas', (select count(*) from auth.users),
      'contas_confirmadas', (select count(*) from auth.users where email_confirmed_at is not null),
      'contas_periodo', (select count(*) from auth.users
        where (desde is null or created_at >= desde) and (ate is null or created_at < ate)),
      'contas_7d', (select count(*) from auth.users where created_at >= now() - interval '7 days'),
      'entraram_7d', (select count(*) from auth.users where last_sign_in_at >= now() - interval '7 days'),
      'com_kindle', (select count(*) from public.perfis where kindle_email is not null and kindle_email <> ''),
      'push', (select count(*) from public.push_assinaturas),
      'livros', (select count(*) from public.livros),
      'autores', (select count(distinct autor) from public.livros),
      'generos', (select count(distinct genero) from public.livros),
      'destaques', (select count(*) from public.livros where destaque),
      'aberturas', (select count(*) from ev where tipo = 'abertura'),
      'downloads_epub', (select count(*) from ev where tipo = 'download_epub'),
      'downloads_pdf', (select count(*) from ev where tipo = 'download_pdf'),
      'envios_kindle', (select count(*) from env where status = 'enviado'),
      'envios_falhou', (select count(*) from env where status <> 'enviado'),
      'guardados_periodo', (select count(*) from gu),
      'guardados_atuais', (select count(*) from public.estante_usuario),
      'lendo_agora', (select count(*) from public.presenca_leitura where visto_em >= now() - interval '90 seconds'),
      'leituras_concluidas', (select count(*) from public.leituras_concluidas),
      'progressos', (select count(*) from public.progresso_leitura),
      'grifos', (select count(*) from public.grifos),
      'notas', (select count(*) from public.notas),
      'comentarios', (select count(*) from co),
      'comentarios_total', (select count(*) from public.comentarios),
      'avaliacoes', (select count(*) from av),
      'avaliacao_media', (select round(avg(estrelas),1) from av),
      'resenhas', (select count(*) from public.resenhas),
      'listas', (select count(*) from public.listas),
      'listas_publicas', (select count(*) from public.listas where publica),
      'livros_em_listas', (select count(*) from public.lista_livros),
      'grupos', (select count(*) from public.grupos),
      'grupo_membros', (select count(*) from public.grupo_membros),
      'grupo_mensagens', (select count(*) from public.grupo_mensagens),
      'pedidos', (select count(*) from public.pedidos_livro),
      'votos_pedidos', (select count(*) from public.votos_pedidos),
      'buscas_sem_resultado', (select count(*) from bu),
      'denuncias_abertas', (select count(*) from public.denuncias where status = 'aberta'),
      'denuncias_total', (select count(*) from public.denuncias),
      'autores_seguidos', (select count(*) from public.autores_seguidos),
      'leitores_seguidos', (select count(*) from public.seguir_leitores),
      'visitas', (select coalesce(sum(visitas),0) from aud),
      'erros_periodo', (select coalesce(sum(ocorrencias),0) from public.erros_site
        where (desde is null or dia >= (desde at time zone 'America/Sao_Paulo')::date)
          and (ate is null or dia < (ate at time zone 'America/Sao_Paulo')::date))
    ),
    'estrelas', coalesce((select jsonb_agg(jsonb_build_object('estrelas', e, 'qtd',
        (select count(*) from av where av.estrelas = e)) order by e desc)
      from generate_series(1,5) e), '[]'::jsonb),
    'serie_diaria', coalesce((
      select jsonb_agg(jsonb_build_object(
        'dia', d::date,
        'contas', (select count(*) from auth.users u
          where (u.created_at at time zone 'America/Sao_Paulo')::date = d::date),
        'aberturas', (select count(*) from public.eventos_livro x where x.tipo='abertura'
          and (x.created_at at time zone 'America/Sao_Paulo')::date = d::date),
        'downloads', (select count(*) from public.eventos_livro x where x.tipo like 'download%'
          and (x.created_at at time zone 'America/Sao_Paulo')::date = d::date),
        'envios', (select count(*) from public.envios_kindle x where x.status='enviado'
          and (x.criado_em at time zone 'America/Sao_Paulo')::date = d::date),
        'comentarios', (select count(*) from public.comentarios x
          where (x.created_at at time zone 'America/Sao_Paulo')::date = d::date),
        'visitas', (select coalesce(sum(visitas),0) from public.audiencia_diaria x where x.dia = d::date)
      ) order by d)
      from generate_series((now() at time zone 'America/Sao_Paulo')::date - 29,
                           (now() at time zone 'America/Sao_Paulo')::date, interval '1 day') d),
      '[]'::jsonb),
    'serie_semanal', coalesce((
      select jsonb_agg(jsonb_build_object(
        'semana', s::date,
        'contas', (select count(*) from auth.users u
          where (u.created_at at time zone 'America/Sao_Paulo')::date >= s::date
            and (u.created_at at time zone 'America/Sao_Paulo')::date < s::date + 7),
        'aberturas', (select count(*) from public.eventos_livro x where x.tipo='abertura'
          and (x.created_at at time zone 'America/Sao_Paulo')::date >= s::date
            and (x.created_at at time zone 'America/Sao_Paulo')::date < s::date + 7),
        'envios', (select count(*) from public.envios_kindle x where x.status='enviado'
          and (x.criado_em at time zone 'America/Sao_Paulo')::date >= s::date
            and (x.criado_em at time zone 'America/Sao_Paulo')::date < s::date + 7),
        'visitas', (select coalesce(sum(visitas),0) from public.audiencia_diaria x
          where x.dia >= s::date and x.dia < s::date + 7)
      ) order by s)
      from generate_series(date_trunc('week', (now() at time zone 'America/Sao_Paulo'))::date - 77,
                           date_trunc('week', (now() at time zone 'America/Sao_Paulo'))::date,
                           interval '7 days') s),
      '[]'::jsonb),
    'top_aberturas', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, aberturas qtd from por_livro where aberturas > 0
       order by aberturas desc, titulo limit 10) p), '[]'::jsonb),
    'top_downloads', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, downloads_epub + downloads_pdf qtd,
              downloads_epub epub, downloads_pdf pdf from por_livro
       where downloads_epub + downloads_pdf > 0
       order by downloads_epub + downloads_pdf desc, titulo limit 10) p), '[]'::jsonb),
    'top_kindle', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, envios_kindle qtd from por_livro where envios_kindle > 0
       order by envios_kindle desc, titulo limit 10) p), '[]'::jsonb),
    'top_avaliados', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, avaliacoes qtd, avaliacao_media media from por_livro
       where avaliacoes > 0 order by avaliacao_media desc, avaliacoes desc, titulo limit 10) p), '[]'::jsonb),
    'top_comentados', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, comentarios qtd from por_livro where comentarios > 0
       order by comentarios desc, titulo limit 10) p), '[]'::jsonb),
    'top_guardados', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select slug, titulo, autor, guardados qtd from por_livro where guardados > 0
       order by guardados desc, titulo limit 10) p), '[]'::jsonb),
    'autores_em_alta', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select l.autor nome, count(*) qtd, count(distinct l.slug) livros
       from ev join public.livros l on l.slug = ev.slug
       group by l.autor order by qtd desc, nome limit 10) p), '[]'::jsonb),
    'generos_em_alta', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select l.genero nome, count(*) qtd, count(distinct l.slug) livros
       from ev join public.livros l on l.slug = ev.slug
       group by l.genero order by qtd desc, nome limit 10) p), '[]'::jsonb),
    'catalogo_generos', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select genero nome, count(*) qtd from public.livros
       group by genero order by qtd desc, nome) p), '[]'::jsonb),
    'buscas', coalesce((select jsonb_agg(jsonb_build_object(
        'termo', termo, 'vezes', vezes, 'ultima', ultima) order by vezes desc, ultima desc)
      from (select termo, count(*) vezes, max(criado_em) ultima from bu
            group by termo order by count(*) desc, max(criado_em) desc limit 30) b), '[]'::jsonb),
    'pedidos_top', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select p.titulo, p.autor, p.criado_em, p.livro_slug, p.atendido_em,
              (select count(*) from public.votos_pedidos v where v.pedido_id = p.id) votos
       from public.pedidos_livro p where p.atendido_em is null
       order by votos desc, p.criado_em desc limit 15) p), '[]'::jsonb),
    'pedidos_atendidos', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select p.titulo, p.autor, p.criado_em, p.livro_slug, p.atendido_em,
              (select count(*) from public.votos_pedidos v where v.pedido_id = p.id) votos
       from public.pedidos_livro p where p.atendido_em is not null
       order by p.atendido_em desc limit 15) p), '[]'::jsonb),
    'contas_recentes', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select email, created_at, last_sign_in_at,
              email_confirmed_at is not null confirmado
       from auth.users order by created_at desc limit 30) p), '[]'::jsonb),
    'comentarios_recentes', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select c.id, c.nome, left(c.texto, 280) texto, c.slug,
              coalesce(l.titulo, c.slug) titulo, c.created_at
       from public.comentarios c left join public.livros l on l.slug = c.slug
       order by c.created_at desc limit 15) p), '[]'::jsonb),
    'resenhas_recentes', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select r.id, r.nome, r.titulo, left(r.texto, 280) texto, r.slug,
              coalesce(l.titulo, r.slug) livro, r.criado_em
       from public.resenhas r left join public.livros l on l.slug = r.slug
       order by r.criado_em desc limit 10) p), '[]'::jsonb),
    'listas_recentes', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select li.titulo, li.autor_nome, li.publica, li.criado_em,
              (select count(*) from public.lista_livros x where x.lista_id = li.id) livros
       from public.listas li order by li.criado_em desc limit 10) p), '[]'::jsonb),
    'grupos', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select g.nome, g.genero, g.criado_em,
              (select count(*) from public.grupo_membros m where m.grupo_id = g.id) membros,
              (select count(*) from public.grupo_mensagens m where m.grupo_id = g.id) mensagens
       from public.grupos g order by membros desc, mensagens desc, g.nome) p), '[]'::jsonb),
    'envios_recentes', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select titulo, slug, status, criado_em from public.envios_kindle
       order by criado_em desc limit 15) p), '[]'::jsonb),
    'audiencia', jsonb_build_object(
      'desde', (select min(dia) from public.audiencia_diaria),
      'dispositivo', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select dispositivo nome, sum(visitas) qtd from aud group by 1 order by 2 desc) p), '[]'::jsonb),
      'navegador', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select navegador nome, sum(visitas) qtd from aud group by 1 order by 2 desc) p), '[]'::jsonb),
      'sistema', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select sistema nome, sum(visitas) qtd from aud group by 1 order by 2 desc) p), '[]'::jsonb),
      'pais', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select pais nome, sum(visitas) qtd from aud group by 1 order by 2 desc limit 15) p), '[]'::jsonb),
      'cidade', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select cidade nome, regiao, pais, sum(visitas) qtd from aud
         group by 1,2,3 order by 4 desc limit 15) p), '[]'::jsonb),
      'rota', coalesce((select jsonb_agg(to_jsonb(p)) from
        (select rota nome, sum(visitas) qtd from aud group by 1 order by 2 desc) p), '[]'::jsonb)
    ),
    'erros', coalesce((select jsonb_agg(to_jsonb(p)) from
      (select tipo, mensagem, rota, navegador, sum(ocorrencias) qtd, max(ultima_vez) ultima
       from public.erros_site
       where (desde is null or dia >= (desde at time zone 'America/Sao_Paulo')::date)
         and (ate is null or dia < (ate at time zone 'America/Sao_Paulo')::date)
       group by 1,2,3,4 order by ultima desc limit 20) p), '[]'::jsonb),
    'saude', jsonb_build_object(
      'banco_mb', round(pg_database_size(current_database()) / 1048576.0, 1),
      'postgres', current_setting('server_version'),
      'livros_sem_capa', (select count(*) from public.livros where capa_url is null or capa_url = ''),
      'livros_sem_epub', (select count(*) from public.livros where epub_url is null or epub_url = ''),
      'livros_sem_pdf', (select count(*) from public.livros where pdf_url is null or pdf_url = ''),
      'livros_sem_sinopse', (select count(*) from public.livros where sinopse is null or sinopse = ''),
      'ultimo_evento', (select max(created_at) from public.eventos_livro),
      'ultimo_envio', (select max(criado_em) from public.envios_kindle),
      'ultima_conta', (select max(created_at) from auth.users),
      'ultimo_comentario', (select max(created_at) from public.comentarios)
    ),
    'dados_desde', jsonb_build_object(
      'eventos', (select min(created_at) from public.eventos_livro),
      'envios_kindle', (select min(criado_em) from public.envios_kindle),
      'avaliacoes', (select min(created_at) from public.avaliacoes),
      'comentarios', (select min(created_at) from public.comentarios),
      'buscas_sem_resultado', (select min(criado_em) from public.buscas_sem_resultado),
      'audiencia', (select min(dia) from public.audiencia_diaria),
      'erros', (select min(dia) from public.erros_site),
      'contas', (select min(created_at) from auth.users)
    )
  ) into resultado;
  return resultado;
end $$;
revoke all on function public.painel_admin(timestamptz, timestamptz) from public, anon;
grant execute on function public.painel_admin(timestamptz, timestamptz) to authenticated;

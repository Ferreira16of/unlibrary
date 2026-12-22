-- UnLibrary: moderação (27) e números (28)
-- Trava dura: só thony.ferreira.az@gmail.com lê denúncias/buscas e apaga
-- conteúdo alheio. A trava é a identidade do JWT, no banco (RLS + RPC),
-- não botão escondido no site.

create table if not exists public.denuncias (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  tipo text not null check (tipo in ('comentario','resenha','clube')),
  alvo_id text not null check (char_length(alvo_id) between 1 and 80),
  slug text check (slug is null or char_length(slug) between 1 and 120),
  motivo text not null check (char_length(btrim(motivo)) between 3 and 500),
  status text not null default 'aberta'
    check (status in ('aberta','mantida','conteudo_apagado','resolvida')),
  criado_em timestamptz not null default now(),
  resolvido_em timestamptz
);
create index if not exists denuncias_status_criado_idx
  on public.denuncias (status, criado_em desc);
create index if not exists denuncias_alvo_idx
  on public.denuncias (tipo, alvo_id);

alter table public.denuncias enable row level security;

drop policy if exists "denuncia propria cria" on public.denuncias;
create policy "denuncia propria cria" on public.denuncias
  for insert to authenticated
  with check (auth.uid() = user_id and status = 'aberta' and resolvido_em is null);

drop policy if exists "denuncias so anthony le" on public.denuncias;
create policy "denuncias so anthony le" on public.denuncias
  for select to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

drop policy if exists "denuncias so anthony atualiza" on public.denuncias;
create policy "denuncias so anthony atualiza" on public.denuncias
  for update to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com')
  with check ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

drop policy if exists "denuncias so anthony apaga" on public.denuncias;
create policy "denuncias so anthony apaga" on public.denuncias
  for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

-- Apagar comentário alheio na moderação: só o Anthony.
-- (A policy de apagar o próprio comentário continua como estava.)
drop policy if exists "comentario anthony modera" on public.comentarios;
create policy "comentario anthony modera" on public.comentarios
  for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

create table if not exists public.buscas_sem_resultado (
  id uuid primary key default gen_random_uuid(),
  termo text not null check (char_length(btrim(termo)) between 2 and 80),
  criado_em timestamptz not null default now()
);
create index if not exists buscas_sem_resultado_criado_idx
  on public.buscas_sem_resultado (criado_em desc);

alter table public.buscas_sem_resultado enable row level security;

drop policy if exists "busca sem resultado registra" on public.buscas_sem_resultado;
create policy "busca sem resultado registra" on public.buscas_sem_resultado
  for insert to anon, authenticated
  with check (char_length(btrim(termo)) between 2 and 80 and termo = btrim(termo));

drop policy if exists "buscas so anthony le" on public.buscas_sem_resultado;
create policy "buscas so anthony le" on public.buscas_sem_resultado
  for select to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

drop policy if exists "buscas so anthony apaga" on public.buscas_sem_resultado;
create policy "buscas so anthony apaga" on public.buscas_sem_resultado
  for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'thony.ferreira.az@gmail.com');

-- Números reais, agregados no banco. Quem não é o Anthony recebe recusa,
-- sem nenhum número. Período opcional: [desde, ate).
create or replace function public.numeros_unlibrary(desde timestamptz default null, ate timestamptz default null)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  resultado jsonb;
begin
  if coalesce(auth.jwt() ->> 'email', '') <> 'thony.ferreira.az@gmail.com' then
    raise exception 'sem acesso: os números da UnLibrary são só do Anthony'
      using errcode = '42501';
  end if;

  with ev as (
    select slug, tipo, created_at from public.eventos_livro
    where (desde is null or created_at >= desde)
      and (ate is null or created_at < ate)
  ),
  env as (
    select slug, status, criado_em from public.envios_kindle
    where (desde is null or criado_em >= desde)
      and (ate is null or criado_em < ate)
  ),
  av as (
    select slug, estrelas, created_at from public.avaliacoes
    where (desde is null or created_at >= desde)
      and (ate is null or created_at < ate)
  ),
  co as (
    select slug, created_at from public.comentarios
    where (desde is null or created_at >= desde)
      and (ate is null or created_at < ate)
  ),
  gu as (
    select slug, guardado_em from public.estante_usuario
    where (desde is null or guardado_em >= desde)
      and (ate is null or guardado_em < ate)
  ),
  bu as (
    select termo, criado_em from public.buscas_sem_resultado
    where (desde is null or criado_em >= desde)
      and (ate is null or criado_em < ate)
  ),
  slugs as (
    select slug from ev union select slug from env union select slug from av
    union select slug from co union select slug from gu
  ),
  por_livro as (
    select s.slug,
      coalesce(l.titulo, s.slug) as titulo,
      (select count(*) from ev where ev.slug = s.slug and ev.tipo = 'abertura') as aberturas,
      (select count(*) from ev where ev.slug = s.slug and ev.tipo = 'download_epub') as downloads_epub,
      (select count(*) from ev where ev.slug = s.slug and ev.tipo = 'download_pdf') as downloads_pdf,
      (select count(*) from ev where ev.slug = s.slug and ev.tipo = 'kindle') as kindle,
      (select count(*) from env where env.slug = s.slug and env.status = 'enviado') as envios_kindle,
      (select count(*) from ev where ev.slug = s.slug and ev.tipo = 'estante') as guardados_eventos,
      (select count(*) from public.estante_usuario g where g.slug = s.slug) as guardados_atuais,
      (select count(*) from av where av.slug = s.slug) as avaliacoes,
      (select round(avg(av.estrelas), 1) from av where av.slug = s.slug) as avaliacao_media,
      (select count(*) from co where co.slug = s.slug) as comentarios
    from slugs s
    left join public.livros l on l.slug = s.slug
  )
  select jsonb_build_object(
    'desde', desde,
    'ate', ate,
    'gerado_em', now(),
    'totais', jsonb_build_object(
      'aberturas', (select count(*) from ev where tipo = 'abertura'),
      'downloads_epub', (select count(*) from ev where tipo = 'download_epub'),
      'downloads_pdf', (select count(*) from ev where tipo = 'download_pdf'),
      'kindle', (select count(*) from ev where tipo = 'kindle'),
      'envios_kindle', (select count(*) from env where status = 'enviado'),
      'envios_falhou', (select count(*) from env where status <> 'enviado'),
      'guardados_eventos', (select count(*) from ev where tipo = 'estante'),
      'guardados_no_periodo', (select count(*) from gu),
      'guardados_atuais', (select count(*) from public.estante_usuario),
      'avaliacoes', (select count(*) from av),
      'avaliacao_media', (select round(avg(estrelas), 1) from av),
      'comentarios', (select count(*) from co),
      'buscas_sem_resultado', (select count(*) from bu),
      'denuncias_abertas', (select count(*) from public.denuncias where status = 'aberta'),
      'livros_no_acervo', (select count(*) from public.livros),
      'contas', (select count(*) from auth.users)
    ),
    'por_livro', coalesce((
      select jsonb_agg(to_jsonb(p) order by
        (p.aberturas + p.downloads_epub + p.downloads_pdf + p.kindle + p.envios_kindle
         + p.guardados_eventos + p.avaliacoes + p.comentarios) desc, p.titulo)
      from por_livro p), '[]'::jsonb),
    'buscas', coalesce((
      select jsonb_agg(jsonb_build_object('termo', termo, 'vezes', vezes, 'ultima', ultima)
                       order by vezes desc, ultima desc)
      from (select termo, count(*) as vezes, max(criado_em) as ultima
            from bu group by termo order by count(*) desc, max(criado_em) desc limit 50) b),
      '[]'::jsonb),
    'dados_desde', jsonb_build_object(
      'eventos', (select min(created_at) from public.eventos_livro),
      'envios_kindle', (select min(criado_em) from public.envios_kindle),
      'avaliacoes', (select min(created_at) from public.avaliacoes),
      'comentarios', (select min(created_at) from public.comentarios),
      'buscas_sem_resultado', (select min(criado_em) from public.buscas_sem_resultado),
      'denuncias', (select min(criado_em) from public.denuncias)
    )
  ) into resultado;
  return resultado;
end;
$$;

revoke all on function public.numeros_unlibrary(timestamptz, timestamptz) from public;
grant execute on function public.numeros_unlibrary(timestamptz, timestamptz) to anon, authenticated;

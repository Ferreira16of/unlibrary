-- Conta Kindle conectada (kindle-api-ts) — 2026-12-23
-- A credencial da Amazon fica cifrada (AES-256-GCM, chave KINDLE_CRED_KEY
-- fora do banco) e NENHUM papel do cliente le esta tabela: RLS ligada e
-- nenhuma policy para anon/authenticated. So o servidor, com service role,
-- alcanca. Desconectar apaga a linha inteira.

create table if not exists public.kindle_conexoes (
  user_id uuid primary key references auth.users(id) on delete cascade,
  credencial_cifrada text not null check (char_length(credencial_cifrada) between 40 and 20000),
  locale text not null default 'br' check (char_length(locale) <= 12),
  conectado_em timestamptz not null default now(),
  ultima_sync timestamptz,
  ultimo_erro text check (ultimo_erro is null or char_length(ultimo_erro) <= 300)
);
-- Freio das sincronizacoes automaticas tambem quando uma falha:
-- sem isto, conta recem-conectada tentava a cada abertura e a
-- Amazon respondia com protecao (503).
alter table public.kindle_conexoes
  add column if not exists ultima_tentativa timestamptz;
alter table public.kindle_conexoes enable row level security;
revoke all on public.kindle_conexoes from anon, authenticated;

-- Sessao de login em andamento (PKCE): cifrada igual, vida curta, some ao concluir.
create table if not exists public.kindle_sessoes_login (
  user_id uuid primary key references auth.users(id) on delete cascade,
  sessao_cifrada text not null check (char_length(sessao_cifrada) between 40 and 20000),
  locale text not null default 'br' check (char_length(locale) <= 12),
  expira_em timestamptz not null
);
alter table public.kindle_sessoes_login enable row level security;
revoke all on public.kindle_sessoes_login from anon, authenticated;

-- Espelho privado da biblioteca Kindle da pessoa, pra pagina Meu Kindle
-- abrir rapido e pra sincronizacao periodica. Leitura: so a propria pessoa.
-- Escrita: so o servidor (service role ignora RLS).
create table if not exists public.kindle_biblioteca (
  user_id uuid not null references auth.users(id) on delete cascade,
  asin text not null check (char_length(asin) between 1 and 40),
  titulo text not null check (char_length(titulo) <= 500),
  autores text check (autores is null or char_length(autores) <= 500),
  capa_url text check (capa_url is null or char_length(capa_url) <= 1000),
  read_status text not null default 'UNKNOWN' check (read_status in ('READ','UNKNOWN')),
  origin_type text check (origin_type is null or char_length(origin_type) <= 80),
  category text check (category is null or char_length(category) <= 80),
  adquirido_em timestamptz,
  slug_unlibrary text check (slug_unlibrary is null or char_length(slug_unlibrary) <= 200),
  posicao bigint,
  pct_estimado integer check (pct_estimado is null or pct_estimado between 0 and 100),
  atualizado_em timestamptz not null default now(),
  primary key (user_id, asin)
);
alter table public.kindle_biblioteca enable row level security;
revoke all on public.kindle_biblioteca from anon, authenticated;
grant select on public.kindle_biblioteca to authenticated;
drop policy if exists kindle_biblioteca_propria on public.kindle_biblioteca;
create policy kindle_biblioteca_propria on public.kindle_biblioteca
  for select to authenticated using (auth.uid() = user_id);

-- Tipo do ultimo erro (protecao/sessao/guardar/...): a tela usa pra
-- mostrar um aviso so, com o motivo real, e oferecer reconectar
-- quando a sessao guardada foi recusada. 2026-12-24.
alter table public.kindle_conexoes
  add column if not exists ultimo_erro_tipo text
  check (ultimo_erro_tipo is null or char_length(ultimo_erro_tipo) <= 40);

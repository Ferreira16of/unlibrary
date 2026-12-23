alter table public.pedidos_livro add column if not exists livro_slug text;
alter table public.pedidos_livro add column if not exists atendido_em timestamptz;
alter table public.preferencias add column if not exists quer_avisos_pedido boolean not null default true;
create table if not exists public.avisos_pedido (
  id uuid primary key default gen_random_uuid(),
  pedido_id uuid not null references public.pedidos_livro(id) on delete cascade,
  user_id uuid not null,
  livro_slug text not null,
  papel text not null check (papel in ('pediu','votou')),
  email_enviado_em timestamptz,
  push_enviado_em timestamptz,
  visto_site_em timestamptz,
  criado_em timestamptz not null default now(),
  unique (pedido_id, user_id)
);
alter table public.avisos_pedido enable row level security;
drop policy if exists "avisos pedido proprios le" on public.avisos_pedido;
create policy "avisos pedido proprios le" on public.avisos_pedido for select to authenticated using (auth.uid() = user_id);
drop policy if exists "avisos pedido proprios marca visto" on public.avisos_pedido;
create policy "avisos pedido proprios marca visto" on public.avisos_pedido for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
revoke all on public.avisos_pedido from anon, authenticated;
grant select, update on public.avisos_pedido to authenticated;

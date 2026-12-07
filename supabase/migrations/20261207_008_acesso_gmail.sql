-- Acesso aberto a qualquer @gmail.com (decisão do Setor de Compras, 07/12/2026), para não depender
-- de liberação a cada solicitante novo. Entra como solicitante (interact); o acompanhamento é pela
-- aba Equipe. Outros domínios continuam exigindo convite.
create or replace function public.checar_novo_usuario()
returns trigger language plpgsql security definer set search_path = public, auth as $$
declare e text := lower(coalesce(new.email, ''));
begin
  if not (e like '%@institutosaovicente.com.br'
          or e like '%@gmail.com'
          or exists (select 1 from public.convites where email = e)) then
    raise exception 'E-mail sem acesso ao sistema de compras';
  end if;
  return new;
end $$;

-- A tabela convites passa a ser também a lista de pessoas previstas: a aba Equipe marca quem é de
-- fora do instituto e não está nela. Só as donas consultam.
create or replace function public.perfis_fora_da_lista()
returns setof uuid language sql stable security definer set search_path = public as $$
  select p.id from public.perfis p
   where public.nivel_num() >= 4
     and p.email not like '%@institutosaovicente.com.br'
     and not exists (select 1 from public.convites c where c.email = p.email)
$$;

revoke all on function public.perfis_fora_da_lista() from public, anon;
grant execute on function public.perfis_fora_da_lista() to authenticated;

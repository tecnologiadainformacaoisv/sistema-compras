-- Acompanhamento de uso (aba só da TI).
--   uso/{uid}/dias/{data}  tempo ativo, telas e erros de cada pessoa: ela grava o próprio; só a TI lê os dos outros
--   acesso/{código}        aberturas dos links do fornecedor: gravado pelo banco; só a TI lê
-- Atenção: cot_abrir e pc_abrir viraram "embrulhos" que registram a abertura e chamam as funções
-- originais, renomeadas para *_dados. Ao alterar o que o link devolve, altere a função *_dados.

create or replace function public.eh_ti()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.perfis
                  where id = auth.uid() and nivel = 'owner'
                    and email = 'tecnologiadainformacao@institutosaovicente.com.br')
$$;
revoke all on function public.eh_ti() from public, anon;
grant execute on function public.eh_ti() to authenticated;

create or replace function public.pode_acessar(p_path text, p_escrita boolean)
returns boolean language plpgsql stable security definer set search_path = public as $$
declare
  s  text[] := string_to_array(p_path, '/');
  n  int    := public.nivel_num();
  eu text   := auth.uid()::text;
begin
  if n = 0 or eu is null then return false; end if;
  case s[1]
    when 'pedidos' then
      return n >= case when s[2] = eu then 2 else 3 end;
    when 'status' then
      return n >= case when s[2] = eu then 2 else 3 end;
    when 'data' then
      if s[2] = 'suprimentos' then
        if n >= 3 then return true; end if;
        -- [AJUSTE] solicitante lê e grava a situação (andamento) só do próprio pedido.
        return n >= 2 and s[3] = 'andamento' and array_length(s, 1) = 4
               and exists (select 1 from public.docs d where d.path = 'pedidos/' || eu || '/lista/' || s[4]);
      end if;
      return false;
    when 'config' then
      return n >= case when p_escrita then 4 else 1 end;
    when 'pessoas' then
      return n >= case when s[2] = eu and array_length(s, 1) = 2 then 2 else 3 end;
    when 'uso' then
      if s[2] = eu and s[3] = 'dias' and array_length(s, 1) = 4 then return n >= 2; end if;
      return not p_escrita and public.eh_ti();
    when 'acesso' then
      return not p_escrita and public.eh_ti();
    else
      return false;
  end case;
end $$;

create or replace function public.registrar_abertura(p_token text, p_tipo text)
returns void language plpgsql security definer set search_path = public as $$
declare ag text := to_char(now() at time zone 'utc', 'YYYY-MM-DD"T"HH24:MI:SS"Z"');
begin
  insert into public.docs (path, dados, atualizado_por)
  values ('acesso/' || p_token, jsonb_build_object('tipo', p_tipo, 'aberturas', 1, 'primeira', ag, 'ultima', ag), null)
  on conflict (path) do update
     set dados = docs.dados || jsonb_build_object('aberturas', coalesce((docs.dados->>'aberturas')::int, 0) + 1, 'ultima', ag),
         atualizado_em = now();
end $$;
revoke all on function public.registrar_abertura(text, text) from public, anon, authenticated;

alter function public.cot_abrir(text) rename to cot_abrir_dados;
alter function public.pc_abrir(text) rename to pc_abrir_dados;
revoke all on function public.cot_abrir_dados(text), public.pc_abrir_dados(text) from public, anon, authenticated;

-- o registro nunca pode impedir o fornecedor de abrir o link
create function public.cot_abrir(p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r jsonb := public.cot_abrir_dados(p_token);
begin
  begin perform public.registrar_abertura(p_token, 'cotacao'); exception when others then null; end;
  return r;
end $$;

create function public.pc_abrir(p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r jsonb := public.pc_abrir_dados(p_token);
begin
  begin perform public.registrar_abertura(p_token, 'pedido'); exception when others then null; end;
  return r;
end $$;

revoke all on function public.cot_abrir(text), public.pc_abrir(text) from public;
grant execute on function public.cot_abrir(text), public.pc_abrir(text) to anon, authenticated;

-- o que a tela não consegue ler direto: contas, logins, previstos que nunca entraram e tamanho do banco
create or replace function public.ti_resumo()
returns jsonb language plpgsql stable security definer set search_path = public, auth as $$
begin
  if not public.eh_ti() then return null; end if;
  return jsonb_build_object(
    'contas', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'nome', p.nome, 'email', p.email, 'nivel', p.nivel,
                 'criado', p.criado_em, 'login', u.last_sign_in_at) order by p.nome), '[]'::jsonb)
                 from public.perfis p left join auth.users u on u.id = p.id),
    'previstos', (select coalesce(jsonb_agg(c.email order by c.email), '[]'::jsonb) from public.convites c
                   where not exists (select 1 from public.perfis p where p.email = c.email)),
    'bancoBytes', pg_database_size(current_database()),
    'docs', (select count(*) from public.docs));
end $$;
revoke all on function public.ti_resumo() from public, anon;
grant execute on function public.ti_resumo() to authenticated;

-- General chat: one room every signed-in user can read and post in.
-- Run after admin-rls.sql (uses public.is_admin()).

create table public.chat_messages (
  id         bigint generated always as identity primary key,
  user_id    uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  body       text not null check (char_length(btrim(body)) between 1 and 500),
  created_at timestamptz not null default now()
);

create index chat_messages_created_at_idx on public.chat_messages (created_at desc);
create index chat_messages_user_idx on public.chat_messages (user_id);

alter table public.chat_messages enable row level security;

create policy "Logged-in users can read chat"
  on public.chat_messages for select
  to authenticated
  using (true);

create policy "Users can post as themselves"
  on public.chat_messages for insert
  to authenticated
  with check ((select auth.uid()) = user_id);

create policy "Users can delete their own messages"
  on public.chat_messages for delete
  to authenticated
  using ((select auth.uid()) = user_id);

create policy "Admins can delete any message"
  on public.chat_messages for delete
  to authenticated
  using ((select public.is_admin()));

-- Messages can't be edited
revoke update on public.chat_messages from authenticated;

-- Slow down spam: at most one message per second per user
create function public.chat_rate_limit()
returns trigger
language plpgsql
security definer set search_path = ''
as $$
begin
  if exists (
    select 1 from public.chat_messages
    where user_id = new.user_id
      and created_at > now() - interval '1 second'
  ) then
    raise exception 'You are sending messages too fast';
  end if;
  return new;
end;
$$;

create trigger chat_rate_limit
  before insert on public.chat_messages
  for each row execute function public.chat_rate_limit();

-- profiles RLS only shows members their own row, so the chat needs a
-- way to show other people's usernames. This view runs as its owner
-- (skipping profiles RLS) but exposes only id, username and the message,
-- and only to signed-in users.
create view public.chat_feed as
  select m.id, m.user_id, p.username, m.body, m.created_at
  from public.chat_messages m
  join public.profiles p on p.id = m.user_id
  where (select auth.uid()) is not null;

revoke all on public.chat_feed from anon, public;
grant select on public.chat_feed to authenticated;
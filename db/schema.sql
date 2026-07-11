create extension if not exists pgcrypto;

do $$ begin
  create type approval_status as enum ('pending', 'approved', 'rejected');
exception when duplicate_object then null; end $$;

do $$ begin
  create type trade_mode as enum ('paper', 'live');
exception when duplicate_object then null; end $$;

create table if not exists signals (
  id uuid primary key default gen_random_uuid(),
  symbol text not null,
  direction text not null check (direction in ('buy', 'sell', 'hold')),
  confidence numeric(5,2) not null check (confidence between 0 and 100),
  ai_sources jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists approvals (
  id uuid primary key default gen_random_uuid(),
  signal_id uuid not null references signals(id) on delete restrict,
  status approval_status not null default 'pending',
  decided_at timestamptz,
  constraint approval_decision_time check ((status = 'pending' and decided_at is null) or (status <> 'pending' and decided_at is not null))
);

create table if not exists trades (
  id uuid primary key default gen_random_uuid(),
  approval_id uuid not null references approvals(id) on delete restrict,
  symbol text not null,
  side text not null check (side in ('buy', 'sell')),
  amount numeric not null check (amount > 0),
  price numeric not null check (price > 0),
  mode trade_mode not null,
  executed_at timestamptz not null default now()
);

create table if not exists performance (
  id uuid primary key default gen_random_uuid(),
  period text not null,
  total_trades integer not null default 0 check (total_trades >= 0),
  win_rate numeric(6,3) not null default 0 check (win_rate between 0 and 100),
  pnl numeric not null default 0,
  average_return numeric not null default 0,
  max_drawdown numeric not null default 0 check (max_drawdown >= 0),
  strategy_return numeric not null default 0,
  benchmark_return numeric not null default 0,
  excess_return numeric not null default 0,
  calculated_at timestamptz not null default now()
);

create index if not exists approvals_signal_id_idx on approvals(signal_id);
create index if not exists trades_approval_id_idx on trades(approval_id);

-- Safe to run when upgrading an existing Phase 0 database.
alter table performance add column if not exists average_return numeric not null default 0;
alter table performance add column if not exists max_drawdown numeric not null default 0 check (max_drawdown >= 0);
alter table performance add column if not exists strategy_return numeric not null default 0;
alter table performance add column if not exists benchmark_return numeric not null default 0;
alter table performance add column if not exists excess_return numeric not null default 0;

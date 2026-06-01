-- ═══════════════════════════════════════════════════════════════
-- ZIMA SUPABASE SCHEMA
-- ═══════════════════════════════════════════════════════════════
-- Run this entire file in your Supabase SQL Editor
-- (Dashboard → SQL Editor → New Query → paste → Run)
-- ═══════════════════════════════════════════════════════════════

-- ───────────────────────────────────────────────────────────────
-- USERS TABLE
-- Stores every Hopamine member profile
-- ───────────────────────────────────────────────────────────────

create table if not exists users (
  user_id text primary key,                  -- Discord user ID
  discord_username text,
  display_name text,                          -- Discord display name at join
  
  -- Profile data (filled during get-role flow)
  name text,
  age text,
  location text,                              -- raw input, e.g. "Montreal, QC"
  city text,                                  -- parsed
  country text,                               -- parsed
  skills text,
  background text,
  mission text,
  looking_for text,
  
  -- Role selections (arrays for multi-select)
  skill_roles jsonb default '[]'::jsonb,
  mission_roles jsonb default '[]'::jsonb,
  
  -- Onboarding state machine
  onboarding_stage text default 'arrived',
  -- values: arrived | manifesto_read | rules_read | profile_complete | complete | backfilled
  
  -- Timestamps for each stage
  joined_at timestamptz default now(),
  manifesto_read_at timestamptz,
  rules_read_at timestamptz,
  profile_completed_at timestamptz,
  onboarding_completed_at timestamptz,
  
  -- Match tracking
  match_count int default 0,
  matched_with jsonb default '[]'::jsonb,
  
  -- Maintenance
  is_existing_member boolean default false,   -- true for the 500 backfilled members
  updated_at timestamptz default now()
);

-- Indexes for fast lookups
create index if not exists idx_users_stage on users(onboarding_stage);
create index if not exists idx_users_location on users(city, country);
create index if not exists idx_users_skill_roles on users using gin(skill_roles);
create index if not exists idx_users_mission_roles on users using gin(mission_roles);
create index if not exists idx_users_joined on users(joined_at desc);

-- ───────────────────────────────────────────────────────────────
-- MATCHES TABLE
-- Logs every match Zima suggests, for analytics
-- ───────────────────────────────────────────────────────────────

create table if not exists matches (
  id bigserial primary key,
  user_a text references users(user_id) on delete cascade,
  user_b text references users(user_id) on delete cascade,
  score float,
  skill_score float,
  mission_score float,
  location_score float,
  created_at timestamptz default now(),
  reciprocated boolean default false,
  contact_made boolean default false
);

create index if not exists idx_matches_user_a on matches(user_a);
create index if not exists idx_matches_score on matches(score desc);

-- ───────────────────────────────────────────────────────────────
-- ROLE_MAP TABLE
-- Maps Discord role IDs to human-readable labels
-- Lets you change roles without redeploying code
-- ───────────────────────────────────────────────────────────────

create table if not exists role_map (
  role_id text primary key,
  role_type text,                             -- 'skill' | 'mission' | 'progression'
  label text,
  emoji text,
  description text,
  display_order int default 0
);

-- ───────────────────────────────────────────────────────────────
-- EVENT_LOG TABLE
-- Tracks all bot activity for debugging and analytics
-- ───────────────────────────────────────────────────────────────

create table if not exists event_log (
  id bigserial primary key,
  event_type text,                            -- 'join' | 'manifesto_read' | 'profile_complete' | 'match_call' | 'error'
  user_id text,
  metadata jsonb,
  created_at timestamptz default now()
);

create index if not exists idx_event_log_type on event_log(event_type);
create index if not exists idx_event_log_created on event_log(created_at desc);

-- ───────────────────────────────────────────────────────────────
-- UPDATED_AT TRIGGER
-- Auto-updates the updated_at column whenever a row changes
-- ───────────────────────────────────────────────────────────────

create or replace function update_updated_at_column()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

drop trigger if exists update_users_updated_at on users;
create trigger update_users_updated_at
  before update on users
  for each row
  execute function update_updated_at_column();

-- ═══════════════════════════════════════════════════════════════
-- DONE
-- ═══════════════════════════════════════════════════════════════
-- Your database is ready. Connection details to add to .env:
--
--   SUPABASE_URL=https://YOUR-PROJECT.supabase.co
--   SUPABASE_KEY=YOUR-SERVICE-ROLE-KEY (Settings → API → service_role)
-- ═══════════════════════════════════════════════════════════════

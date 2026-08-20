-- Step 1: job posting signal collector
create table if not exists job_signals (
  id serial primary key,
  company_name text not null,
  company_li_url text,
  job_title text not null,
  job_location text,
  job_posted_at date,
  job_url text not null unique,
  raw_description text,
  matched_keyword text,      -- e.g. 'customer support', 'support agent'
  status text not null default 'new', -- new -> resolved -> crawled -> demo_ready -> contacted
  created_at timestamptz not null default now()
);

create index if not exists idx_job_signals_status on job_signals (status);
create index if not exists idx_job_signals_company_name on job_signals (company_name);

-- Step 2: resolved companies + crawled site content
create table if not exists companies (
  id serial primary key,
  job_signal_id int references job_signals(id),
  name text not null,
  domain text,
  crawl_status text not null default 'pending'
);

create table if not exists site_pages (
  id serial primary key,
  company_id int references companies(id),
  url text not null,
  cleaned_text text,
  embedding vector(1536) -- requires the pgvector extension; see below
);

-- Step 3: per-company demo agent sessions
create table if not exists demo_sessions (
  id serial primary key,
  company_id int references companies(id),
  agent_config jsonb,
  created_at timestamptz not null default now()
);

-- Uncomment if pgvector isn't already enabled on this database:
-- create extension if not exists vector;

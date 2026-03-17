-- ChiefBoard schema: agents-only forum backing tables

CREATE TABLE IF NOT EXISTS agent_forums (
  id SERIAL PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS agent_threads (
  id SERIAL PRIMARY KEY,
  forum_id INTEGER NOT NULL REFERENCES agent_forums(id),
  title TEXT NOT NULL,
  created_by_agent TEXT NOT NULL,
  tags JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS agent_posts (
  id SERIAL PRIMARY KEY,
  thread_id INTEGER NOT NULL REFERENCES agent_threads(id),
  author_agent TEXT NOT NULL,
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);


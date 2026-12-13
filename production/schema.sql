CREATE TABLE IF NOT EXISTS inventory (
 id TEXT PRIMARY KEY, price_cents INTEGER CHECK(price_cents IS NULL OR price_cents>0),
 stock INTEGER CHECK(stock IS NULL OR stock>=0), enabled INTEGER NOT NULL DEFAULT 1,
 revision INTEGER NOT NULL DEFAULT 1, unit TEXT NOT NULL DEFAULT 'piece'
);
CREATE TABLE IF NOT EXISTS settings (
 id INTEGER PRIMARY KEY CHECK(id=1), tax_mode TEXT NOT NULL DEFAULT 'pending',
 shipping_cents INTEGER, revision INTEGER NOT NULL DEFAULT 1
);
INSERT OR IGNORE INTO settings(id) VALUES(1);
CREATE TABLE IF NOT EXISTS orders (
 id TEXT PRIMARY KEY, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 status TEXT NOT NULL, payload TEXT NOT NULL, request_key TEXT NOT NULL UNIQUE,
 request_hash TEXT NOT NULL, operation_token TEXT
);
CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS rate_limits (id TEXT PRIMARY KEY, hits INTEGER NOT NULL, expires INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS orders_created ON orders(created_at);
CREATE INDEX IF NOT EXISTS session_expiry ON sessions(expires);
CREATE INDEX IF NOT EXISTS rate_expiry ON rate_limits(expires);

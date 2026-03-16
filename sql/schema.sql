CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  phone_number TEXT UNIQUE,
  role TEXT CHECK (role IN ('ADMIN','STAFF','VIEWER'))
);

CREATE TABLE jewellery_items (
  id SERIAL PRIMARY KEY,
  item_code TEXT UNIQUE,
  jewellery_type TEXT,
  material TEXT,
  purity TEXT,
  design TEXT,
  size TEXT,
  weight DECIMAL(6,2),
  quantity INTEGER DEFAULT 0,
  last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE inventory_transactions (
  id SERIAL PRIMARY KEY,
  item_code TEXT,
  transaction_type TEXT CHECK (transaction_type IN ('BUY','SELL')),
  quantity INTEGER,
  price DECIMAL(10,2),
  counterparty TEXT,
  performed_by TEXT,
  transaction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

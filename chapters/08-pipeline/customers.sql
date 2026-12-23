CREATE TABLE customers (
  id SERIAL PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
  company TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO customers (name, email, company, created_at) VALUES
  ('Ana Ruiz', 'ana@northwind.example', 'Northwind', now() - interval '1 hour'),
  ('Ben Cole', 'ben@gmail.com', NULL, now() - interval '2 hours'),
  ('Chi Tran', 'chi@contoso.example', 'Contoso', now() - interval '3 hours'),
  ('Dee Park', 'dee@fabrikam.example', 'Fabrikam', now() - interval '5 hours'),
  ('Eli Moss', 'eli@yahoo.com', NULL, now() - interval '8 hours');

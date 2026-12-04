-- Run these queries in pgAdmin or psql after `alembic upgrade head`.

-- Inspect customer records
SELECT id, name, email, phone, city, created_at
FROM customers
ORDER BY id;

-- Search customers by name (same idea as GET /customers?name=alex)
SELECT id, name, email, city
FROM customers
WHERE name ILIKE '%alex%'
ORDER BY id;

-- Verify the unique email index exists
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'customers';

-- Inspect webhook events processed in the background
SELECT id, payload, received_at
FROM webhook_events
ORDER BY received_at DESC;

-- Minimal data required by the integration tests (tests/test_transform_entity.py)
INSERT INTO secop2ce.location (department, city)
VALUES ('QUINDIO', 'ARMENIA')
ON CONFLICT (department, city) DO NOTHING;

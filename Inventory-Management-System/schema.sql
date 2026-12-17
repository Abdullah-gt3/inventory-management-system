PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS product(
  sku TEXT PRIMARY KEY NOT NULL,
  name TEXT NOT NULL,
  threshold INTEGER NOT NULL CHECK(threshold >= 0),
  unit_afn INTEGER NOT NULL CHECK(unit_afn >= 0)
) STRICT;
CREATE TABLE IF NOT EXISTS movement(
  id INTEGER PRIMARY KEY,
  reference TEXT NOT NULL UNIQUE CHECK(length(trim(reference)) > 0),
  sku TEXT NOT NULL REFERENCES product(sku),
  delta INTEGER NOT NULL CHECK(delta <> 0),
  recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE INDEX IF NOT EXISTS movement_sku_delta ON movement(sku,delta);
CREATE TRIGGER IF NOT EXISTS sufficient_stock BEFORE INSERT ON movement
WHEN NEW.delta + COALESCE((SELECT sum(delta) FROM movement WHERE sku=NEW.sku),0) < 0
BEGIN SELECT RAISE(ABORT,'Insufficient stock'); END;
CREATE TRIGGER IF NOT EXISTS immutable_update BEFORE UPDATE ON movement
BEGIN SELECT RAISE(ABORT,'Post a correction instead'); END;
CREATE TRIGGER IF NOT EXISTS immutable_delete BEFORE DELETE ON movement
BEGIN SELECT RAISE(ABORT,'Post a correction instead'); END;
CREATE VIEW IF NOT EXISTS inventory AS
SELECT p.sku, p.name, p.threshold, p.unit_afn, COALESCE(sum(m.delta),0) AS qty
FROM product p LEFT JOIN movement m ON m.sku=p.sku GROUP BY p.sku;

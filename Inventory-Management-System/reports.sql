-- Current value at the catalogue price and units needed to clear the alert.
SELECT sku, name, qty, qty * unit_afn AS value_afn,
       MAX(0, threshold + 1 - qty) AS units_needed
FROM inventory ORDER BY units_needed DESC, sku;

-- Audit the running balance in posting order.
SELECT sku, reference, delta,
       SUM(delta) OVER (PARTITION BY sku ORDER BY id) AS balance
FROM movement ORDER BY sku, id;

-- Inspect the covering index used by the stock guard.
EXPLAIN QUERY PLAN SELECT SUM(delta) FROM movement WHERE sku='MS-02';

-- 08-01: a duplicate order (uniqueness)
INSERT INTO stage.orders
SELECT * FROM stage.orders
WHERE _batch_date = '2018-08-01' LIMIT 1;

-- 08-08: a bad status value (validity)
UPDATE stage.orders SET order_status = 'DELIVERD'
WHERE order_id IN (SELECT order_id FROM stage.orders
                   WHERE _batch_date = '2018-08-08' LIMIT 3);

-- 08-15: delivered orders missing their delivery date (completeness)
UPDATE stage.orders SET order_delivered_customer_date = ''
WHERE order_id IN (SELECT order_id FROM stage.orders
                   WHERE _batch_date = '2018-08-15' AND order_status = 'delivered' LIMIT 5);

-- plant a stale batch 
UPDATE stage.orders
SET order_purchase_timestamp = '2018-08-17 12:00:00'
WHERE _batch_date = '2018-08-18';
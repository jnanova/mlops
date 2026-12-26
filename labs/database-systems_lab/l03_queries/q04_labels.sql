-- q04_labels.sql (Lab 3): for each NOVA group (and for the products without one, as NULL), the number of products
-- and how many of them carry at least one label. Columns nova_group, products, with_label; NOVA groups in order,
-- NULL last. Every product must be counted, with or without labels: an outer join.
-- TODO 3.4: A left outer join keeps the products that have no label
SELECT NULL::smallint AS nova_group, NULL::bigint AS products, NULL::bigint AS with_label WHERE false;

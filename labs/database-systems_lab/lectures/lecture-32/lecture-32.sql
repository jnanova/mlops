-- Lecture 32: Timestamps, multiversion concurrency and snapshots
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-32.sql

-- 1. Versions, hint bits and a HOT update, before and after a read
CREATE TABLE demo.v (id int PRIMARY KEY, units int NOT NULL);
INSERT INTO demo.v VALUES (1, 10), (2, 20);
UPDATE demo.v SET units = 9 WHERE id = 1;
-- the versions on page 0, before anyone has read the table since the update
SELECT lp, t_xmin, t_xmax, t_ctid,
       (heap_tuple_infomask_flags(t_infomask, t_infomask2)).raw_flags
FROM heap_page_items(get_raw_page('demo.v', 0)) ORDER BY lp;
SELECT * FROM demo.v ORDER BY id;
-- the same versions after one SELECT
SELECT lp, t_xmin, t_xmax, t_ctid,
       (heap_tuple_infomask_flags(t_infomask, t_infomask2)).raw_flags
FROM heap_page_items(get_raw_page('demo.v', 0)) ORDER BY lp;

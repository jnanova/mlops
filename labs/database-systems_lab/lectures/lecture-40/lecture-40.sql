-- Lecture 40: Column stores and analytics
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-40.sql

-- 1. Query
SELECT st.kind, c.is_weekend, count(*) AS sales, GROUPING(st.kind, c.is_weekend) AS level
FROM shop.sale s JOIN shop.store st USING (store_id) JOIN shop.calendar c USING (day)
GROUP BY CUBE (st.kind, c.is_weekend)
ORDER BY level, st.kind, c.is_weekend;

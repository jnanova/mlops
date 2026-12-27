-- Lecture 45: Choosing a database; retrieval for language models; the course in review
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-45.sql

-- 1. Nearest by embedding, filtered by facts: one query
-- like MAGGI MASALA NOODLES (nearest by embedding), labelled vegetarian, and not ultra-processed
SELECT p.product_name, b.brand_name, p.nova_group, round((i.emb <=> q.emb)::numeric, 3) AS distance
FROM demo.item AS q
JOIN demo.item AS i ON i.code <> q.code
JOIN food.product AS p ON p.code = i.code
LEFT JOIN food.brand AS b ON b.brand_key = p.brand_key
WHERE q.code = '8901058004144'
  AND p.nova_group < 4
  AND EXISTS (SELECT 1 FROM food.product_label AS l WHERE l.code = i.code AND l.label = 'vegetarian')
ORDER BY i.emb <=> q.emb
LIMIT 5;

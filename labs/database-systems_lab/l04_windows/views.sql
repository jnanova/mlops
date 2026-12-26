-- views.sql (Lab 4): two views in the schema l04. A view is a named query: it stores no rows, and every query on it
-- runs its definition again, so it always shows the current data.
DROP SCHEMA IF EXISTS l04 CASCADE;
CREATE SCHEMA l04;

-- One row per product: its code, name, brand name, food group, NOVA group, and how many additives and labels it
-- lists (0 when it lists none).
-- TODO 4.5: A view that joins and counts

-- Every pair (tag, ancestor) of the taxonomy: the ancestors of a category are its parents, their parents, and so
-- on; depth is the length of the shortest chain of parents from tag to ancestor. Each category is its own ancestor
-- at depth 0. The taxonomy has no cycles, but a category can be reached by several chains.
-- TODO 4.6: A recursive view: the transitive closure of the parent relation

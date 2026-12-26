"""embed.py (Lab 14, given): an embedding of each product: its name and ingredient list as text, turned into TF-IDF
weights of its words, reduced to 64 numbers by a truncated SVD (latent semantic analysis), and scaled to length 1,
so that the dot product of two vectors is their cosine similarity.

    texts(conn)            (codes, texts, food groups, NOVA groups) of the products that have a name
    embed(texts, dim=64)   an array of shape (products, dim), each row of length 1
    load(conn, codes, E, groups, novas)   the table l14.item(code, emb vector(64), food_group, nova_group)
"""
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

SQL = """SELECT p.code, p.product_name || ' ' || coalesce(string_agg(i.ingredient, ' ' ORDER BY i.rank), ''),
       p.food_group, p.nova_group
FROM food.product p LEFT JOIN food.ingredient i USING (code)
WHERE p.product_name IS NOT NULL
GROUP BY p.code ORDER BY p.code"""


def texts(conn):
    with conn.cursor() as cur:
        cur.execute(SQL)
        rows = cur.fetchall()
    conn.rollback()
    return [r[0] for r in rows], [r[1].lower() for r in rows], [r[2] for r in rows], [r[3] for r in rows]


def embed(docs, dim=64):
    tf = TfidfVectorizer(min_df=2, sublinear_tf=True, token_pattern=r"[a-z]{2,}")
    X = tf.fit_transform(docs)
    Z = TruncatedSVD(dim, random_state=402, algorithm="arpack").fit_transform(X)
    n = np.linalg.norm(Z, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return (Z / n).astype(np.float32)


def as_text(v):
    """A vector as pgvector reads it: '[0.1,0.2,...]'."""
    return "[" + ",".join("%.6g" % x for x in v) + "]"


def load(conn, codes, E, groups, novas):
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
        cur.execute("DROP SCHEMA IF EXISTS l14 CASCADE")
        cur.execute("CREATE SCHEMA l14")
        cur.execute("CREATE TABLE l14.item (code text PRIMARY KEY, emb vector(%d) NOT NULL, food_group text, "
                    "nova_group smallint)" % E.shape[1])
        with cur.copy("COPY l14.item FROM STDIN") as cp:
            for c, v, g, n in zip(codes, E, groups, novas):
                cp.write_row((c, as_text(v), g, n))
        cur.execute("ANALYZE l14.item")
    conn.commit()

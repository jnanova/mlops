"""vec.py (Lab 14): nearest neighbours of products, exact and approximate.

E is an array of shape (n, d) whose rows have length 1, so that the cosine similarity of rows i and j is E[i] @ E[j]
and the cosine distance (pgvector's <=>) is 1 minus it.

    knn(E, q, k)                       the k rows most similar to the vector q, exactly (NumPy)
    knn_sql(conn, code, k)             the k products nearest to a product, in SQL with pgvector
    ivf_build(E, nlist, seed)          an IVF index: k-means centroids and the list of rows of each
    ivf_search(index, E, q, k, nprobe) search only the nprobe lists whose centroids are nearest
    recall(found, truth)               the share of the true neighbours found
    filtered_sql(conn, code, k)        the k nearest products in the same food group
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402


def knn(E, q, k):
    """The indices of the k rows of E most similar to q, the most similar first; equal similarities in order of
    index. Use np.lexsort with (index, -similarity)."""
    # TODO 14.1: Exact nearest neighbours: a matrix-vector product and a sort
    raise NotImplementedError("TODO 14.1")


def knn_sql(conn, code, k):
    """The codes of the k products of l14.item nearest to product `code` by cosine distance (<=>), the nearest
    first, ties by code, the product itself left out. One query with two parameters, the code and k: join l14.item
    with itself to get the query vector."""
    # TODO 14.2: Exact nearest neighbours in SQL
    raise NotImplementedError("TODO 14.2")


def kmeans(E, n, seed, iters=10):
    """Given: n centroids of the rows of E by Lloyd's algorithm on cosine similarity (spherical k-means): start from
    n random rows; assign each row to its most similar centroid; set each centroid to the mean of its rows, scaled
    to length 1; repeat. Returns (centroids, assignment of each row)."""
    rng = np.random.default_rng(seed)
    C = E[rng.choice(len(E), n, replace=False)].copy()
    for _ in range(iters):
        a = np.argmax(E @ C.T, axis=1)
        for j in range(n):
            m = E[a == j].sum(axis=0)
            if np.linalg.norm(m) > 0:
                C[j] = m / np.linalg.norm(m)
    return C, np.argmax(E @ C.T, axis=1)


def ivf_build(E, nlist, seed=402):
    """An IVF index: {"centroids": C, "lists": a list of nlist arrays, list j holding (in increasing order) the
    indices of the rows assigned to centroid j}. Use kmeans(E, nlist, seed)."""
    # TODO 14.3: An inverted-file index by hand
    raise NotImplementedError("TODO 14.3")


def ivf_search(index, E, q, k, nprobe):
    """The k most similar rows to q among the rows of the nprobe lists whose centroids are most similar to q (most
    similar first, ties by index, as in knn), and the number of rows compared: (indices, compared)."""
    # TODO 14.4: Searching a few lists only
    raise NotImplementedError("TODO 14.4")


def recall(found, truth):
    """The share of the items of truth that are in found (a number from 0 to 1)."""
    # TODO 14.5: Recall
    raise NotImplementedError("TODO 14.5")


def filtered_sql(conn, code, k):
    """As knn_sql, but only products in the same food group as `code` (a product without a group has no
    neighbours: the condition i.food_group = q.food_group is never true for NULL)."""
    # TODO 14.7: Filtered vector search
    raise NotImplementedError("TODO 14.7")


def ann_sql(conn, vec, k, settings=(), where=""):
    """Given: the codes of the k products nearest to the vector vec (a NumPy array), by ORDER BY emb <=> a constant
    vector, which an HNSW or IVFFlat index can serve; settings are SET LOCAL lines (hnsw.ef_search, ivfflat.probes,
    enable_indexscan); where is an extra condition, e.g. "food_group = 'Beverages'"."""
    from embed import as_text
    with conn.cursor() as cur:
        for s in settings:
            cur.execute("SET LOCAL " + s)
        cur.execute("SELECT code FROM l14.item %s ORDER BY emb <=> %%s::vector LIMIT %%s"
                    % ("WHERE " + where if where else ""), (as_text(vec), k))
        out = [r[0] for r in cur.fetchall()]
    conn.rollback()
    return out


def setup(conn):
    """Given: computes the embeddings, loads l14.item, and returns (codes, E, groups) with E read back from the
    database, so that NumPy and pgvector compare the same numbers."""
    import embed
    codes, docs, groups, novas = embed.texts(conn)
    embed.load(conn, codes, embed.embed(docs), groups, novas)
    with conn.cursor() as cur:
        cur.execute("SELECT code, emb::text, food_group FROM l14.item ORDER BY code")
        rows = cur.fetchall()
    conn.rollback()
    E = np.array([[float(x) for x in r[1][1:-1].split(",")] for r in rows], dtype=np.float64)
    return [r[0] for r in rows], E, [r[2] for r in rows]

"""lsort.py: counting sort and LSD radix sort (Session 18), as lsort.c. A record is a pair (key, val); the sorts
return new lists, as sorted() does."""


def counting_sort(recs, k):
    """The records sorted by key, stably; every key is in 0..k-1."""
    cnt = [0] * k
    # TODO 18.5: Count the records with each key; then add each counter to the one after it
    raise NotImplementedError("TODO 18.5")
    out = [None] * len(recs)
    # TODO 18.6: From the last record to the first: lower cnt[key] by one and put the record at out[cnt[key]]
    raise NotImplementedError("TODO 18.6")
    return out


def radix_pass(src, dst, shift):
    """src sorted stably by the byte (x >> shift) & 255 into the list dst, which has the same length."""
    cnt = [0] * 256
    # TODO 18.7: Counting sort on the byte (x >> shift) & 255: count, running sums, then place from the last key to the first
    raise NotImplementedError("TODO 18.7")


def radix_sort(a):
    """A new list of the keys of a (integers from 0 to 2**32 - 1) in increasing order."""
    # TODO 18.8: Four passes, shift 0, 8, 16 and 24, between two lists; return the one that holds the last pass
    raise NotImplementedError("TODO 18.8")

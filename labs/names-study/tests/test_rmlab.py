"""Tests of rmlab. Run from the folder names-study: python3 -m pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import DATA, agree, forking, litsearch, manifest, names, refs, stats
from rmlab.net import Net


# --- the data and the protocol
def test_open_and_locked_names_do_not_overlap():
    a, b = names.load("open"), names.load("locked")
    assert (len(a), len(b)) == (3044, 759)
    assert not set(a.key) & set(b.key)


def test_split_uses_every_name_once():
    parts = names.split(3044, 5)
    assert [len(p) for p in parts] == [1826, 609, 609]
    assert sorted(np.concatenate(parts)) == list(range(3044))


def test_typos():
    x = ["Mango juice", "Atta 5 kg"]
    assert names.typos(x, 1, rate=0.0) == x
    assert names.typos(x, 1) == names.typos(x, 1)
    long = "a" * 20_000
    damaged = names.typos([long], 3)[0]
    expected = 0.9 + 0.1 * (0 + 2 + 1 / 26) / 3             # dropped, doubled, replaced
    assert damaged.count("a") / 20_000 == pytest.approx(expected, abs=0.01)


def test_one_run_repeats_exactly():
    d = names.load().head(600)
    assert names.one_run("char", d, 1) == names.one_run("char", d, 1)
    assert names.one_run("char", d, 1) != names.one_run("char", d, 2)


def test_net_learns():
    d = names.load().head(800)
    m = Net(epochs=8).fit(d.name[:600], d.group[:600])
    assert names.accuracy(m, d.name[:600], d.group[:600]) > 0.6


# --- statistics, against scipy or a published value
def test_t_interval_agrees_with_scipy():
    d = np.random.default_rng(0).normal(0.3, 1, 25)
    r = st.ttest_1samp(d, 0).confidence_interval()
    assert stats.t_interval(d)[1:] == pytest.approx((r.low, r.high))


def test_corrected_interval_is_wider():
    d = np.random.default_rng(0).normal(0.3, 1, 30)
    m, lo, hi = stats.t_interval(d)
    m2, lo2, hi2 = stats.corrected_interval(d, 80, 20)
    assert m == m2
    assert (hi2 - lo2) / (hi - lo) == pytest.approx(np.sqrt((1 / 30 + 0.25) * 30))


def test_corrected_t_and_interval_agree():
    d = np.random.default_rng(4).normal(0.5, 1, 30)
    _, p = stats.corrected_t(d, 80, 20)
    _, lo, hi = stats.corrected_interval(d, 80, 20, level=1 - p)
    assert min(abs(lo), abs(hi)) == pytest.approx(0, abs=1e-9)


def test_mcnemar_agrees_with_the_binomial_test():
    a = np.r_[np.ones(9), np.zeros(3), np.ones(20)]
    b = np.r_[np.zeros(9), np.ones(3), np.ones(20)]
    assert stats.mcnemar(a, b) == (9, 3, pytest.approx(st.binomtest(9, 12).pvalue))
    assert stats.mcnemar(a, a)[2] == 1.0


def test_sign_flip_agrees_with_scipy():
    d = np.random.default_rng(1).normal(0.4, 1, 10)
    r = st.permutation_test((d,), np.mean, permutation_type="samples",
                            n_resamples=np.inf)
    assert stats.sign_flip(d) == pytest.approx(r.pvalue)
    d = np.r_[d, d]
    assert abs(stats.sign_flip(d) - stats.sign_flip(d, seed=9)) < 0.02


def test_bootstrap_interval_close_to_theory():
    rng = np.random.default_rng(2)
    a, b = rng.random(2000) < 0.8, rng.random(2000) < 0.7
    d, lo, hi = stats.bootstrap_diff(a, b, B=4000)
    half = 1.96 * (a.astype(float) - b).std() / np.sqrt(2000)
    assert (lo, hi) == pytest.approx((d - half, d + half), abs=0.002)


def test_holm_and_benjamini_hochberg():
    p = [0.01, 0.04, 0.03, 0.005]
    assert stats.holm(p) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert stats.benjamini_hochberg(p) == pytest.approx(st.false_discovery_control(p))


def test_critical_difference_as_in_demsar():
    # Demsar (2006), section 3.2.2: four methods on 14 data sets, 2.569, CD = 1.25
    assert stats.critical_difference(4, 14) == pytest.approx(1.25, abs=0.01)


def test_tost():
    d = np.random.default_rng(3).normal(0, 0.5, 40)
    assert stats.tost(d, 1.0) < 0.001 < stats.tost(d, 0.05)


def test_power_is_the_level_or_less_when_nothing_is_there():
    assert stats.power_mcnemar(500, 0.05, 0.05) <= 0.055
    assert stats.power_mcnemar(500, 0.10, 0.02) > 0.98


def test_best_of():
    s = [0.1, 0.2, 0.3]
    assert stats.best_of(s, 1) == pytest.approx(0.2)
    assert stats.best_of(s, 2) == pytest.approx((0.1 + 3 * 0.2 + 5 * 0.3) / 9)


# --- agreement
def test_cohen_kappa_by_hand():
    x = ["y"] * 25 + ["n"] * 25
    y = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    assert agree.cohen_kappa(x, y) == pytest.approx(0.4)


def test_fleiss_kappa_of_the_well_known_table():
    t = [[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0],
         [2, 2, 8, 1, 1], [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2],
         [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]]
    assert agree.fleiss_kappa(t) == pytest.approx(0.210, abs=0.001)


def test_krippendorff_alpha_of_the_well_known_example():
    rows = [[1, 1, None, 1], [2, 2, 3, 2], [3, 3, 3, 3], [3, 3, 3, 3], [2, 2, 2, 2],
            [1, 2, 3, 4], [4, 4, 4, 4], [1, 1, 2, 1], [2, 2, 2, 2], [None, 5, 5, 5],
            [None, None, 1, 1], [None, None, 3, None]]
    assert agree.krippendorff_alpha(rows) == pytest.approx(0.743, abs=0.001)


# --- flexible analysis
def test_one_honest_test_is_right_about_the_level():
    assert forking.forks(1) == pytest.approx(0.05, abs=0.012)
    assert forking.forks(10, related=0.0) == pytest.approx(1 - 0.95 ** 10, abs=0.03)
    assert forking.peeking(20, 20) == pytest.approx(0.05, abs=0.012)


# --- literature, references, manifest
def test_merge_finds_the_same_work():
    r = dict(id="", doi="", year="2020", title="")
    works = litsearch.merge([{**r, "id": "W1", "title": "A B", "query": "Q1"},
                             {**r, "id": "W2", "title": "a-b", "query": "Q2"},
                             {**r, "id": "W1", "title": "A B!", "query": "Q3"},
                             {**r, "id": "W3", "title": "C", "query": "Q1"}])
    assert [w["query"] for w in works] == [["Q1", "Q2", "Q3"], ["Q1"]]


def test_snowball_in_both_directions():
    links = [("new", "a"), ("new", "b"), ("a", "old"), ("a", "b"), ("x", "y")]
    assert litsearch.snowball(links, ["a", "b"]) == [("new", 2), ("old", 1)]


def test_reference_checker():
    known = {"10.1/x": dict(title="RETRACTED ARTICLE: On Names", year="2020",
                            first_author="Asha Rao", retracted="yes")}
    bib = ("@article{k,\n  author = {Rao, Asha and Lee, B.},\n  title = {On {N}ames},\n"
           "  year = {2019},\n  doi = {10.1/X}\n}\n@misc{u,\n  title = {Unused}\n}\n")
    found = refs.check(r"As shown \citep[p.~2]{k, m}. % \cite{no}", bib, known)
    assert [k for k, _ in found] == ["m", "u", "k", "k", "u"]


def test_fingerprint_changes_with_the_file(tmp_path):
    f = tmp_path / "f"
    f.write_text("a")
    first = manifest.sha256(f)
    f.write_text("b")
    assert first != manifest.sha256(f)
    old = manifest.manifest([f], seed=1)
    assert set(manifest.compare(old, manifest.manifest([f], seed=2))) == {"settings"}


def test_search_records():
    works = litsearch.merge(litsearch.read(DATA / "search" / "records.csv"))
    decisions = litsearch.read(DATA / "search" / "decisions.csv")
    assert {d["id"] for d in decisions} >= {w["id"] for w in works}

"""Tests for the synthetic generator: counts, labels, determinism, held-out families."""

import re

import pytest

from scam_classifier.synth import BENIGN_FAMILIES, SCAM_FAMILIES, generate

URL_RE = re.compile(r"https://[a-z]+\.example\.(com|org|net)/\d{4}")


def test_counts_and_labels_match_request():
    msgs = generate(n_benign=30, n_scam=20, seed=1)
    assert len(msgs) == 50
    assert sum(m.label == 0 for m in msgs) == 30
    assert sum(m.label == 1 for m in msgs) == 20


def test_families_match_label():
    for m in generate(n_benign=50, n_scam=50, seed=2):
        if m.label == 0:
            assert m.family in BENIGN_FAMILIES
        else:
            assert m.family in SCAM_FAMILIES


HARD_NEGATIVE_FAMILIES = {
    "hard_statement_link",
    "hard_payment_receipt",
    "hard_refund_notice",
    "hard_claim_info",
}


def test_hard_negatives_are_benign_and_share_scam_surface_features():
    msgs = generate(n_benign=400, n_scam=0, seed=9)
    hard = [m for m in msgs if m.family in HARD_NEGATIVE_FAMILIES]
    assert hard, "hard negative families must be generated"
    assert all(m.label == 0 for m in hard)
    # They must contain links or money, the surface features the model could over-rely on.
    assert any("https://" in m.text for m in hard)
    assert any("$" in m.text for m in hard)


def test_hard_negatives_have_no_urgent_wording():
    msgs = generate(n_benign=400, n_scam=0, seed=10)
    for m in msgs:
        if m.family in HARD_NEGATIVE_FAMILIES:
            lowered = m.text.lower()
            assert "urgent" not in lowered
            assert "verify" not in lowered
            assert "2 hours" not in lowered


def test_deterministic_for_same_seed():
    a = generate(n_benign=10, n_scam=10, seed=7)
    b = generate(n_benign=10, n_scam=10, seed=7)
    assert a == b


def test_different_seed_changes_output():
    a = generate(n_benign=10, n_scam=10, seed=7)
    b = generate(n_benign=10, n_scam=10, seed=8)
    assert [m.text for m in a] != [m.text for m in b]


def test_message_ids_unique():
    msgs = generate(n_benign=40, n_scam=40, seed=3)
    ids = [m.message_id for m in msgs]
    assert len(ids) == len(set(ids))


def test_no_unfilled_placeholders():
    for m in generate(n_benign=100, n_scam=100, seed=4):
        assert "{" not in m.text and "}" not in m.text


def test_urls_use_reserved_example_domains_only():
    for m in generate(n_benign=100, n_scam=100, seed=5):
        for url in re.findall(r"https?://\S+", m.text):
            assert URL_RE.match(url), f"unexpected URL: {url}"


def test_held_out_family_never_appears():
    held = frozenset({"prize_claim"})
    msgs = generate(n_benign=0, n_scam=200, seed=6, held_out_families=held)
    assert all(m.family != "prize_claim" for m in msgs)
    assert len(msgs) == 200


def test_all_scam_families_held_out_raises_when_scam_requested():
    with pytest.raises(ValueError):
        generate(n_benign=0, n_scam=5, held_out_families=frozenset(SCAM_FAMILIES))


def test_all_held_out_ok_when_no_scam_requested():
    assert generate(n_benign=5, n_scam=0, seed=0, held_out_families=frozenset(SCAM_FAMILIES))


def test_negative_counts_raise():
    with pytest.raises(ValueError):
        generate(n_benign=-1, n_scam=0)

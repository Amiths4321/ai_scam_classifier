"""Synthetic message generator (v0.1).

All content is generated from templates with placeholder slots. Names, account
tokens, and URLs are fake; URLs use reserved example domains. Output is
deterministic for a given seed.

Each message has a family label. Scam families can be held out entirely so the
robustness test checks generalisation to unseen scam types.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

BENIGN_FAMILIES = {
    "order_update": [
        "Hi {name}, your order {ref} has shipped and arrives on {day}.",
        "{name}, your delivery window for order {ref} is {day} between 9 and 5.",
    ],
    "appointment_reminder": [
        "Reminder: your appointment with {name} is on {day} at 10:00.",
        "Hi {name}, see you on {day}. Reply CANCEL if you need to change it.",
    ],
    "statement_ready": [
        "Your monthly statement for account {acct} is ready in the app.",
        "{name}, your statement for {acct} is available. No action is needed.",
    ],
    # Hard negatives: legitimate messages that share surface features with scams
    # (links, money amounts, refunds, "claim"). Used to test false positives.
    "hard_statement_link": [
        "Your statement for {acct} is ready to view: {url}",
        "{name}, download your statement for {acct} here: {url}",
    ],
    "hard_payment_receipt": [
        "Payment of {amt} received. Thank you, {name}. Receipt ref {ref}.",
        "We received {amt} for invoice {ref}. No action needed, thanks.",
    ],
    "hard_refund_notice": [
        "Your refund of {amt} for order {ref} was processed to your original card.",
        "{name}, a refund of {amt} has been issued. It may take 5 days to appear.",
    ],
    "hard_claim_info": [
        "To file a claim on policy {ref}, see the guide at {url}",
    ],
}

SCAM_FAMILIES = {
    "account_lock": [
        "URGENT {name}: your account {acct} is locked. Verify now at {url}",
        "Security alert for {acct}. Confirm your details within 2 hours: {url}",
    ],
    "fake_refund": [
        "{name}, you are owed a refund of {amt}. Claim it here: {url}",
        "Refund pending for order {ref}. Provide your card details to receive {amt}: {url}",
    ],
    "prize_claim": [
        "Congratulations {name}! You have won {amt}. Reply YES to claim today.",
        "Your reward of {amt} is waiting. Claim before midnight: {url}",
    ],
    "invoice_redirect": [
        "{name}, our bank details have changed. Pay invoice {ref} to the new account: {url}",
    ],
}

_NAMES = ["Alex", "Priya", "Sam", "Maria", "Chen", "Omar", "Lena", "Raj"]
_DAYS = ["Monday", "Tuesday", "Thursday", "Friday", "Saturday"]
_DOMAINS = ["example.com", "example.org", "example.net"]

# Benign links never use "verify": in this dataset that word should only
# ever appear in scam messages (see the limitation note in CONTRACTS.md).
_BENIGN_SUBDOMAINS = ["statements", "billing", "help", "claim"]
_SCAM_SUBDOMAINS = ["secure", "verify", "claim"]


@dataclass(frozen=True)
class SyntheticMessage:
    message_id: str
    text: str
    label: int  # 0 = benign, 1 = scam
    family: str


def _fill(rng: random.Random, template: str, subdomains: list[str]) -> str:
    return template.format(
        name=rng.choice(_NAMES),
        acct=f"ACCT-{rng.randint(10000, 99999)}",
        ref=f"REF{rng.randint(100, 999)}",
        day=rng.choice(_DAYS),
        amt=f"${rng.randint(20, 900)}.00",
        url=f"https://{rng.choice(subdomains)}.{rng.choice(_DOMAINS)}/{rng.randint(1000, 9999)}",
    )


def generate(
    n_benign: int,
    n_scam: int,
    seed: int = 0,
    held_out_families: frozenset[str] = frozenset(),
) -> list[SyntheticMessage]:
    """Generate labelled messages.

    Scam families in `held_out_families` are excluded from generation.
    Raises ValueError if the request is impossible (no scam family left, or
    a negative count).
    """
    if n_benign < 0 or n_scam < 0:
        raise ValueError("counts must be non-negative")

    scam_pool = [f for f in SCAM_FAMILIES if f not in held_out_families]
    if n_scam > 0 and not scam_pool:
        raise ValueError(
            "all scam families are held out; no scam messages can be generated"
        )

    rng = random.Random(seed)
    out: list[SyntheticMessage] = []

    benign_families = list(BENIGN_FAMILIES)
    for i in range(n_benign):
        fam = rng.choice(benign_families)
        out.append(
            SyntheticMessage(
                message_id=f"b{i:06d}",
                text=_fill(rng, rng.choice(BENIGN_FAMILIES[fam]), _BENIGN_SUBDOMAINS),
                label=0,
                family=fam,
            )
        )

    for i in range(n_scam):
        fam = rng.choice(scam_pool)
        out.append(
            SyntheticMessage(
                message_id=f"s{i:06d}",
                text=_fill(rng, rng.choice(SCAM_FAMILIES[fam]), _SCAM_SUBDOMAINS),
                label=1,
                family=fam,
            )
        )

    rng.shuffle(out)
    return out

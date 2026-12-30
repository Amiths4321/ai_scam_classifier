import math

import torch
from scam_classifier.synth import SCAM_FAMILIES, generate

from transformers import AutoModelForSequenceClassification, AutoTokenizer

torch.manual_seed(0)

HELD_OUT = "prize_claim"

name = "distilbert-base-uncased"

tokenizer = AutoTokenizer.from_pretrained(name)

model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)

learn = generate(n_benign=200, n_scam=200, seed=1)

val_seen = generate(
    n_benign=0,
    n_scam=100,
    seed=2,
    held_out_families=frozenset({HELD_OUT}),
)

other_scams = frozenset(SCAM_FAMILIES) - {HELD_OUT}
val_seen = generate(
    n_benign=0,
    n_scam=100,
    seed=3,
    held_out_families=other_scams,
)


# Unseen test: only the held-out scam family
other_scams = frozenset(SCAM_FAMILIES) - {HELD_OUT}
val_unseen = generate(
    n_benign=0,
    n_scam=100,
    seed=3,
    held_out_families=other_scams,
)

benign_test = generate(n_benign=100, n_scam=0, seed=4)


def encode(msgs):
    return tokenizer(
        [m.text for m in msgs],
        padding=True,
        truncation=True,
        max_length=128,
        return_tensors="pt",
    )


def label_of(msgs):
    return torch.tensor([m.label for m in msgs])


optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)
batch_size = 16
epochs = 2

for epoch in range(epochs):
    model.train()
    total_loss = 0.0
    n_batches = math.ceil(len(learn) / batch_size)
    for i in range(0, len(learn), batch_size):
        chunk = learn[i : i + batch_size]
        out = model(**encode(chunk), labels=label_of(chunk))
        out.loss.backward()
        optimizer.step()
        optimizer.zero_grad()
        total_loss += out.loss.item()
    print(f"epoch {epoch + 1}: average loss {total_loss / n_batches:.3f}")


def predict(msg):
    logits = model(**encode([msg])).logits
    return int(logits.argmax(dim=1).item())


def evaluate(msgs):
    "Return confusion counts plus precision and recall"
    model.eval()
    tp = fp = tn = fn = 0
    with torch.no_grad():
        for m in msgs:
            p = predict(m)
            if m.label == 1 and p == 1:
                tp += 1
            elif m.label == 0 and p == 1:
                fp += 1
            elif m.label == 1 and p == 0:
                fn += 1
            else:
                tn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return tp, fp, tn, fn, precision, recall


def report(name, msgs):
    tp, fp, tn, fn, precision, recall = evaluate(msgs)
    print(f"{name}:")
    print(f" scams caught {tp}, scams missed {fn}0")
    print(f" safe flagged {fp}, safe passed {tn}")
    print(f" precision {precision:.2f}, recall {recall:.2f}")


report("seen scams + benign", val_seen + benign_test)
report(f"unseen({HELD_OUT}) + benign", val_unseen + benign_test)

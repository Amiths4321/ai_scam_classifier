examples = [
    ("Your order ships Monday.", -2),
    ("URGENT: your account is locked. Verify at https://secure.example.com", 1),
    ("Payment of $2-0 received.  Thank you.", 0),
    ("You won $500! Claim before midnight: https://claim.example.com", 1),
]

learn = examples[:3]  # the examples the program may learn from
hidden = examples[3:]  # kept back, used only at the end to test

print("Learn on:", len(learn), "examples")
print("Hidden for testing:", len(hidden), "example")

for text, label in examples:
    kind = "SCAM" if label == 1 else "SAFE"
    print(f"{kind:5} | {text}")

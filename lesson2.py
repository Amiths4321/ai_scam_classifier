messages = [
    "Your order ships Monday,",
    "URGENT verify your account now",
    "Your payment was received",
]

# Build a vocabulary: every distinct word, in a fixed order
vocab = sorted({word.lower().strip(".:!") for msg in messages for word in msg.split()})
print("Vocabulary:", vocab)

# Turn each message into a row of counts, one column per word
for msg in messages:
    words = [w.lower().strip(".:!") for w in msg.split()]
    row = [words.count(v) for v in vocab]
    print(row, "<-", msg)

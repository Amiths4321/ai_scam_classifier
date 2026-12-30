from transformers import AutoModelForSequenceClassification, AutoTokenizer

name = "distilbert-base-uncased"
tokenizer = AutoTokenizer.from_pretrained(name)
model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)

text = "URGENT verify your account now"
tokens = tokenizer.tokenize(text)
print("tokens:", tokens)

params = sum(p.numel() for p in model.parameters())
print("parameters:", params)

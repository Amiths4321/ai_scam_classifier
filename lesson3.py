from scam_classifier.synth import generate
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression

# Learn set: labelled messages from our generator
train = generate(n_benign=200, n_scam=200, seed=1)
texts = [m.text for m in train]
labels = [m.label for m in train]

# Step 1: words -> counts
vec = CountVectorizer()
X = vec.fit_transform(texts)

# Step 2: learn one weight per word
model = LogisticRegression(max_iter=1000)
model.fit(X, labels)

# Step 3: score a new message (0 to 1)
new = ["URGENT verify your account now"]
score = model.predict_proba(vec.transform(new))[0][1]
print("score:", round(score, 3))

# Inspect the learned weights
weights = dict(zip(vec.get_feature_names_out(), model.coef_[0]))
print("urgent weight:", round(weights.get("urgent", 0), 3))
print("your weight:", round(weights.get("your", 0), 3))

print("verify weight:", round(weights.get("verify", 0), 3))
print("now weight:", round(weights.get("now", 0), 3))

print("account weight:", round(weights.get("account", 0), 3))
print("intercept:", round(model.intercept_[0], 3))

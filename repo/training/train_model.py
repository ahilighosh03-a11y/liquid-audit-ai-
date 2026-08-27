import json, re, random
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

random.seed(7)
data = json.load(open("/home/claude/txn_dataset.json"))

def prep(row):
    # tokenize like the JS side will: lowercase, split on non-alnum, drop pure numbers, add direction token
    text = row["desc"].lower()
    tokens = re.findall(r"[a-z]+", text)
    tokens = [t for t in tokens if len(t) > 1]
    tokens.append("dir_" + row["direction"])
    return " ".join(tokens)

X_text = [prep(r) for r in data]
y = [r["label"] for r in data]

X_train, X_test, y_train, y_test = train_test_split(X_text, y, test_size=0.25, stratify=y, random_state=7)

vec = CountVectorizer(token_pattern=r"[a-z_]+", min_df=2)
Xtr = vec.fit_transform(X_train)
Xte = vec.transform(X_test)

clf = MultinomialNB(alpha=0.6)
clf.fit(Xtr, y_train)

pred = clf.predict(Xte)
acc = accuracy_score(y_test, pred)
print("Accuracy:", acc)
print(classification_report(y_test, pred))

# confidence-based accuracy: only auto-accept if top prob - second prob margin is high
proba = clf.predict_proba(Xte)
classes = clf.classes_.tolist()

# Export model for pure-JS inference
vocab = vec.vocabulary_  # word -> index
n_features = len(vocab)
feature_log_prob = clf.feature_log_prob_.tolist()   # [n_classes][n_features]
class_log_prior = clf.class_log_prior_.tolist()

model = {
    "classes": classes,
    "vocab": vocab,
    "class_log_prior": class_log_prior,
    "feature_log_prob": feature_log_prob,
    "meta": {
        "trained_on": len(X_train),
        "tested_on": len(X_test),
        "held_out_accuracy": round(acc, 4),
        "n_features": n_features,
        "n_classes": len(classes)
    }
}
with open("/home/claude/txn_model.json", "w") as f:
    json.dump(model, f)

print("n_features", n_features, "n_classes", len(classes))
print("json size bytes:", len(json.dumps(model)))

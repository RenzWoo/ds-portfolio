import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import torch
import torch.nn as nn
from sklearn.feature_selection import SelectKBest, chi2
from sklearn.model_selection import StratifiedKFold

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

# ---------------------------------------------------------------------------
# Training data: (user_text, prev_intent, target_intent)
# Includes single-turn paraphrases, casual texting, typos, and multi-turn
# contextual follow-ups so the PyTorch MLP learns both semantics & context.
# ---------------------------------------------------------------------------
RAW_INTENT_EXAMPLES = {
    "greeting": [
        "hi", "hello", "hey", "yo", "sup", "whats up", "what's up", "kumusta",
        "musta", "good morning", "good afternoon", "good evening", "hey there",
        "hi there", "yooo", "heyy", "hiya", "hola", "hey renzo", "hi renzo",
        "yo renzo", "greetings", "anyone there", "u there", "wagwan", "eyy",
    ],
    "how_are_you": [
        "how are you", "how are u", "how r u", "hows it going", "how's it going",
        "you good", "u good", "how you doing", "how are you doing", "how u doin",
        "how have you been", "how ya doing", "are you okay", "are u ok",
        "how do you feel", "how's your day", "hows ur day", "feeling good?",
        "how are things", "everything good?", "kamusta ka",
    ],
    "identity": [
        "who are you", "who r u", "what is your name", "what's your name", "whats ur name",
        "tell me about yourself", "introduce yourself", "about you", "about renzo",
        "who is renzo", "who is this", "your name", "ur name", "can you introduce yourself",
        "who am i talking to", "whos this", "bio", "short intro", "tell me who u are",
    ],
    "school": [
        "where do you study", "what school do you go to", "your school", "ur school",
        "which university", "what university", "what college", "where did you study",
        "where r u studying", "what is your degree", "what's your course", "whats ur major",
        "what program are you taking", "what are you studying", "what do you study",
        "major", "degree", "course", "university", "college", "ustp", "school",
        "studying what", "wht school", "whre do u study",
    ],
    "year_level": [
        "what year are you", "which year", "year level", "what year level",
        "are you a freshman", "are you graduating", "what year in college",
        "how many years left", "what grade are you", "which year level r u",
        "are u a senior", "junior or senior",
    ],
    "location": [
        "where do you live", "where are you from", "where r u from", "where are you based",
        "what city", "your location", "ur location", "where are u located",
        "based where", "where in the philippines", "which city do you live in",
        "live in", "ur city", "where u at", "from where", "location",
    ],
    "languages": [
        "what programming languages do you use", "what languages do you code in",
        "favorite programming language", "fav programming language", "what language do u use",
        "do you code in python", "python or r", "what do you program in",
        "coding languages", "programming languages", "tech language", "code in what",
        "what lang do you prefer", "languages you know", "progamming language",
    ],
    "skills": [
        "what are your skills", "your tech stack", "what tools do you use",
        "what are you good at", "what do you know", "technical skills",
        "ml stack", "data science stack", "frameworks you use", "libraries you use",
        "what technologies do you know", "ur stack", "ur skills", "skillset",
        "what can you do", "skils", "tech tools",
    ],
    "best_skill": [
        "whats your best skill", "what is your best skill", "what's you best skill",
        "your best skill", "ur best skill", "top skill", "number one skill",
        "main skill", "best at what", "what is your strongest skill",
        "strongest technical skill", "best ability", "what skill are u best at",
        "single best skill", "best skll",
    ],
    "special_skill": [
        "whats your special skill", "what is your special skill", "special skill",
        "hidden talent", "unique skill", "superpower", "what's your special talent",
        "any special skill", "special ability", "ur special skill",
    ],
    "strength": [
        "whats your greatest strength", "what is your greatest strength",
        "what's your greatest strength", "greatest strength", "biggest strength",
        "your strength", "ur strength", "strongest trait", "strong suit",
        "what is your strength", "what makes you strong", "best trait",
        "greatest asset", "core strength", "strengths", "streght", "what's ur strength",
        "what keeps you going", "what keeps you going when things get hard",
        "how do you handle tough problems", "your mindset", "best quality",
        "main strength", "what are you proud of in yourself",
    ],
    "hobby": [
        "favorite hobby", "whats your favorite hobby", "what is your favorite hobby",
        "your hobby", "ur hobby", "hobbies", "what are your hobbies",
        "what do you do in your free time", "free time", "pastime", "for fun",
        "what do you do for fun", "outside coding what do you do", "hobbie", "fav hobby",
        "what keeps you busy outside work", "how do you spend free time",
        "what do you do when not coding", "favorite pastime", "fav pastime",
    ],
    "love_hobby": [
        "do you love your hobby", "do u love your hobby", "love your hobby",
        "do you like your hobby", "do you enjoy your hobby", "do you love training",
        "do u love training", "do you enjoy training", "like training",
        "is training fun", "do you actually like your hobby", "love ur hobby",
        "do you really enjoy training", "love doing your hobby",
    ],
    "height": [
        "height", "whats your height", "what is your height", "how tall are you",
        "how tall r u", "your height", "ur height", "tall", "how tall",
        "what's ur height", "heigth", "hight", "how many feet tall",
    ],
    "ambition": [
        "what do you want to be", "what do u want to be", "want to be",
        "wanna be", "what do you wanna be", "what's your dream", "dream job",
        "future goal", "what is your goal", "what do you aspire to be",
        "career goal", "where do you see yourself", "life goal", "ambition",
        "what do you want in the future", "who do you want to become",
        "wat do u want to be", "dream career",
    ],
    "habit": [
        "whats your habit", "personal habit", "daily habit", "your habits",
        "daily routine", "routine", "coding habit", "when do you debug",
        "when do you code", "how often do you commit", "git habit",
        "what do you do every day", "sleep schedule", "late night coding",
    ],
    "species": [
        "what is your species", "your species", "species", "are you human",
        "are u human", "r u human", "human or robot", "are you a person",
        "what are you", "are you real", "r u real", "are you a real person",
    ],
    "blood_type": [
        "blood type", "whats your blood type", "what is your blood type",
        "what type are you", "your type", "blood group", "which blood type",
    ],
    "bible_verse": [
        "bible verse", "life verse", "favorite bible verse", "personal verse",
        "favorite verse", "scripture", "whats your life verse", "ur bible verse",
        "verse you live by", "favorite scripture",
    ],
    "religion": [
        "what is your religion", "your religion", "religion", "do you believe in god",
        "are you christian", "faith", "beliefs", "do you believe in jesus",
        "christian?", "spiritual beliefs", "church", "religious",
    ],
    "girlfriend": [
        "do you have a girlfriend", "got a girlfriend", "girlfriend", "gf",
        "u have a gf", "are you single", "relationship status", "dating anyone",
        "taken or single", "do u have a gf", "lovelife", "love life",
    ],
    "interests": [
        "what are your interests", "your passion", "what do you enjoy doing",
        "what do you focus on", "main interest", "what excites you",
        "what do you like doing", "ur passion", "passion", "interests",
        "what do you care about in tech",
    ],
    "email": [
        "email", "whats your email", "contact", "how can i reach you",
        "how to contact you", "message you", "your email", "email address",
        "ur email", "how do i message you", "reach out", "contact info",
    ],
    "github": [
        "github", "whats your github", "github link", "your repos", "repositories",
        "where is your code", "github profile", "ur github", "git profile", "repo",
    ],
    "hiring": [
        "are you open to work", "are you hiring", "looking for internship",
        "available for internship", "can i hire you", "open to collab",
        "want to collaborate", "available for work", "open for opportunities",
        "internship", "hire", "collab", "freelance", "work together",
    ],
    "thanks": [
        "thanks", "thank you", "thx", "ty", "salamat", "appreciate it",
        "thanks a lot", "thank u", "tysm", "much appreciated",
    ],
    "goodbye": [
        "bye", "goodbye", "see you", "see ya", "later", "cya", "gtg",
        "gotta go", "talk later", "peace out", "take care",
    ],
    "bot_identity": [
        "are you a bot", "are you an ai", "are u an ai", "are you chatgpt",
        "what model are you", "how do you work", "are you a chatbot",
        "who built this bot", "who trained you", "is this ai",
    ],
    "projects": [
        "what projects have you built", "show me your projects", "list your projects",
        "what did you build", "what have you made", "your work", "portfolio projects",
        "what have you worked on", "any projects", "projects", "show work",
        "what did u make", "ml projects", "data science projects",
    ],
    "unknown": [
        "what is the weather today", "whats 2 plus 2", "tell me a joke",
        "who won the basketball game", "recipe for fried rice", "capital of france",
        "explain quantum entanglement", "stock price of apple", "sing a song",
        "write me a poem about cats", "how to cook pasta", "who is the president",
        "random gibberish asdfghjkl", "qwerty zxcvbn", "meaning of life 42",
        "buy crypto now", "what time is it in tokyo", "translate hello to spanish",
        "best movie of 2025", "how tall is mount everest", "play despacito",
        "do my homework", "solve this integral", "fix my printer",
        "what color is the sky", "recommend a restaurant", "ping 8 8 8 8",
        "lorem ipsum dolor sit amet", "can you drive a car", "tell me a story",
    ],
}

# Multi-turn contextual examples: (current_text, prev_intent, target_intent)
CONTEXTUAL_EXAMPLES = [
    # Follow-ups after hobby ("Training")
    ("do you love it", "hobby", "love_hobby"),
    ("do u love it", "hobby", "love_hobby"),
    ("love it?", "hobby", "love_hobby"),
    ("do you like it", "hobby", "love_hobby"),
    ("do u like it", "hobby", "love_hobby"),
    ("do you enjoy it", "hobby", "love_hobby"),
    ("do you love that", "hobby", "love_hobby"),
    ("is it fun", "hobby", "love_hobby"),
    ("do you actually love it", "hobby", "love_hobby"),
    ("u love doing it?", "hobby", "love_hobby"),
    ("really? do you like it", "hobby", "love_hobby"),
    # Follow-ups after greeting
    ("you good", "greeting", "how_are_you"),
    ("u good", "greeting", "how_are_you"),
    ("hows it going", "greeting", "how_are_you"),
    ("who is this", "greeting", "identity"),
    # Follow-ups after identity
    ("where from", "identity", "location"),
    ("where are you from", "identity", "location"),
    ("how tall", "identity", "height"),
    ("what school", "identity", "school"),
    ("any hobbies", "identity", "hobby"),
    ("greatest strength", "identity", "strength"),
    # Follow-ups after school
    ("what course", "school", "school"),
    ("what year", "school", "year_level"),
    ("which year", "school", "year_level"),
    ("where is it", "school", "location"),
    # Follow-ups after languages / skills
    ("what else", "languages", "skills"),
    ("and tools", "languages", "skills"),
    ("frameworks?", "languages", "skills"),
    ("best one", "skills", "best_skill"),
    ("which is your best", "skills", "best_skill"),
    ("what about best skill", "skills", "best_skill"),
    ("and your strength", "best_skill", "strength"),
    ("greatest strength?", "best_skill", "strength"),
    # Follow-ups after strength
    ("and best skill", "strength", "best_skill"),
    ("what about skill", "strength", "best_skill"),
    # Follow-ups after species ("I am human")
    ("blood type", "species", "blood_type"),
    ("what type", "species", "blood_type"),
    ("type?", "species", "blood_type"),
    # Follow-ups after hiring / email
    ("how to reach", "hiring", "email"),
    ("contact?", "hiring", "email"),
    ("where to message", "hiring", "email"),
    ("github?", "email", "github"),
    # Follow-ups after religion
    ("favorite verse", "religion", "bible_verse"),
    ("verse?", "religion", "bible_verse"),
    # Follow-ups after love_hobby
    ("what is it again", "love_hobby", "hobby"),
    ("what hobby", "love_hobby", "hobby"),
]

# Contextual intent biases for common ambiguous follow-ups
ALL_INTENTS = sorted(RAW_INTENT_EXAMPLES.keys())
CTX_INTENTS = ["none"] + ALL_INTENTS


def normalize_text(text: str) -> str:
    s = text.lower().replace("’", "'").replace("'", "")
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_ngrams(text: str) -> list[str]:
    clean = normalize_text(text)
    if not clean:
        return []
    words = clean.split(" ")
    feats = []
    # Word 1-grams and 2-grams
    for i, w in enumerate(words):
        feats.append("w:" + w)
        if i + 1 < len(words):
            feats.append("w:" + w + "_" + words[i + 1])
    # Char 3..5-grams within word boundaries (same spirit as char_wb)
    for w in words:
        padded = f" {w} "
        L = len(padded)
        for n in (3, 4, 5):
            if L >= n:
                for i in range(L - n + 1):
                    feats.append("c:" + padded[i : i + n])
    return feats


def build_vocab(
    samples: list[tuple[str, str, str]],
    intent_to_id: dict[str, int],
    max_vocab: int = 1200,
):
    df = Counter()
    for text, _, _ in samples:
        for feat in set(extract_ngrams(text)):
            df[feat] += 1
    # Keep informative features: all word n-grams, and char n-grams that appear
    # at least twice or are from short/high-signal tokens.
    items = []
    for f, c in df.items():
        if f.startswith("w:"):
            keep = c >= 1
            score = (2, c)
        else:
            keep = c >= 2
            score = (1, c)
        if keep:
            items.append((score, f, c))
    # Prefer word features, then higher df; keep bounded size for browser export.
    items.sort(key=lambda x: (-x[0][0], -x[0][1], x[1]))
    items = items[:max_vocab]
    vocab = {f: idx for idx, (_, f, _) in enumerate(items)}
    n_docs = len(samples)
    idf = np.zeros(len(vocab), dtype=np.float32)
    for f, idx in vocab.items():
        idf[idx] = math.log((1.0 + n_docs) / (1.0 + df[f])) + 1.0
    return vocab, idf


def vectorize(
    samples: list[tuple[str, str, str]],
    vocab: dict[str, int],
    idf: np.ndarray,
    ctx_weight: float = 0.75,
) -> np.ndarray:
    v_dim = len(vocab)
    c_dim = len(CTX_INTENTS)
    ctx_map = {name: i for i, name in enumerate(CTX_INTENTS)}
    X = np.zeros((len(samples), v_dim + c_dim), dtype=np.float32)
    for row, (text, prev_intent, _) in enumerate(samples):
        counts = Counter(extract_ngrams(text))
        vec = np.zeros(v_dim, dtype=np.float32)
        for feat, tf in counts.items():
            idx = vocab.get(feat)
            if idx is not None:
                vec[idx] = (1.0 + math.log(tf)) * idf[idx]
        norm = float(np.linalg.norm(vec))
        if norm > 0:
            vec /= norm
        X[row, :v_dim] = vec
        c_idx = ctx_map.get(prev_intent, 0)
        X[row, v_dim + c_idx] = ctx_weight
    return X


class PersonaLinear(nn.Module):
    """Multinomial logistic regression (softmax classifier) trained with PyTorch.
    Linear model is small, stable on tiny data, and trivial to run in browser JS."""
    def __init__(self, in_dim: int, num_classes: int):
        super().__init__()
        self.fc = nn.Linear(in_dim, num_classes)

    def forward(self, x):
        return self.fc(x)


def build_dataset() -> list[tuple[str, str, str]]:
    samples = []
    for intent, texts in RAW_INTENT_EXAMPLES.items():
        for t in texts:
            samples.append((t, "none", intent))
    for t, prev_intent, intent in CONTEXTUAL_EXAMPLES:
        samples.append((t, prev_intent, intent))
    return samples


def train_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
    num_classes: int,
    epochs: int = 350,
    lr: float = 0.08,
    weight_decay: float = 2e-4,
):
    model = PersonaLinear(X_train.shape[1], num_classes)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.02)

    xt = torch.from_numpy(X_train)
    yt = torch.from_numpy(y_train).long()
    model.train()
    for _ in range(epochs):
        opt.zero_grad()
        logits = model(xt)
        loss = loss_fn(logits, yt)
        loss.backward()
        opt.step()
        sched.step()
    model.eval()
    return model


def evaluate_cv(samples: list[tuple[str, str, str]], intent_to_id: dict[str, int]):
    y_all = np.array([intent_to_id[intent] for _, _, intent in samples])
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    accs = []
    for fold, (tr_idx, va_idx) in enumerate(skf.split(samples, y_all), 1):
        tr_samples = [samples[i] for i in tr_idx]
        va_samples = [samples[i] for i in va_idx]
        vocab, idf = build_vocab(tr_samples, intent_to_id)
        X_tr = vectorize(tr_samples, vocab, idf)
        X_va = vectorize(va_samples, vocab, idf)
        model = train_model(X_tr, y_all[tr_idx], len(intent_to_id))
        with torch.no_grad():
            preds = model(torch.from_numpy(X_va)).argmax(dim=1).numpy()
        acc = float((preds == y_all[va_idx]).mean())
        accs.append(acc)
        print(f"Fold {fold} accuracy: {acc:.4f}")
    print(f"5-fold CV mean accuracy: {np.mean(accs):.4f} +/- {np.std(accs):.4f}")


def main():
    samples = build_dataset()
    intent_to_id = {name: i for i, name in enumerate(ALL_INTENTS)}
    print(f"Dataset: {len(samples)} samples across {len(ALL_INTENTS)} intents")

    evaluate_cv(samples, intent_to_id)

    vocab, idf = build_vocab(samples, intent_to_id)
    X_full = vectorize(samples, vocab, idf)
    y_full = np.array([intent_to_id[intent] for _, _, intent in samples])

    model = train_model(X_full, y_full, len(ALL_INTENTS), epochs=400)
    with torch.no_grad():
        logits = model(torch.from_numpy(X_full))
        probs = torch.softmax(logits, dim=1)
        preds = probs.argmax(dim=1).numpy()
        train_acc = float((preds == y_full).mean())
    print(f"Full-train accuracy: {train_acc:.4f}, input_dim={X_full.shape[1]}, vocab={len(vocab)}")

    # Export compact weights for pure-JS inference in the browser
    def rlist(arr, decimals=3):
        return np.round(arr, decimals).tolist()

    export = {
        "meta": {
            "framework": "pytorch",
            "architecture": "TFIDF(word 1-2 + char_wb 3-5, chi2<=700) + prev_intent_ctx -> Linear softmax (PyTorch)",
            "samples": len(samples),
            "intents": len(ALL_INTENTS),
            "ctx_weight": 0.75,
            "confidence_threshold": 0.28,
        },
        "intents": ALL_INTENTS,
        "ctx_intents": CTX_INTENTS,
        "vocab": [f for f, _ in sorted(vocab.items(), key=lambda kv: kv[1])],
        "idf": rlist(idf, 4),
        "weights": {
            "W": rlist(model.fc.weight.detach().numpy(), 3),
            "b": rlist(model.fc.bias.detach().numpy(), 3),
        },
    }
    out_path = Path("ai-persona-model.json")
    out_path.write_text(json.dumps(export, separators=(",", ":")), encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(f"Exported {out_path} ({size_kb:.1f} KB)")

    # Quick behavioral smoke test including unseen paraphrases and multi-turn context
    persona = json.loads(Path("ai-persona.json").read_text(encoding="utf-8"))
    responses = persona["intents"]

    def predict(text: str, prev_intent: str = "none"):
        X = vectorize([(text, prev_intent, "unknown")], vocab, idf)
        with torch.no_grad():
            p = torch.softmax(model(torch.from_numpy(X)), dim=1)[0].numpy()
        idx = int(np.argmax(p))
        return ALL_INTENTS[idx], float(p[idx])

    tests = [
        ("yo", "none"),
        ("What's your greatest strength?", "none"),
        ("what keeps you going when things get hard", "none"),
        ("What's you best skill?", "none"),
        ("favorite hobby", "none"),
        ("Do you love it?", "hobby"),
        ("Do you love your hobby", "none"),
        ("how tall are you?", "none"),
        ("height", "none"),
        ("What do you want to be", "none"),
        ("what's your dream job?", "none"),
        ("are u human?", "none"),
        ("what blood type?", "species"),
        ("any bible verse u live by?", "none"),
        ("do u have a gf", "none"),
        ("what is the capital of mars?", "none"),
    ]
    print("\n--- Smoke tests ---")
    for q, ctx in tests:
        intent, conf = predict(q, ctx)
        ans = responses.get(intent, "[fallback/projects]")
        print(f"[{ctx:10s}] {q!r:44s} -> {intent:14s} ({conf:.2f}) | {ans}")


if __name__ == "__main__":
    main()

from transformers import pipeline

# ---------------------------------------------------
# Load model once
# ---------------------------------------------------
emotion_classifier = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base"
)

# ---------------------------------------------------
# Safe truncate
# ---------------------------------------------------
def safe_truncate(text, max_chars=300):
    return text[:max_chars]

# ---------------------------------------------------
# Map raw emotions → 5-class system
# ---------------------------------------------------
def map_emotions(raw_scores):

    mapped = {
        "anger": 0.0,
        "sadness": 0.0,
        "joy": 0.0,
        "fear": 0.0,
        "neutral": 0.0
    }

    for item in raw_scores:
        label = item["label"].lower()
        score = item["score"]

        if label in ["anger", "disgust"]:
            mapped["anger"] += score
        elif label == "fear":
            mapped["fear"] += score
        elif label == "sadness":
            mapped["sadness"] += score
        elif label == "joy":
            mapped["joy"] += score
        elif label in ["neutral", "surprise"]:
            mapped["neutral"] += score

    return mapped

# ---------------------------------------------------
# Weight based on segment type
# ---------------------------------------------------
def apply_segment_weight(emotions, segment_type):

    weight = 1.0 if segment_type == "dialogue" else 0.7

    return {
        k: round(v * weight, 4)
        for k, v in emotions.items()
    }

# ---------------------------------------------------
# Main batch inference
# ---------------------------------------------------
def analyze_emotions_batch(segments, batch_size=8):

    results = []

    for i in range(0, len(segments), batch_size):

        batch = segments[i:i + batch_size]

        texts = [safe_truncate(seg["text"]) for seg in batch]

        try:
            raw_outputs = emotion_classifier(
                texts,
                truncation=True,
                top_k=None   # ✅ FIXED (replaces return_all_scores)
            )

            for seg, raw_scores in zip(batch, raw_outputs):

                mapped = map_emotions(raw_scores)

                weighted = apply_segment_weight(
                    mapped,
                    seg["type"]
                )

                results.append({
                    "text": seg["text"],
                    "type": seg["type"],
                    "emotions": weighted
                })

        except Exception as e:
            print(f"Batch failed: {e}")

    return results
import re
import spacy
import emotion_analyzer
from emotion_analyzer import analyze_emotions_batch

# ---------------------------------------------------
# Load spaCy
# ---------------------------------------------------

nlp = spacy.load("en_core_web_sm")

# ---------------------------------------------------
# Scene Splitter
# ---------------------------------------------------

def split_into_scenes(text):

    pattern = re.compile(
        r"^(INT\.|EXT\.|INT/EXT\.|EXT/INT\.).*$",
        re.MULTILINE
    )

    matches = list(pattern.finditer(text))

    scenes = []

    for i, match in enumerate(matches):

        start = match.start()

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        scene_title = match.group().strip()

        content = text[start:end].replace(scene_title, "", 1).strip()

        scenes.append({
            "scene_title": scene_title,
            "content": content
        })

    return scenes

# ---------------------------------------------------
# Advanced Script Parsing
# ---------------------------------------------------

def advanced_parse(scene_text):

    lines = scene_text.split("\n")

    parsed = []

    current_speaker = None

    buffer = []

    def flush_dialogue():

        nonlocal buffer, current_speaker

        if buffer and current_speaker:

            parsed.append({
                "type": "dialogue",
                "speaker": current_speaker,
                "text": " ".join(buffer).strip()
            })

        buffer = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # ---------------------------------------
        # Stage Directions
        # ---------------------------------------

        if re.match(r"^\(.*\)$|^\[.*\]$", line):

            flush_dialogue()

            parsed.append({
                "type": "stage_direction",
                "text": line
            })

            current_speaker = None

            continue

        # ---------------------------------------
        # CHARACTER NAME
        # ---------------------------------------

        if re.match(r"^[A-Z][A-Z\s]+$", line):

            flush_dialogue()

            current_speaker = line.strip()

            continue

        # ---------------------------------------
        # CHARACTER: dialogue
        # ---------------------------------------

        match = re.match(
            r"^([A-Z][A-Z\s]+):\s*(.*)",
            line
        )

        if match:

            flush_dialogue()

            current_speaker = match.group(1).strip()

            text = match.group(2).strip()

            if text:

                parsed.append({
                    "type": "dialogue",
                    "speaker": current_speaker,
                    "text": text
                })

            continue

        # ---------------------------------------
        # Dialogue continuation
        # ---------------------------------------

        if current_speaker:

            buffer.append(line)

        else:

            parsed.append({
                "type": "stage_direction",
                "text": line
            })

    flush_dialogue()

    return parsed

# ---------------------------------------------------
# Main Parser Pipeline
# ---------------------------------------------------

def parse_script_text(raw_text):

    scenes = split_into_scenes(raw_text)

    print("\n========== SCRIPT ANALYSIS START ==========\n")

    output = []

    for i, scene in enumerate(scenes, start=1):

        print(f"\n--- Scene {i}: {scene['scene_title']} ---\n")

        parsed = advanced_parse(scene["content"])

        # ---------------------------------------
        # Emotion Analysis
        # ---------------------------------------

        emotions = analyze_emotions_batch(parsed)

        # ---------------------------------------
        # Attach emotions
        # ---------------------------------------

        for j in range(len(parsed)):

            parsed[j]["emotions"] = emotions[j]["emotions"]

            # Debug output

            if parsed[j]["type"] == "dialogue":

                print(f"{parsed[j]['speaker']}: {parsed[j]['text']}")

            else:

                print(f"[STAGE]: {parsed[j]['text']}")

            print("→ Emotions:", parsed[j]["emotions"])
            print()

        output.append({
            "scene_id": i,
            "scene_title": scene["scene_title"],
            "content": parsed
        })

    print("\n========== SCRIPT ANALYSIS END ==========\n")
    

    return output
# python_backend/scene_selection.py

import os
import json

# === FUNCTION TO PROCESS SCRIPT FOLDER ===
def select_scene(script_folder=None, output_folder=None):
    """
    Processes all .txt scripts in script_folder and outputs JSON.
    Returns a summary dictionary: {filename: number of scenes}.
    """

    # Default folders if not provided
    SCRIPT_FOLDER = r"C:\Users\Admin\Desktop\FAST Sem 8\FYP-I\Scene Selection\Project_Dataset"
    OUTPUT_FOLDER = output_folder or r"C:\Users\Admin\Desktop\FAST Sem 8\FYP-I\scripts_json"

    # Create output folder if it doesn't exist
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Helper function to parse a single script
    def parse_script(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        scenes = []
        current_scene = None
        scene_counter = 0

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.lower().startswith("scene_heading:"):
                if current_scene:
                    scenes.append(current_scene)
                scene_counter += 1
                current_scene = {
                    "scene_number": scene_counter,
                    "scene_heading": line[len("scene_heading:"):].strip(),
                    "elements": []
                }
                continue

            if current_scene is None:
                scene_counter += 1
                current_scene = {
                    "scene_number": scene_counter,
                    "scene_heading": "Default Scene",
                    "elements": []
                }

            if line.lower().startswith("speaker_heading:"):
                current_scene["elements"].append({
                    "type": "speaker",
                    "content": line[len("speaker_heading:"):].strip()
                })
                continue

            if line.lower().startswith("dialog:"):
                current_scene["elements"].append({
                    "type": "dialog",
                    "content": line[len("dialog:"):].strip()
                })
                continue

            if line.lower().startswith("text:"):
                current_scene["elements"].append({
                    "type": "text",
                    "content": line[len("text:"):].strip()
                })
                continue

            current_scene["elements"].append({
                "type": "text",
                "content": line
            })

        if current_scene:
            scenes.append(current_scene)

        return scenes

    # === PROCESS ALL SCRIPTS ===
    summary = {}

    if not os.path.exists(SCRIPT_FOLDER):
        print(f"ERROR: Script folder does not exist: {SCRIPT_FOLDER}")
        return summary

    for filename in os.listdir(SCRIPT_FOLDER):
        if filename.endswith(".txt"):
            path = os.path.join(SCRIPT_FOLDER, filename)
            scenes = parse_script(path)
            json_filename = filename.rsplit(".txt", 1)[0] + ".json"
            output_path = os.path.join(OUTPUT_FOLDER, json_filename)
            with open(output_path, "w", encoding="utf-8") as out_f:
                json.dump(scenes, out_f, ensure_ascii=False, indent=2)
            summary[filename] = len(scenes)

    return summary


# Optional: allow running standalone
if __name__ == "__main__":
    summary = select_scene()
    print("Scene summary per script:")
    for script, count in summary.items():
        print(f"{script}: {count} scenes")
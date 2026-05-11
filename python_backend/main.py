# python_backend/main.py

from fastapi import FastAPI, HTTPException
import os
import json

app = FastAPI(title="AI Actor Script API")

# --------------------------
# CONFIGURATION
# --------------------------
SCRIPT_FOLDER = r"C:\Users\Admin\Desktop\FAST Sem 8\FYP-I\Scene Selection\Project_Dataset"
#SCRIPT_FOLDER = r"C:\Users\Admin\Desktop\FAST Sem 8\FYP-I\Project_Dataset"
OUTPUT_FOLDER = r"C:\Users\Admin\Desktop\FAST Sem 8\FYP-I\scripts_json"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# --------------------------
# HELPER FUNCTION: PARSE SCRIPT
# --------------------------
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

# --------------------------
# LOAD ALL SCRIPTS ON STARTUP
# --------------------------
scene_data = {}

if not os.path.exists(SCRIPT_FOLDER):
    print(f"ERROR: Script folder does not exist: {SCRIPT_FOLDER}")
else:
    for filename in os.listdir(SCRIPT_FOLDER):
        if filename.endswith(".txt"):
            path = os.path.join(SCRIPT_FOLDER, filename)
            scenes = parse_script(path)
            scene_data[filename] = scenes

            # Save to JSON (optional, can skip for speed)
            json_filename = filename.rsplit(".txt", 1)[0] + ".json"
            output_path = os.path.join(OUTPUT_FOLDER, json_filename)
            with open(output_path, "w", encoding="utf-8") as out_f:
                json.dump(scenes, out_f, ensure_ascii=False, indent=2)

print(f"Loaded {len(scene_data)} scripts into memory.")

# --------------------------
# API ENDPOINTS
# --------------------------
@app.get("/")
def home():
    return {"message": "AI Actor API is running"}

@app.get("/scene_summary")
def scene_summary():
    """Return number of scenes per script"""
    return {script: len(scenes) for script, scenes in scene_data.items()}

@app.get("/scene/{script_name}")
def get_scenes(script_name: str):
    """Return all scenes for a specific script"""
    if script_name not in scene_data:
        raise HTTPException(status_code=404, detail="Script not found")
    return scene_data[script_name]

@app.get("/scene/{script_name}/{scene_number}")
def get_scene(script_name: str, scene_number: int):
    """Return a single scene by number"""
    if script_name not in scene_data:
        raise HTTPException(status_code=404, detail="Script not found")
    scenes = scene_data[script_name]
    if scene_number < 1 or scene_number > len(scenes):
        raise HTTPException(status_code=404, detail="Scene number out of range")
    return scenes[scene_number - 1]

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specific origins like ["http://localhost:5500"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


import json
import os


def save_json(path, data):
    folder = os.path.dirname(path)
    if folder != "":
        os.makedirs(folder, exist_ok=True)

    tmp_path = path + ".tmp"
    file = open(tmp_path, "w", encoding="utf-8")
    json.dump(data, file, indent=2, ensure_ascii=False)
    file.close()

    os.replace(tmp_path, path)


def load_json(path, default):
    if not os.path.exists(path):
        save_json(path, default)
        return default

    file = open(path, "r", encoding="utf-8")
    try:
        data = json.load(file)
        file.close()
        return data
    except (json.JSONDecodeError, UnicodeDecodeError):
        file.close()
        broken_path = path + ".broken"
        os.replace(path, broken_path)
        print("Warning: file was damaged, saved as " + broken_path)
        save_json(path, default)
        return default

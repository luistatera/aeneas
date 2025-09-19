import json
import re

from aeneas.executetask import ExecuteTask
from aeneas.task import Task


PUNCTUATION_TRIM_REGEX = re.compile(r"^\W+|\W+$", re.UNICODE)


def _clean_lines(lines):
    cleaned = []
    for line in lines:
        stripped = PUNCTUATION_TRIM_REGEX.sub("", line)
        cleaned.append(stripped if stripped else line)
    return cleaned


def _clean_fragment(fragment):
    fragment["lines"] = _clean_lines(fragment.get("lines", []))
    for child in fragment.get("children", []):
        _clean_fragment(child)

# Set up task with more granular (word-level) German config
task = Task(
    config_string=(
        "task_language=deu|"
        "is_text_type=mplain|"
        "os_task_file_format=json|"
        "os_task_file_levels=3|"
        "task_adjust_boundary_algorithm=beforenext|"
        "task_adjust_boundary_beforenext_value=0.100"
    )
)

task.audio_file_path_absolute = "audio.mp3"
task.text_file_path_absolute = "text.txt"
task.sync_map_file_path_absolute = "timestamps.json"

# Run alignment
ExecuteTask(task).execute()
task.output_sync_map_file()

with open(task.sync_map_file_path_absolute, "r", encoding="utf-8") as infile:
    sync_map = json.load(infile)

for fragment in sync_map.get("fragments", []):
    _clean_fragment(fragment)

with open(task.sync_map_file_path_absolute, "w", encoding="utf-8") as outfile:
    json.dump(sync_map, outfile, ensure_ascii=False, indent=1)

print("Done. Output saved to timestamps.json")

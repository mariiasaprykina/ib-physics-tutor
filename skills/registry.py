import json
from pathlib import Path
from functools import lru_cache

REGISTRY_PATH = Path(__file__).parent / "registry.json"


@lru_cache(maxsize=1)
def get_registry():
    return json.loads(
        REGISTRY_PATH.read_text(encoding="utf-8")
    )


def get_skill(skill_id):
    return get_registry().get(skill_id)


def find_skill_id(category_id, module, title):

    for skill_id, skill in get_registry().items():

        if (
            skill["category_id"] == category_id
            and skill["module"] == module
            and skill["title"] == title
        ):
            return skill_id

    return None

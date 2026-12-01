ALLOWED_BLOCKS = {
    "text",
    "definition",
    "formula",
    "example",
    "note",
    "warning",
    "application",
    "limitation"
}


def build_learning_context(data):

    sections = []

    for section in data.get("sections", []):

        blocks = []

        for block in section.get("blocks", []):

            if block.get("type") not in ALLOWED_BLOCKS:
                continue

            blocks.append({
                "type": block["type"],
                "content": block.get("content", "")
            })

        sections.append({
            "title": section["title"],
            "blocks": blocks
        })

    return {
        "mode": "learn",
        "skill_id": data["skill_id"],
        "title": data["title"],
        "objectives": data.get("objectives", []),
        "sections": sections,
        "review_status": data.get(
            "review_status", "unknown"
        )
    }

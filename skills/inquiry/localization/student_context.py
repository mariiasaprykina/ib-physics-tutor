def extract_student_question(messages):

    for message in reversed(messages):

        if not isinstance(message, dict):
            continue

        if message.get("role") != "user":
            continue

        content = message.get("content", "")

        if isinstance(content, str) and content.strip():
            return content.strip()

    return ""


def extract_physics_topic(context):

    parts = []

    for key in (
        "topic",
        "topic_name",
        "title",
        "skill_title",
        "task_title",
        "description",
        "question",
        "experiment_title",
        "model"
    ):

        value = context.get(key)

        if isinstance(value, str) and value.strip():
            parts.append(value.strip())

    return "\n".join(parts)[:4000]


def build_terminology_query(
    context,
    messages,
    draft=""
):

    question = extract_student_question(messages)
    topic = extract_physics_topic(context)

    parts = [
        question,
        draft[:2000]
    ]

    return {
        "question": "\n".join(
            part for part in parts if part
        ),
        "topic": topic
    }

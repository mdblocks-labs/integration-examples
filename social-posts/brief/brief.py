"""brief.py — the week's notes as the text Claude drafts from."""


def run(notes):
    text = notes.decode().strip()
    if not text:
        raise ValueError("this week's notes are empty")
    return {"document": text}

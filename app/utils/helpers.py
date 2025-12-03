def clean_text(text):
    if text:
        return text.replace("\n", " ").strip()
    return text

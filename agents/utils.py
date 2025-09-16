from re import sub, DOTALL

def remove_think_tags(content: str, tag: str = "think"):
    return sub(f"<{tag}>(.*)</{tag}>", "", content, flags=DOTALL)
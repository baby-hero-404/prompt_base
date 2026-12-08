"""One way to find the YAML frontmatter block of a SKILL.md or agent file (no YAML dependency)."""
import re

FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)


def split_frontmatter(content: str):
    """Text between the opening and closing `---` lines, or None when there is no closed block.
    A `---` inside a value is not a delimiter: only a line made of `---` closes the block."""
    match = FRONTMATTER.match(content)
    return match.group(1) if match else None


def body_after_frontmatter(content: str) -> str:
    match = FRONTMATTER.match(content)
    return content[match.end():] if match else content

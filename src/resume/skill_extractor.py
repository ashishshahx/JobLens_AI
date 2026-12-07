"""Curated skill dictionary and boundary-aware skill extraction."""

from __future__ import annotations

import re

# Canonical skill name -> tuple of normalized matching aliases.
SKILL_DICTIONARY: dict[str, tuple[str, ...]] = {
    "Python": ("python",),
    "Java": ("java",),
    "JavaScript": ("javascript", "js"),
    "TypeScript": ("typescript", "ts"),
    "C++": ("c++",),
    "C#": ("c#", "c-sharp"),
    "Go": ("golang",),
    "Rust": ("rust",),
    "SQL": ("sql",),
    "PostgreSQL": ("postgresql", "postgres"),
    "MySQL": ("mysql",),
    "SQLite": ("sqlite", "sqlite3"),
    "MongoDB": ("mongodb", "mongo"),
    "Redis": ("redis",),
    "HTML": ("html", "html5"),
    "CSS": ("css", "css3"),
    "React": ("react", "reactjs", "react.js"),
    "Next.js": ("next.js", "nextjs"),
    "Node.js": ("node.js", "nodejs"),
    "Django": ("django",),
    "Flask": ("flask",),
    "FastAPI": ("fastapi",),
    "Streamlit": ("streamlit",),
    "Spring Boot": ("spring boot", "springboot"),
    "Pandas": ("pandas",),
    "NumPy": ("numpy",),
    "Scikit-learn": ("scikit-learn", "sklearn"),
    "PyTorch": ("pytorch",),
    "TensorFlow": ("tensorflow",),
    "Plotly": ("plotly",),
    "Matplotlib": ("matplotlib",),
    "Power BI": ("power bi", "powerbi"),
    "Tableau": ("tableau",),
    "Excel": ("excel", "ms excel", "microsoft excel"),
    "Git": ("git",),
    "GitHub": ("github",),
    "Docker": ("docker",),
    "Kubernetes": ("kubernetes", "k8s"),
    "AWS": ("aws", "amazon web services"),
    "Azure": ("azure", "microsoft azure"),
    "GCP": ("gcp", "google cloud", "google cloud platform"),
    "Linux": ("linux",),
    "REST API": ("rest api", "restful api", "rest apis", "restful apis"),
    "GraphQL": ("graphql",),
    "CI/CD": ("ci/cd", "ci cd"),
    "Pytest": ("pytest",),
    "Unit Testing": ("unit testing", "unit tests"),
    "Machine Learning": ("machine learning",),
    "Deep Learning": ("deep learning",),
    "NLP": ("nlp", "natural language processing"),
    "Data Analysis": ("data analysis", "data analytics"),
    "Agile": ("agile", "scrum"),
}

_BOUNDARY_LEFT = r"(?<![A-Za-z0-9_+#])"
_BOUNDARY_RIGHT = r"(?![A-Za-z0-9_+#])"


def _compile_skill_patterns() -> list[tuple[str, re.Pattern[str]]]:
    compiled: list[tuple[str, re.Pattern[str]]] = []
    for canonical, aliases in SKILL_DICTIONARY.items():
        escaped = [re.escape(alias) for alias in aliases]
        pattern = re.compile(
            f"{_BOUNDARY_LEFT}(?:{'|'.join(escaped)}){_BOUNDARY_RIGHT}",
            re.IGNORECASE,
        )
        compiled.append((canonical, pattern))
    return compiled


_SKILL_PATTERNS = _compile_skill_patterns()


def normalize_skill_name(raw_skill: str) -> str:
    """Map a skill alias to its canonical dictionary name if known."""
    cleaned = raw_skill.strip().lower()
    if not cleaned:
        return ""
    for canonical, aliases in SKILL_DICTIONARY.items():
        if cleaned == canonical.lower() or cleaned in aliases:
            return canonical
    return raw_skill.strip()


def extract_skills(text: str) -> list[str]:
    """Extract deduplicated, normalized skills from text using word/token boundaries."""
    if not text or not text.strip():
        return []

    found: list[str] = []
    for canonical, pattern in _SKILL_PATTERNS:
        if pattern.search(text):
            found.append(canonical)
    return sorted(set(found))

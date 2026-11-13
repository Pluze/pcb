"""Discover independent saved designs in standalone or project/version directories."""
from pathlib import Path


def discover(designs_root, selected=None):
    root = Path(designs_root)
    if not root.is_dir():
        raise ValueError("missing Designs directory")
    paths = sorted({p.parent for pattern in ("*/*.kicad_pcb", "*/*/*.kicad_pcb")
                    for p in root.glob(pattern)
                    if p.resolve().is_relative_to(root.resolve())
                    and p.stem == p.parent.name and p.parent.name not in
                    {"variants", "panels", "fabrication", "assets", ".work"}
                    and all(not part.startswith(".") for part in p.relative_to(root).parts)})
    if not selected:
        return paths
    result = set()
    for name in selected:
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or name in {"", "."}:
            raise ValueError("design must be a name or Project/Version under Designs")
        matches = [p for p in paths if p.relative_to(root).as_posix() == name]
        if not matches and len(relative.parts) == 1:
            matches = [p for p in paths if p.name == name]
        if not matches:
            raise ValueError(f"unknown design: {name}")
        if len(matches) > 1:
            raise ValueError(f"ambiguous design: {name}; use Project/Version")
        result.update(matches)
    return sorted(result)

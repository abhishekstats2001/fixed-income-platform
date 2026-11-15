"""Package only this project's source, public samples and verification artifacts."""

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import shutil
import zipfile


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--release-date", type=date.fromisoformat, required=True)
    parser.add_argument("--include-history", action="store_true")
    parser.add_argument("--include-curves", action="store_true")
    parser.add_argument("--include-completion", action="store_true")
    args = parser.parse_args()
    milestone = "M1_M2_Validated" if args.include_completion else ("M2" if args.include_curves else "M1")
    name = f"Fixed_Income_Platform_{milestone}_{args.release_date.isoformat()}"
    target = root / "dist" / name
    if target.exists():
        raise FileExistsError(f"Release staging directory already exists: {target}")
    target.mkdir(parents=True)
    filenames = ["README.md", "pyproject.toml", "requirements-lock.txt", "requirements-notebooks-lock.txt", ".gitignore", ".gitattributes", ".env.example", "compose.yaml"]
    directories = ["src", "tests", "config", "sql", "docs", "scripts", "notebooks", ".github", "data/examples"]
    files = [root / name for name in filenames]
    for directory in directories:
        files.extend(path for path in (root / directory).rglob("*")
                     if path.is_file() and not any(part == "__pycache__" or part.endswith(".egg-info") for part in path.parts))
    files.append(root / "artifacts/test-results.xml")  # Initial increment evidence.
    evidence_directories = ["artifacts/demo_1b67386c", "artifacts/live_fetch"]
    if args.include_history:
        files.append(root / "artifacts/test-results-2026-11-15.xml")
        evidence_directories.extend(["data/history", "data/reference", "artifacts/history_audit"])
    if args.include_curves:
        files.append(root / "artifacts/test-results-m2-2026-11-15.xml")
        evidence_directories.append("artifacts/curve_demo_m2_2026-11-15")
    if args.include_completion:
        evidence_directories.extend(["artifacts/completion", "data/operations"])
    for directory in evidence_directories:
        files.extend(path for path in (root / directory).rglob("*") if path.is_file())
    manifest = []
    for source in sorted(files):
        relative = source.relative_to(root)
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        manifest.append({"path": relative.as_posix(), "bytes": destination.stat().st_size,
                         "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()})
    (target / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    archive = root / "dist" / f"{name}.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as output:
        for file in sorted(target.rglob("*")):
            if file.is_file():
                output.write(file, Path(name) / file.relative_to(target))
    with zipfile.ZipFile(archive) as output:
        assert output.testzip() is None
    print(json.dumps({"folder": str(target), "archive": str(archive), "files": len(manifest) + 1,
                      "archive_bytes": archive.stat().st_size,
                      "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()

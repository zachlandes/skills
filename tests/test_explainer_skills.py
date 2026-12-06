"""Intent: verify that explainer-core, plan-explainer, and pr-explainer follow the repository's
skill-package layout, README index and install conventions, and public-repository leak boundaries."""

from pathlib import Path
import re
import stat

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
README_PATH = REPO_ROOT / "README.md"
EXPLAINER_SKILLS = ("explainer-core", "plan-explainer", "pr-explainer")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEADING_RE = re.compile(r"^##\s+([A-Za-z0-9][A-Za-z0-9_-]*)\s*$", re.MULTILINE)
INSTALL_RE = re.compile(r"npx\s+skills\s+add\s+zachlandes/skills\s+--skill\s+([A-Za-z0-9_-]+)")

LEAK_PATTERNS = (
    ("api-key", re.compile(r"\bsk-[A-Za-z0-9_-]{10,}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{10,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer-token", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{10,}\b")),
    ("local-unix-path", re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9._-]+")),
    ("local-windows-path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+")),
    ("home-dotdir-path", re.compile(r"~/(?:\.claude|\.config|\.ssh|\.aws)/")),
    ("email-address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("external-url", re.compile(r"https?://\S+")),
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse leading YAML frontmatter with standard key: value fields without external dependencies."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing opening YAML frontmatter delimiter")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("missing closing YAML frontmatter delimiter")

    fields: dict[str, str] = {}
    current_key: str | None = None
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0].isspace() and current_key is not None:
            fields[current_key] = f"{fields[current_key]} {raw.strip()}".strip()
            continue
        if ":" not in raw:
            raise ValueError(f"malformed frontmatter line: {raw!r}")
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        fields[key] = val
        current_key = key

    body = "\n".join(lines[end_idx + 1 :]).strip()
    return fields, body


def parse_skill_package(skill_dir: Path) -> dict[str, object]:
    if not skill_dir.exists() or not skill_dir.is_dir() or skill_dir.is_symlink():
        raise ValueError(f"{skill_dir} must be a real directory")
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists() or skill_md.is_symlink() or not skill_md.is_file():
        raise ValueError(f"{skill_md} must be a regular non-symlink file")
    if stat.S_IMODE(skill_md.stat().st_mode) & 0o111:
        raise ValueError(f"{skill_md} must not be executable")

    fields, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name or not SLUG_RE.match(name):
        raise ValueError(f"{skill_md} has invalid skill name {name!r}")
    if name != skill_dir.name:
        raise ValueError(f"{skill_md} name {name!r} does not match directory {skill_dir.name!r}")
    if not description:
        raise ValueError(f"{skill_md} must have a non-empty description")
    if not body:
        raise ValueError(f"{skill_md} must have a non-empty markdown body")

    return {"name": name, "description": description, "body": body, "path": skill_md}


def parse_readme_skills(readme_path: Path) -> tuple[set[str], set[str]]:
    text = readme_path.read_text(encoding="utf-8")
    sections = {h for h in HEADING_RE.findall(text) if h.lower() != "license"}
    installs = set(INSTALL_RE.findall(text))
    return sections, installs


def validate_readme_against_skills(readme_path: Path, skills_root: Path) -> list[str]:
    shipped = {p.name for p in skills_root.iterdir() if p.is_dir() and not p.name.startswith(".")}
    sections, installs = parse_readme_skills(readme_path)
    errors: list[str] = []
    for missing_section in sorted(shipped - sections):
        errors.append(f"README missing section for skill {missing_section}")
    for missing_install in sorted(shipped - installs):
        errors.append(f"README missing install command for skill {missing_install}")
    for unknown_install in sorted(installs - shipped):
        errors.append(f"README install command references nonexistent skill {unknown_install}")
    for unknown_section in sorted(sections - shipped):
        errors.append(f"README section references nonexistent skill {unknown_section}")
    return errors


def scan_public_skill_text(text: str) -> list[str]:
    findings: list[str] = []
    for kind, pattern in LEAK_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(f"{kind}: {match.group(0)}")
    return findings


def test_explainer_skills_follow_package_contract():
    packages = {
        p.name: parse_skill_package(p)
        for p in sorted(SKILLS_ROOT.iterdir())
        if p.is_dir() and not p.name.startswith(".")
    }
    for name in EXPLAINER_SKILLS:
        assert name in packages, f"missing skill directory skills/{name}"

    core_body = str(packages["explainer-core"]["body"])
    plan_body = str(packages["plan-explainer"]["body"])
    pr_body = str(packages["pr-explainer"]["body"])
    assert "`plan-explainer`" in core_body and "`pr-explainer`" in core_body
    assert "`explainer-core`" in plan_body and "`explainer-core`" in pr_body


def test_readme_indexes_all_shipped_skills():
    errors = validate_readme_against_skills(README_PATH, SKILLS_ROOT)
    assert errors == []
    sections, installs = parse_readme_skills(README_PATH)
    assert set(EXPLAINER_SKILLS) <= sections
    assert set(EXPLAINER_SKILLS) <= installs


def test_explainer_skills_pass_public_safety_scan():
    for name in EXPLAINER_SKILLS:
        skill_dir = SKILLS_ROOT / name
        files = sorted(skill_dir.rglob("*"))
        assert files == [skill_dir / "SKILL.md"], f"unexpected entries under skills/{name}: {files}"
        for path in files:
            assert not path.is_symlink()
            findings = scan_public_skill_text(path.read_text(encoding="utf-8"))
            assert findings == [], f"{path} failed public safety scan: {findings}"


def test_validators_reject_broken_packages_stale_readme_and_leaks(tmp_path):
    bad_name = tmp_path / "wrong-folder"
    bad_name.mkdir()
    (bad_name / "SKILL.md").write_text("---\nname: other-name\ndescription: x\n---\n\n# body\n", encoding="utf-8")
    with pytest.raises(ValueError, match="does not match directory"):
        parse_skill_package(bad_name)

    symlink_dir = tmp_path / "sym-skill"
    symlink_dir.mkdir()
    target = tmp_path / "real.md"
    target.write_text("---\nname: sym-skill\ndescription: x\n---\n\n# body\n", encoding="utf-8")
    (symlink_dir / "SKILL.md").symlink_to(target)
    with pytest.raises(ValueError, match="non-symlink"):
        parse_skill_package(symlink_dir)

    exec_dir = tmp_path / "exec-skill"
    exec_dir.mkdir()
    exec_md = exec_dir / "SKILL.md"
    exec_md.write_text("---\nname: exec-skill\ndescription: x\n---\n\n# body\n", encoding="utf-8")
    exec_md.chmod(0o755)
    with pytest.raises(ValueError, match="not be executable"):
        parse_skill_package(exec_dir)

    skills_root = tmp_path / "skills"
    (skills_root / "alpha-skill").mkdir(parents=True)
    readme = tmp_path / "README.md"
    readme.write_text("## ghost-skill\n\n```sh\nnpx skills add zachlandes/skills --skill ghost-skill\n```\n", encoding="utf-8")
    readme_errors = validate_readme_against_skills(readme, skills_root)
    assert any("missing section for skill alpha-skill" in e for e in readme_errors)
    assert any("nonexistent skill ghost-skill" in e for e in readme_errors)

    leaked = "\n".join([
        "key " + "sk-" + "example0123456789",
        "gh " + "ghp_" + "0123456789abcdef",
        "aws " + "AKIA" + "0123456789ABCDEF",
        "-----BEGIN " + "RSA PRIVATE KEY-----",
        "auth " + "Bearer " + "exampletoken1234",
        "unix /Users/example/work/secret",
        r"win C:\Users\example\work\secret",
        "cfg ~/.claude/CLAUDE.md",
        "mail person@example.com",
        "cdn https://cdn.example.com/lib.js",
    ])
    found_kinds = {item.split(":", 1)[0] for item in scan_public_skill_text(leaked)}
    assert found_kinds == {
        "api-key",
        "github-token",
        "aws-access-key",
        "private-key-block",
        "bearer-token",
        "local-unix-path",
        "local-windows-path",
        "home-dotdir-path",
        "email-address",
        "external-url",
    }

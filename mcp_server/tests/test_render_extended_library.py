"""scripts/render-extended-library.py writes the plugin's index of what it leaves out.

The Claude plugin does not bundle the references of ``library/references/``. Beside
``SKILL.md`` it carries ``extended-library.md``: the list of those files and one line
per pattern of the per-service catalogues, so that a session which cannot fetch a
catalogue still knows which patterns exist. The file is generated; these tests pin what
the generator reads, what it refuses, and that ``--check`` notices a stale index.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "render-extended-library.py"

FRONTMATTER = '---\nname: {name}\nfcp_capability: "Usage Optimization"\n---\n\n'
FOOTER = "\n---\n\n> *Cloud FinOps Skill by OptimNow - CC BY-SA 4.0.*\n"


def _pattern(title: str, service: str) -> str:
    return (
        f"**{title}**\n"
        f"Service: {service} | Type: Unused Resource\n\n"
        "What goes wrong, in a sentence.\n\n"
        "- A remediation\n\n"
    )


COMPUTE = (
    FRONTMATTER.format(name="finops-aws-patterns-compute")
    + "# AWS Optimization Patterns: Compute\n\n"
    + "## Compute Optimization Patterns (2)\n\n"
    + _pattern("Idle Emr Cluster", "AWS EMR")
    + _pattern("Inactive Workspace", "AWS WorkSpaces")
    + "## Spot interruption billing\n\nProse, with **a bold phrase** that is no pattern.\n"
    + FOOTER
)
AZURE = (
    FRONTMATTER.format(name="finops-azure-patterns")
    + "# Azure Optimization Pattern Catalogue\n\n"
    + "## Azure Optimization Patterns\n\n"
    + "### Storage Optimization Patterns (1)\n\n"
    + _pattern("Unattached Managed Disk", "Azure Managed Disks")
    + FOOTER
)
GUIDE = (
    FRONTMATTER.format(name="finops-oci")
    + "# FinOps on OCI\n\n## OCI cost data foundations\n\nProse.\n"
    + FOOTER
)


@pytest.fixture()
def renderer(tmp_path, monkeypatch):
    # Registered before it runs: a dataclass looks its own module up in sys.modules.
    name = "render_extended_library_under_test"
    spec = importlib.util.spec_from_file_location(name, SCRIPT)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)

    library = tmp_path / "library" / "references"
    library.mkdir(parents=True)
    output = tmp_path / "plugins" / "cloud-finops" / "skills" / "cloud-finops" / "extended-library.md"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(module, "LIBRARY", library)
    monkeypatch.setattr(module, "OUTPUT", output)
    return module


def _write(module, **files: str) -> None:
    for name, text in files.items():
        (module.LIBRARY / f"{name}.md").write_text(text, encoding="utf-8")


def test_every_file_is_listed_and_every_pattern_has_one_line(renderer):
    _write(
        renderer,
        **{"finops-aws-patterns-compute": COMPUTE, "finops-azure-patterns": AZURE, "finops-oci": GUIDE},
    )

    text = renderer.render()

    assert "## The files (3)" in text
    assert "| `finops-oci.md` | FinOps on OCI |" in text
    assert "## Pattern index (3)" in text
    assert (
        '### AWS compute (2): `finops-aws-patterns-compute.md`, '
        'section "Compute Optimization Patterns"' in text
    )
    # The provider prefix goes: the list already sits under its provider.
    assert "- Idle Emr Cluster (EMR)" in text
    assert "- Inactive Workspace (WorkSpaces)" in text
    assert '### Azure storage (1): `finops-azure-patterns.md`' in text
    assert "- Unattached Managed Disk (Managed Disks)" in text
    # The other sections of a catalogue are named; a heading that only introduces
    # the groups, and the sections of a guide that holds no pattern, are not.
    assert 'Also in `finops-aws-patterns-compute.md`: "Spot interruption billing".' in text
    assert "Azure Optimization Patterns\"" not in text
    assert "OCI cost data foundations" not in text
    assert "a bold phrase" not in text


def test_aws_families_come_in_reading_order_not_alphabetical(renderer):
    storage = COMPUTE.replace("compute", "storage").replace("Compute", "Storage")
    databases = COMPUTE.replace("compute", "databases").replace("Compute", "Databases")
    _write(
        renderer,
        **{
            "finops-aws-patterns-databases": databases,
            "finops-aws-patterns-storage": storage,
            "finops-aws-patterns-compute": COMPUTE,
        },
    )

    text = renderer.render()

    assert text.index("### AWS compute") < text.index("### AWS storage") < text.index("### AWS databases")


def test_a_heading_with_the_wrong_count_is_refused(renderer):
    _write(renderer, **{"finops-aws-patterns-compute": COMPUTE.replace("Patterns (2)", "Patterns (3)")})

    with pytest.raises(renderer.SourceError, match=r"\(3\)' but 2 pattern"):
        renderer.render()


def test_the_aws_family_table_must_agree_with_the_files(renderer):
    table = (
        FRONTMATTER.format(name="finops-aws-patterns")
        + "# AWS Optimization Pattern Catalogue\n\n## The family files\n\n"
        + "| File | Covers | Patterns |\n|---|---|---|\n"
        + "| `finops-aws-patterns-compute.md` | EC2, EMR | 5 |\n"
        + FOOTER
    )
    _write(renderer, **{"finops-aws-patterns-compute": COMPUTE, "finops-aws-patterns": table})

    with pytest.raises(renderer.SourceError, match="gives 5 patterns .* holds 2"):
        renderer.render()


def test_a_pattern_outside_a_counted_heading_is_refused(renderer):
    stray = COMPUTE.replace(
        "## Spot interruption billing\n\n",
        "## Spot interruption billing\n\n" + _pattern("Stray Pattern", "AWS EC2"),
    )
    _write(renderer, **{"finops-aws-patterns-compute": stray})

    with pytest.raises(renderer.SourceError, match="Stray Pattern"):
        renderer.render()


def test_check_passes_in_sync_and_fails_when_stale(renderer, capsys):
    _write(renderer, **{"finops-aws-patterns-compute": COMPUTE})
    script = str(SCRIPT)

    assert renderer.main([script, "--check"]) == 1  # no index yet
    assert not renderer.OUTPUT.exists()  # --check writes nothing
    assert renderer.main([script]) == 0
    assert renderer.main([script, "--check"]) == 0

    # A Windows checkout holds the file with CRLF: still in sync.
    renderer.OUTPUT.write_bytes(renderer.OUTPUT.read_bytes().replace(b"\n", b"\r\n"))
    assert renderer.main([script, "--check"]) == 0

    # A reference moves to the library: the index is stale until rendered again.
    _write(renderer, **{"finops-oci": GUIDE})
    assert renderer.main([script, "--check"]) == 1
    assert "stale" in capsys.readouterr().err


def test_an_unreadable_source_exits_2(renderer, capsys):
    _write(renderer, **{"finops-oci": "# No frontmatter\n"})

    assert renderer.main([str(SCRIPT), "--check"]) == 2
    assert "no YAML frontmatter" in capsys.readouterr().err

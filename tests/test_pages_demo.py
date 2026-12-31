from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_github_pages_demo_is_static_and_complete():
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "Demo online estática" in html
    assert "POL-001" in html and "can_approve" in html
    assert "awaiting_approval" in html and "supervisor.demo" in html
    assert "fetch(" not in html  # Pages: sem backend, fluxo fictício no navegador
    assert (ROOT / "docs" / ".nojekyll").exists()


def test_readme_links_online_demo():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "https://pabloperezdev.github.io/process-automation-ai-agent/" in readme

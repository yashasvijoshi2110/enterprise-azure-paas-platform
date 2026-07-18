import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("portal_app", ROOT / "app.py")
portal_app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(portal_app)


def test_home_page_renders_portal_content_and_stylesheet():
    client = portal_app.app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Enterprise Cloud Support Portal" in html
    assert "Application status: Healthy" in html
    assert "Create support tickets" in html
    assert 'href="/static/style.css"' in html

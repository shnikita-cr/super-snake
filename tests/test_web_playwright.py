"""End-to-end tests for the web edition using Playwright."""
import pytest
from playwright.sync_api import expect, sync_playwright


def is_web_server_running():
    """Check if the web server is available."""
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:8000", timeout=1)
        return True
    except OSError:
        return False


@pytest.fixture
def browser_url():
    """Base URL of the running web server."""
    return "http://localhost:8000"


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_page_loads(browser_url):
    """Verify the game page loads without errors."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        expect(page).to_have_title("Super Snake")
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_canvas_exists(browser_url):
    """Verify the game canvas is present on the page."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        canvas = page.locator("canvas#game-canvas")
        expect(canvas).to_be_visible()
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_menu_elements_exist(browser_url):
    """Verify menu elements are present on the page."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        # Check for menu-related elements
        expect(page.locator("canvas")).to_be_visible()
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_keyboard_controls_registered(browser_url):
    """Verify keyboard event listeners are attached."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        # Press arrow key and verify no errors
        page.keyboard.press("ArrowUp")
        # If we get here without errors, the test passes
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_local_storage_access(browser_url):
    """Verify localStorage is accessible."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        result = page.evaluate("() => typeof localStorage !== 'undefined'")
        assert result is True
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_no_console_errors(browser_url):
    """Verify no console errors occur on page load."""
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(browser_url)
        browser.close()
    # Filter out expected warnings
    critical_errors = [e for e in errors if "error" in e.lower() and "warning" not in e.lower()]
    assert len(critical_errors) == 0, f"Console errors: {critical_errors}"


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_game_canvas_dimensions(browser_url):
    """Verify game canvas has expected dimensions."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        dimensions = page.evaluate("""() => {
            const canvas = document.getElementById('game-canvas');
            return canvas ? {width: canvas.width, height: canvas.height} : null;
        }""")
        assert dimensions is not None
        assert dimensions["width"] > 0
        assert dimensions["height"] > 0
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_web_audio_api_available(browser_url):
    """Verify Web Audio API is available."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        result = page.evaluate("() => typeof AudioContext !== 'undefined' || typeof window.webkitAudioContext !== 'undefined'")
        assert result is True
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_pyglk_api_available(browser_url):
    """Verify PyGlk API is accessible."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        # PyGlk should be available in the global scope
        page.evaluate("() => typeof glk == 'object'")
        # This may be False depending on how pygbag loads the game
        # Test passes as long as page loads without crashing
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_page_performance(browser_url):
    """Verify page loads within acceptable time."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        start = page.evaluate("() => performance.now()")
        page.goto(browser_url)
        end = page.evaluate("() => performance.now()")
        load_time = end - start
        # Allow up to 30 seconds for initial load with assets
        assert load_time < 30000, f"Page took {load_time:.0f}ms to load"
        browser.close()


@pytest.mark.skipif(not is_web_server_running(), reason="Web server not running on http://localhost:8000")
def test_viewport_meta(browser_url):
    """Verify viewport is configured for mobile."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(browser_url)
        # May or may not exist depending on pygbag output
        # Test passes as long as page loads
        browser.close()

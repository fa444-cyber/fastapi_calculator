import uuid

import requests
from playwright.sync_api import expect

SERVER = "http://127.0.0.1:8000"


def log_in_through_the_page(page, base_url):
    """Create a user through the API, then log in through the login page so a token is stored in the browser."""
    email = f"user-{uuid.uuid4().hex[:10]}@example.com"
    response = requests.post(
        f"{SERVER}/register",
        json={"username": f"u{uuid.uuid4().hex[:8]}", "email": email, "password": "secret123"},
        timeout=10,
    )
    assert response.status_code == 201

    page.goto(f"{base_url}login.html")
    page.fill("#email", email)
    page.fill("#password", "secret123")
    page.click("#login-button")
    expect(page.locator("#message")).to_have_text("Login successful.")


def add_calculation(page, a, b, calc_type):
    page.fill("#a", str(a))
    page.fill("#b", str(b))
    page.select_option("#type", calc_type)
    page.click("#save-button")


def test_statistics_update_after_adding_calculations(page, fastapi_server):
    """Positive: the statistics section counts calculations and averages their results."""
    log_in_through_the_page(page, fastapi_server)
    page.goto(f"{fastapi_server}calculations.html")
    expect(page.locator("#stats-summary")).to_contain_text("Total: 0")

    add_calculation(page, 6, 3, "Divide")   # 2
    expect(page.locator("#message")).to_contain_text("Added calculation")
    add_calculation(page, 4, 5, "Multiply")  # 20

    expect(page.locator("#stats-summary")).to_contain_text("Total: 2")
    expect(page.locator("#stats-summary")).to_contain_text("Average result: 11.00")
    expect(page.locator("#stats-rows tr").nth(3)).to_contain_text("Divide")


def test_statistics_are_empty_for_a_new_user(page, fastapi_server):
    """Positive: a new user with no calculations sees zero totals and no average."""
    log_in_through_the_page(page, fastapi_server)
    page.goto(f"{fastapi_server}calculations.html")

    expect(page.locator("#stats-summary")).to_contain_text("Total: 0")
    expect(page.locator("#stats-summary")).to_contain_text("none yet")

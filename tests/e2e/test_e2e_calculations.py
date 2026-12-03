import uuid

import pytest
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


def open_calculations(page, base_url):
    page.goto(f"{base_url}calculations.html")


def add_calculation(page, a, b, calc_type):
    page.fill("#a", str(a))
    page.fill("#b", str(b))
    page.select_option("#type", calc_type)
    page.click("#save-button")


@pytest.mark.e2e
def test_add_calculation_shows_it_in_the_list(page, fastapi_server):
    """Positive: adding a calculation shows the result and the new row in the list."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)

    add_calculation(page, 6, 3, "Divide")

    expect(page.locator("#message")).to_contain_text("Added calculation")
    expect(page.locator("#calc-rows tr")).to_have_count(1)
    expect(page.locator("#calc-rows tr").first).to_contain_text("Divide")
    expect(page.locator("#calc-rows tr").first).to_contain_text("2")


@pytest.mark.e2e
def test_read_calculation_by_id(page, fastapi_server):
    """Positive: reading a calculation by its ID shows its operands and result."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)
    add_calculation(page, 4, 5, "Multiply")
    expect(page.locator("#calc-rows tr")).to_have_count(1)

    calc_id = page.locator("#calc-rows tr td").first.inner_text()
    page.fill("#read-id", calc_id)
    page.click("#read-button")

    expect(page.locator("#read-result")).to_contain_text("= 20")


@pytest.mark.e2e
def test_edit_calculation_updates_the_result(page, fastapi_server):
    """Positive: editing a calculation recomputes it and the new result appears in the list."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)
    add_calculation(page, 6, 3, "Divide")
    expect(page.locator("#calc-rows tr")).to_have_count(1)

    page.locator("#calc-rows .edit-button").first.click()
    expect(page.locator("#save-button")).to_have_text("Save changes")
    page.select_option("#type", "Multiply")
    page.click("#save-button")

    expect(page.locator("#message")).to_contain_text("Updated calculation")
    expect(page.locator("#calc-rows tr").first).to_contain_text("Multiply")
    expect(page.locator("#calc-rows tr").first).to_contain_text("18")


@pytest.mark.e2e
def test_delete_calculation_removes_the_row(page, fastapi_server):
    """Positive: deleting a calculation removes it from the list."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)
    add_calculation(page, 1, 2, "Add")
    expect(page.locator("#calc-rows tr")).to_have_count(1)

    page.locator("#calc-rows .delete-button").first.click()

    expect(page.locator("#message")).to_contain_text("deleted")
    expect(page.locator("#calc-rows tr")).to_have_count(0)


@pytest.mark.e2e
def test_divide_by_zero_shows_error_and_saves_nothing(page, fastapi_server):
    """Negative: dividing by zero is rejected in the browser with a message, and no row is added."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)

    add_calculation(page, 6, 0, "Divide")

    expect(page.locator("#message")).to_have_text("Cannot divide by zero.")
    expect(page.locator("#message")).to_have_class("message error")
    expect(page.locator("#calc-rows tr")).to_have_count(0)


@pytest.mark.e2e
def test_blank_number_shows_error(page, fastapi_server):
    """Negative: a blank first number is rejected in the browser with a message."""
    log_in_through_the_page(page, fastapi_server)
    open_calculations(page, fastapi_server)

    page.fill("#b", "3")
    page.click("#save-button")

    expect(page.locator("#message")).to_have_text("The first number must be a valid number.")


@pytest.mark.e2e
def test_calculations_page_requires_login(page, fastapi_server):
    """Negative: without a stored token, the page asks the user to log in and shows no calculations."""
    open_calculations(page, fastapi_server)

    expect(page.locator("#message")).to_have_text("Please log in to see your calculations.")
    expect(page.locator("#calc-rows tr")).to_have_count(0)

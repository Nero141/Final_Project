from playwright.sync_api import expect


def test_registration(page, live_server, test_user):

    page.goto(f"{live_server}/register")

    page.locator("#first_name").fill(
        test_user["first_name"]
    )

    page.locator("#last_name").fill(
        test_user["last_name"]
    )

    page.locator("#username").fill(
        test_user["username"]
    )

    page.locator("#email").fill(
        test_user["email"]
    )

    page.locator("#password").fill(
        test_user["password"]
    )

    page.locator("#confirm_password").fill(
        test_user["password"]
    )

    page.get_by_role(
        "button",
        name="Register",
        exact=True
    ).click()

    expect(page.locator("#message")).to_contain_text(
        "Registration successful"
    )

    expect(page).to_have_url(
        f"{live_server}/login"
    )


def test_registration_password_mismatch(
    page,
    live_server,
    test_user
):

    page.goto(f"{live_server}/register")

    page.locator("#first_name").fill(
        test_user["first_name"]
    )

    page.locator("#last_name").fill(
        test_user["last_name"]
    )

    page.locator("#username").fill(
        test_user["username"]
    )

    page.locator("#email").fill(
        test_user["email"]
    )

    page.locator("#password").fill(
        test_user["password"]
    )

    page.locator("#confirm_password").fill(
        "DifferentPassword123!"
    )

    page.get_by_role(
        "button",
        name="Register",
        exact=True
    ).click()

    expect(page.locator("#message")).to_contain_text(
        "Passwords do not match"
    )

    expect(page).to_have_url(
        f"{live_server}/register"
    )


def test_successful_login(
    page,
    live_server,
    registered_user
):

    page.goto(f"{live_server}/login")

    page.locator("#username").fill(
        registered_user["username"]
    )

    page.locator("#password").fill(
        registered_user["password"]
    )

    page.get_by_role(
        "button",
        name="Login",
        exact=True
    ).click()

    expect(page).to_have_url(
        f"{live_server}/dashboard"
    )

    expect(
        page.locator("#welcome-message")
    ).to_contain_text(
        "Playwright Tester"
    )


def test_invalid_login(
    page,
    live_server,
    registered_user
):

    page.goto(f"{live_server}/login")

    page.locator("#username").fill(
        registered_user["username"]
    )

    page.locator("#password").fill(
        "IncorrectPassword123!"
    )

    page.get_by_role(
        "button",
        name="Login",
        exact=True
    ).click()

    expect(page.locator("#message")).to_contain_text(
        "Invalid username or password"
    )

    expect(page).to_have_url(
        f"{live_server}/login"
    )


def test_logout(authenticated_page, live_server):

    authenticated_page.get_by_role(
        "button",
        name="Logout",
        exact=True
    ).click()

    expect(authenticated_page).to_have_url(
        f"{live_server}/login"
    )

    token = authenticated_page.evaluate(
        "sessionStorage.getItem('access_token')"
    )

    assert token is None


def test_unauthorized_dashboard_access(
    page,
    live_server
):

    page.goto(f"{live_server}/dashboard")

    expect(page).to_have_url(
        f"{live_server}/login"
    )


def test_unauthorized_profile_access(
    page,
    live_server
):

    page.goto(f"{live_server}/profile")

    expect(page).to_have_url(
        f"{live_server}/login"
    )
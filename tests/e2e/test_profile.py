from playwright.sync_api import expect


def open_profile(page, registered_user):

    page.get_by_role(
        "link",
        name="Profile",
        exact=True
    ).click()

    expect(
        page.locator("#username")
    ).to_have_value(registered_user["username"])


def test_view_profile(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    expect(
        page.locator("#first_name")
    ).to_have_value(registered_user["first_name"])

    expect(
        page.locator("#last_name")
    ).to_have_value(registered_user["last_name"])

    expect(
        page.locator("#email")
    ).to_have_value(registered_user["email"])


def test_update_profile(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    page.locator("#first_name").fill("Updated")

    page.locator("#last_name").fill("User")

    page.get_by_role(
        "button",
        name="Save Changes",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text("Profile updated successfully")

    page.reload()

    expect(
        page.locator("#first_name")
    ).to_have_value("Updated")

    expect(
        page.locator("#last_name")
    ).to_have_value("User")

    page.get_by_role(
        "link",
        name="Dashboard",
        exact=True
    ).click()

    expect(
        page.locator("#welcome-message")
    ).to_contain_text("Updated User")


def test_update_username(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    new_username = registered_user["username"] + "_new"

    page.locator("#username").fill(new_username)

    page.get_by_role(
        "button",
        name="Save Changes",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text("Profile updated successfully")

    page.reload()

    expect(
        page.locator("#username")
    ).to_have_value(new_username)


def test_change_password(
    authenticated_page,
    registered_user,
    live_server
):

    page = authenticated_page

    open_profile(page, registered_user)

    new_password = "UpdatedPassword456!"

    page.locator("#current_password").fill(
        registered_user["password"]
    )

    page.locator("#new_password").fill(
        new_password
    )

    page.locator("#confirm_password").fill(
        new_password
    )

    page.get_by_role(
        "button",
        name="Change Password",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text("Password changed successfully")

    expect(page).to_have_url(
        f"{live_server}/login"
    )

    # Verify the old password no longer works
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

    expect(
        page.locator("#message")
    ).to_contain_text("Invalid username or password")

    # Verify the new password works
    page.locator("#password").fill(new_password)

    page.get_by_role(
        "button",
        name="Login",
        exact=True
    ).click()

    expect(page).to_have_url(
        f"{live_server}/dashboard"
    )


def test_incorrect_current_password(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    page.locator("#current_password").fill(
        "IncorrectPassword123!"
    )

    page.locator("#new_password").fill(
        "UpdatedPassword456!"
    )

    page.locator("#confirm_password").fill(
        "UpdatedPassword456!"
    )

    page.get_by_role(
        "button",
        name="Change Password",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text("Current password is incorrect")


def test_password_confirmation_mismatch(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    page.locator("#current_password").fill(
        registered_user["password"]
    )

    page.locator("#new_password").fill(
        "UpdatedPassword456!"
    )

    page.locator("#confirm_password").fill(
        "DifferentPassword789!"
    )

    page.get_by_role(
        "button",
        name="Change Password",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text("New passwords do not match")


def test_reusing_current_password(
    authenticated_page,
    registered_user
):

    page = authenticated_page

    open_profile(page, registered_user)

    page.locator("#current_password").fill(
        registered_user["password"]
    )

    page.locator("#new_password").fill(
        registered_user["password"]
    )

    page.locator("#confirm_password").fill(
        registered_user["password"]
    )

    page.get_by_role(
        "button",
        name="Change Password",
        exact=True
    ).click()

    expect(
        page.locator("#message")
    ).to_contain_text(
        "New password must differ from current password"
    )
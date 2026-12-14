from playwright.sync_api import expect


def create_calculation(page, operation, inputs):

    page.locator("#operation").select_option(operation)

    page.locator("#inputs").fill(inputs)

    with page.expect_response(
        lambda response:
        "/calculations/" in response.url
        and response.request.method == "POST"
    ) as response_info:

        page.locator("#submit-button").click()

    response = response_info.value

    assert response.status == 201

    expect(
        page.locator("#calculation-result")
    ).to_be_visible()

    expect(
        page.locator("#calculation-history")
    ).to_contain_text(inputs)

def test_add_calculation(authenticated_page):

    page = authenticated_page

    create_calculation(page, "add", "5, 10, 15")

    expect(
        page.locator("#calculation-result")
    ).to_contain_text("Result: 30")

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("5, 10, 15")


def test_browse_calculations(authenticated_page):

    page = authenticated_page

    create_calculation(page, "add", "5, 10, 15")

    create_calculation(page, "multiply", "2, 3, 4")

    rows = page.locator("#calculation-history tr")

    expect(rows).to_have_count(2)

    page.reload()

    expect(rows).to_have_count(2)

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("5, 10, 15")

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("2, 3, 4")

def test_read_calculation(authenticated_page):

    page = authenticated_page

    create_calculation(page, "subtract", "20, 5, 3")

    page.get_by_role(
        "button",
        name="Edit",
        exact=True
    ).click()

    expect(
        page.locator("#operation")
    ).to_have_value("subtract")

    expect(
        page.locator("#inputs")
    ).to_have_value("20, 5, 3")


def test_edit_calculation(authenticated_page):

    page = authenticated_page

    create_calculation(page, "add", "5, 10, 15")

    page.get_by_role(
        "button",
        name="Edit",
        exact=True
    ).click()

    expect(
        page.locator("#inputs")
    ).to_have_value("5, 10, 15")

    page.locator("#inputs").fill("10, 20, 30")

    page.locator("#submit-button").click()

    expect(
        page.locator("#calculation-result")
    ).to_contain_text("Result: 60")

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("10, 20, 30")

    page.reload()

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("10, 20, 30")

    expect(
        page.locator("#calculation-history tr")
    ).to_have_count(1)


def test_delete_calculation(authenticated_page):

    page = authenticated_page

    create_calculation(page, "add", "5, 10, 15")

    page.once(
        "dialog",
        lambda dialog: dialog.accept()
    )

    page.get_by_role(
        "button",
        name="Delete",
        exact=True
    ).click()

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("No calculations found")

    page.reload()

    expect(
        page.locator("#calculation-history")
    ).to_contain_text("No calculations found")


def test_division_by_zero(authenticated_page):

    page = authenticated_page

    page.locator("#operation").select_option("divide")

    page.locator("#inputs").fill("10, 0")

    page.locator("#submit-button").click()

    expect(
        page.locator("#message")
    ).to_contain_text("zero")

    expect(
        page.locator("#calculation-result")
    ).to_be_hidden()


def test_invalid_calculation_inputs(authenticated_page):

    page = authenticated_page

    page.locator("#operation").select_option("add")

    page.locator("#inputs").fill("5, abc, 10")

    page.locator("#submit-button").click()

    expect(
        page.locator("#message")
    ).not_to_be_empty()

    expect(
        page.locator("#message")
    ).to_have_class("error")

    expect(
        page.locator("#calculation-result")
    ).to_be_hidden()


def test_insufficient_calculation_inputs(authenticated_page):

    page = authenticated_page

    page.locator("#operation").select_option("add")

    page.locator("#inputs").fill("5")

    page.locator("#submit-button").click()

    expect(
        page.locator("#message")
    ).not_to_be_empty()

    expect(
        page.locator("#message")
    ).to_have_class("error")

    expect(
        page.locator("#calculation-result")
    ).to_be_hidden()
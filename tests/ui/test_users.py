from playwright.sync_api import Page, expect

from tests.ui.pages.user_details_page import UserDetailsPage
from tests.ui.pages.users_page import UsersPage
from tests.ui.pages.user_form_page import UserFormPage

## Search users by name
def test_search_by_name(signed_in_page: Page):
    users = UsersPage(signed_in_page)
    users.reset_data()

    users.search("Chloe")

    expect(users.result_count).to_have_text("Showing 1 user")
    expect(users.rows).to_have_count(1)
    expect(users.rows).to_contain_text("Chloe Lim") 

## Add new user and verify details
def test_add_user(signed_in_page: Page):
    users = UsersPage(signed_in_page)
    users.reset_data()

    users.add_user()
    form = UserFormPage(signed_in_page)
    form.fill_in(name="Test Engineer", email="test.engineer@example.com", age="30", city="Kuala Lumpur")
    form.save()
   
    details = UserDetailsPage(signed_in_page)
    expect(details.flash_message).to_have_text("User Test Engineer created successfully.")
    expect(details.heading).to_have_text("Test Engineer")
    expect(details.email).to_have_text("test.engineer@example.com")
    expect(details.age).to_have_text("30")
    expect(details.city).to_have_text("Kuala Lumpur")

## Search users by email
def test_search_by_email(signed_in_page: Page):
    users = UsersPage(signed_in_page)

    users.search("ben.tan@example.com")

    expect(users.result_count).to_have_text("Showing 1 user")
    expect(users.rows).to_have_count(1)
    expect(users.rows).to_contain_text("Ben Tan")

## Clear search results and verify all users are shown
def test_clear_search_results(signed_in_page: Page):
    users = UsersPage(signed_in_page)
    users.reset_data()

    users.search("Chloe")
    expect(users.result_count).to_have_text("Showing 1 user")
    expect(users.rows).to_have_count(1)

    users.clear_search()
    expect(users.result_count).to_have_text("Showing 5 users")
    expect(users.rows).to_have_count(5)

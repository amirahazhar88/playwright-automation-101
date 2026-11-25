import os

from playwright.sync_api import Page, expect

from tests.ui.pages.login_page import LoginPage
from tests.ui.pages.users_page import UsersPage

username = os.environ["APP_USERNAME"]

## Sign in and verify welcome message
def test_sign_in_shows_welcome_message(page: Page):
    login = LoginPage(page)
    login.open()
    login.sign_in(username, os.environ["APP_PASSWORD"])

    users = UsersPage(page)
    expect(page).to_have_title("Users | Practice App")
    expect(users.flash_message).to_have_text(f"Welcome, {username}!")
    expect(users.current_user).to_have_text(f"Signed in as {username}")

## Sign in with wrong password shows error
def test_sign_in_with_wrong_password_shows_error(page: Page):
    login = LoginPage(page)
    login.open()
    login.sign_in(username, "wrong-password")

    expect(page).to_have_title("Sign in | Practice App")
    expect(login.error).to_have_text("Invalid username or password.")

## Sign out and verify user is redirected to sign in page
def test_sign_out(signed_in_page: Page):
    users = UsersPage(signed_in_page)
    users.sign_out()

    login = LoginPage(signed_in_page)
    expect(login.flash_message).to_have_text("You have been signed out.")
    expect(signed_in_page).to_have_title("Sign in | Practice App")
 
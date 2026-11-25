# API lab: from Postman to automated API tests

**Sessions:** Day 2 Session 4 (API concepts, Postman, API automation part 1) and Day 3 Session 5 (API automation part 2)

**Works on:** Windows 11, VS Code, Python 3.14, Postman and your own `playwright-automation` repository

---

## What you'll do

By the end of this lab you'll have:

1. Learned how an API request and response work: methods, URLs, headers, JSON bodies and status codes
2. Explored the practice API by hand in **Postman**, including signing in and getting **your own token**
3. Written automated API tests in `tests/api` using **Playwright's request context** and pytest
4. Tested all four operations: **GET**, **POST**, **PUT** and **DELETE**
5. Written **negative tests** (invalid data, duplicates, missing token) and used `@pytest.mark.parametrize` to test boundaries
6. Written a **hybrid test** that creates data through the API and checks it in the UI

### Why this matters

Most of an application's logic sits behind its API. API tests check that logic directly, without a browser, so they're **much faster and more stable** than UI tests. That's why the test pyramid has many API tests in the middle and fewer UI tests at the top.

### Timing

| Part | Session | Time |
|---|---|---|
| 1. API concepts | Session 4 | 30 min |
| 2. Explore the API in Postman | Session 4 | 30 min |
| 3. Automation part 1: setup, GET and POST | Session 4 | 70 min |
| 4. Automation part 2: PUT, DELETE, negative, authentication and hybrid tests | Session 5 | 40 min |

> **Two rules from the setup lab apply here too:**
> 1. **Start every command with `python -m`**, for example `python -m pytest`. Some laptops block `pytest.exe`, but `python -m pytest` always works.
> 2. **Import helpers with the full path**, for example `from tests.api.helpers import build_user`. The `--import-mode=importlib` setting in `pytest.ini` needs this.

---

## Key terms

| Term | What it means |
|---|---|
| **API** | Application Programming Interface: a way for programs to talk to each other. Our practice website uses the practice API to read and save users |
| **REST** | A common style of API where each thing (a **resource**, such as a user) has its own URL, and HTTP methods say what to do with it |
| **Endpoint** | One method and URL combination, such as `GET /api/users` |
| **Request** | What you send: a method, a URL, headers and sometimes a body |
| **Response** | What comes back: a status code, headers and usually a body |
| **JSON** | The text format most APIs use for data. It looks just like a Python dictionary |
| **Status code** | A 3-digit number that says how the request went, such as `200` (OK) or `404` (not found) |
| **Header** | Extra information sent with a request or response, such as `Authorization` or `Content-Type` |
| **Token** | A long string that proves who you are, sent in the `Authorization` header |
| **Request context** | Playwright's HTTP client. It sends API requests **without opening a browser** |
| **Fixture** | A pytest function that prepares something your tests need, such as a signed-in request context |

---

## 1. API concepts (about 30 minutes)

### 1.1 What's in a request and a response

When you open the Users page on the practice website, the website sends this request to the practice API:

```http
GET /api/users?search=wong HTTP/1.1
Host: practice-api.example.com
Authorization: Bearer trainee01.3f9c...
```

And gets this response:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"count": 1, "users": [{"id": 5, "name": "Esther Wong", "email": "esther.wong@example.com", ...}]}
```

| Part | In the example | What it does |
|---|---|---|
| **Method** | `GET` | What you want to do |
| **Path** | `/api/users` | Which resource |
| **Query parameter** | `?search=wong` | Extra options, such as a filter. Starts with `?`, separated by `&` |
| **Header** | `Authorization: Bearer ...` | Who you are |
| **Body** | (none for GET) | The data you're sending, as JSON. Used by POST and PUT |
| **Status code** | `200 OK` | How it went |
| **Response body** | `{"count": 1, ...}` | The data that came back |

### 1.2 HTTP methods

| Method | Does | Practice API example | Has a body? |
|---|---|---|---|
| `GET` | Read | `GET /api/users/1` gets user 1 | No |
| `POST` | Create | `POST /api/users` creates a new user | Yes |
| `PUT` | Replace | `PUT /api/users/1` replaces user 1 with the data you send | Yes |
| `DELETE` | Delete | `DELETE /api/users/1` deletes user 1 | No |

These four map to **CRUD**: Create, Read, Update, Delete. You'll also see `PATCH` (change only some fields) in other APIs. The practice API doesn't support it, so it returns `405 Method not allowed`, which is worth testing too.

### 1.3 Status codes

The first digit tells you the category: **2xx** success, **4xx** the caller did something wrong, **5xx** the server failed.

| Code | Meaning | When the practice API returns it |
|---|---|---|
| `200` | OK | A successful GET or PUT |
| `201` | Created | A successful POST. The `Location` header gives the new user's URL |
| `204` | No Content | A successful DELETE. There's no body |
| `400` | Bad Request | The data is invalid, for example age `17` |
| `401` | Unauthorized | The token is missing or wrong |
| `404` | Not Found | The user doesn't exist |
| `405` | Method Not Allowed | The method isn't supported, for example `PATCH` |
| `409` | Conflict | The email is already used by another user |
| `500` | Internal Server Error | The server crashed. **Always a bug** |

> **A test that only checks the status code is a weak test.** A `200` with the wrong data in the body is still a bug. Good API tests check the status code **and** the body, and sometimes the headers.

### 1.4 JSON and Python

JSON and Python dictionaries look almost the same, which is why the dictionary skills from the Python lab matter here:

| JSON | Python |
|---|---|
| `{"name": "Ben"}` (object) | `{"name": "Ben"}` (dictionary) |
| `[1, 2, 3]` (array) | `[1, 2, 3]` (list) |
| `"text"` | `"text"` |
| `29`, `30.5` | `29`, `30.5` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

In your tests, `response.json()` turns the response body into Python dictionaries and lists, so you can check fields like `user["address"]["city"]`.

### 1.5 Authentication with a token

The practice API uses **Bearer tokens**:

1. You sign in once with `POST /api/auth/login`, sending your username and password.
2. The API replies with a token.
3. You send that token with **every** other request, in the header `Authorization: Bearer <token>`.

Each username gets its **own private copy** of the data, starting with the same 5 users. You can create and delete as much as you like without breaking anyone else's tests.

> **A token is like a password.** Never write it in your code or commit it to Git. In this lab you'll keep it in an environment variable, and on Day 3 it goes into a GitHub secret.

### 1.6 What to check in an API test

| Check | Example |
|---|---|
| **Status code** | `201` after creating a user |
| **Response body** | The new user has the name and email you sent |
| **Headers** | `Location` points to the new user |
| **Side effects** | After a DELETE, a GET for the same user returns `404` |
| **Error responses** | Invalid data returns `400` with a message explaining which field is wrong |

---

## 2. Explore the API in Postman (about 30 minutes)

Before automating anything, explore the API by hand. **You can't automate what you don't understand.**

The trainer will give you:
- The **API URL**, for example `https://practice-api-xxxx.example.com`
- The **workshop password**

Use your own username, for example `trainee01`. Use the same username for the whole workshop.

### 2.1 Import the API

1. Open Postman and click **Import**.
2. Paste `<API URL>/openapi.json` and press Enter.
3. Choose to import it as a **Postman Collection**, then click **Import**.

A collection called **Practice API** appears in the left sidebar, with a folder of requests for each part of the API.

### 2.2 Create an environment

An environment holds values that requests share, so you type them only once.

1. Click **Environments** in the left sidebar, then **+** to create one. Name it `Practice API`.
2. Add these variables:

   | Variable | Value | Type |
   |---|---|---|
   | `baseUrl` | The API URL, with no `/` at the end | default |
   | `username` | Your username, for example `trainee01` | default |
   | `password` | The workshop password | **secret** |
   | `bearerToken` | Leave empty for now | **secret** |

3. Click **Save**.
4. At the top right of Postman, select **Practice API** in the environment drop-down.

### 2.3 Sign in and save the token automatically

1. Open the **Sign in and get a token** request (`POST /api/auth/login`).
2. On the **Body** tab, choose **raw** and **JSON**, and enter:

   ```json
   {
     "username": "{{username}}",
     "password": "{{password}}"
   }
   ```

3. On the **Scripts** tab, choose **After response** and paste:

   ```javascript
   pm.test("Sign-in returns 200", function () {
       pm.response.to.have.status(200);
   });
   pm.environment.set("bearerToken", pm.response.json().token);
   ```

4. Click **Send**. You should get `200 OK` and a body containing your token. The first request of the day can take up to a minute while the API wakes up, so wait for it.
5. Open the environment and check that `bearerToken` now has a value.

### 2.4 Send the token with every request

1. Click the **Practice API** collection itself, not a request, and open its **Authorization** tab.
2. Set **Auth Type** to **Bearer Token** and **Token** to `{{bearerToken}}`. Some imported requests may already use this name, which is why we chose it.
3. Save the collection.

Each request inside the collection uses **Inherit auth from parent** by default, so they all send your token now.

✅ **Checkpoint:** Send **List users** (`GET /api/users`). You get `200 OK` with `"count": 5`.

### 2.5 Explore

Work through this table in pairs. **Predict the result before you click Send**, then compare.

| # | Try this | Expected result |
|---|---|---|
| 1 | `GET /api/users` | `200`, 5 users |
| 2 | `GET /api/users?search=tan` | `200`, only Ben Tan |
| 3 | `GET /api/users/2` | `200`, Ben Tan's full record, including a nested `address` |
| 4 | `GET /api/users/999` | `404` with an `error` message |
| 5 | `POST /api/users` with the body below | `201`. Look at the **Headers** tab of the response for `Location` |
| 6 | Send the same POST again | `409`, because the email is now taken |
| 7 | POST with `"age": 17` and `"email": "not-an-email"` | `400`, with **both** problems listed in `details` |
| 8 | POST with an extra field, `"phone": "0123"` | `400`, `"phone": "Unknown field"` |
| 9 | `PUT /api/users/1` with the step 9 body below | `200`, the user is replaced |
| 10 | `DELETE /api/users/3`, then send it again | `204` with no body, then `404` |
| 11 | On one request, set **Authorization** to **No Auth** and send | `401` |
| 12 | `POST /api/reset` | `200`, you're back to the 5 default users |

Body for step 5:

```json
{
  "name": "Farah Ali",
  "email": "farah.ali@example.com",
  "age": 30,
  "address": {"street": "1 Jalan Satu", "city": "Melaka", "postcode": "75000"}
}
```

Body for step 9. Use Aisha's own email. If you reuse the step 5 body, you'll get `409`, because that email already belongs to the user you created in step 5.

```json
{
  "name": "Aisha Rahman",
  "email": "aisha.rahman@example.com",
  "age": 30,
  "address": {"street": "12 Jalan Bukit", "city": "Kuala Lumpur", "postcode": "50450"}
}
```

> Set step 11's request back to **Inherit auth from parent** afterwards.

### 2.6 Add a check to a request

On the **Create a user** request, add this to **Scripts → After response**, then send it with a new email address:

```javascript
pm.test("User is created", function () {
    pm.response.to.have.status(201);
    const user = pm.response.json();
    pm.expect(user.name).to.eql("Farah Ali");
    pm.expect(user.id).to.be.a("number");
});
```

Open the **Test Results** tab of the response to see the result. This is already automation, but it lives inside Postman. Next, you'll write the same kind of checks in Python, in your repository, where they can run in CI.

### 2.7 Keep your token

Copy the `bearerToken` value from your environment and keep it somewhere private for the rest of the workshop, such as a note on your laptop. **Don't paste it into chat, email or code.** You'll need it in the next part, and again on Day 3 for GitHub Actions.

✅ **Checkpoint:** You've seen each method, at least 5 different status codes, and you have your token.

---

## 3. Automation part 1: setup, GET and POST (about 70 minutes)

### 3.1 Get ready

Open your repository in VS Code and open the terminal. Then:

```powershell
cd $HOME\repos\playwright-automation
git switch main
git pull
.venv\Scripts\Activate.ps1
git switch -c feature/api-tests
```

You already installed `pytest` and `pytest-playwright` in the setup lab, and they include everything API tests need. **API tests don't need a browser.**

### 3.2 Set the URL and token

Your tests read the API URL and your token from **environment variables**, so neither is ever written in the code. In the same terminal:

```powershell
$env:API_BASE_URL = "<API URL>"
$env:API_TOKEN = "<your token>"
```

> These only last until you close the terminal. In a new terminal, set them again.

> **Optional: keep them in `.env` instead.** If you did the Day 2 Codegen lab, your repository already has a `.env` file and a root `conftest.py` that loads it. Add these two lines to `.env`, with no spaces around `=` and no quotes:
>
> ```
> API_BASE_URL=<API URL>
> API_TOKEN=<your token>
> ```
>
> They then load in every new terminal, so you can skip the `$env:` commands. If you didn't do the Day 2 lab, nothing reads `.env`, so use the commands above. A value set with `$env:` wins over `.env`. `.env` now holds your token, so **never commit it**: `git status` should never list it.

### 3.3 Create the fixtures in `conftest.py`

Create `tests/api/conftest.py` with:

```python
import os

import pytest


@pytest.fixture(scope="session")
def api(playwright):
    """A request context that sends your token with every request."""
    context = playwright.request.new_context(
        base_url=os.environ["API_BASE_URL"],
        extra_http_headers={"Authorization": f"Bearer {os.environ['API_TOKEN']}"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def anonymous_api(playwright):
    """A request context with no token, for authentication tests."""
    context = playwright.request.new_context(base_url=os.environ["API_BASE_URL"])
    yield context
    context.dispose()


@pytest.fixture(autouse=True)
def reset_data(api):
    """Start every API test with the 5 default users."""
    response = api.post("/api/reset")
    assert response.status == 200, response.text()
```

**What each part does:**

| Code | What it does |
|---|---|
| `conftest.py` | pytest finds fixtures in this file automatically. Tests in `tests/api` can use them **without importing anything** |
| `playwright` | A fixture from `pytest-playwright` that gives you Playwright |
| `playwright.request.new_context(...)` | Creates the HTTP client |
| `base_url=...` | Lets your tests write short paths, like `api.get("/api/users")` |
| `extra_http_headers=...` | Sends your token on every request, so tests don't repeat it |
| `scope="session"` | Creates the client **once** for the whole test run, which is faster |
| `yield` ... `context.dispose()` | Everything after `yield` runs at the end, to clean up |
| `autouse=True` | `reset_data` runs before **every** test in `tests/api`, even though no test asks for it |

> **Why reset before every test?** Each test should start from the same known data and not depend on what another test did. Otherwise a test can pass on its own but fail when the whole suite runs, which is a common cause of flaky tests.

### 3.4 Your first API test

Create `tests/api/test_users.py`:

```python
def test_list_users_returns_five_default_users(api):
    response = api.get("/api/users")

    assert response.status == 200
    body = response.json()
    assert body["count"] == 5
    assert len(body["users"]) == 5
    assert body["users"][0]["name"] == "Aisha Rahman"
```

The test asks for the `api` fixture by naming it as a parameter. pytest creates it and passes it in.

Run it:

```powershell
python -m pytest tests/api -v
```

✅ **Checkpoint:** `1 passed`.

> **Is your UI suite also called `test_users.py`?** That's fine. The `--import-mode=importlib` setting in `pytest.ini` lets `tests/ui` and `tests/api` both have one.

### 3.5 Make it fail on purpose

A test you've never seen fail might not be testing anything. Change `== 5` to `== 6` on the `count` line and run it again. You'll see:

```
>       assert body["count"] == 6
E       assert 5 == 6

tests\api\test_users.py:6: AssertionError
FAILED tests/api/test_users.py::test_list_users_returns_five_default_users - ...
```

pytest shows the line that failed, the **actual** value (`5`) and the **expected** value (`6`). Change it back to `5` and check the test passes again.

### 3.6 More GET tests

Add these to `test_users.py`. Notice how `params=` sends the query parameter for you:

```python
def test_search_finds_matching_user(api):
    response = api.get("/api/users", params={"search": "wong"})

    assert response.status == 200
    body = response.json()
    assert body["count"] == 1
    assert body["users"][0]["email"] == "esther.wong@example.com"


def test_get_one_user(api):
    response = api.get("/api/users/2")

    assert response.status == 200
    user = response.json()
    assert user["id"] == 2
    assert user["name"] == "Ben Tan"
    assert user["address"]["city"] == "George Town"


def test_get_unknown_user_returns_404(api):
    response = api.get("/api/users/999")

    assert response.status == 404
    assert response.json()["error"] == "User 999 not found"
```

`test_get_unknown_user_returns_404` is your first **negative test**: it checks that the API fails in the right way.

**Your turn:** write `test_search_with_no_match_returns_empty_list`. Search for something no user has, and check that `count` is `0` and `users` is an empty list.

### 3.7 A helper for test data

POST and PUT tests need a user body. Instead of copying the same dictionary into every test, create a helper.

Create `tests/api/helpers.py`:

```python
def build_user(**overrides):
    """Return a valid user body. Pass keyword arguments to change any field."""
    user = {
        "name": "Farah Ali",
        "email": "farah.ali@example.com",
        "age": 30,
        "address": {"street": "1 Jalan Satu", "city": "Melaka", "postcode": "75000"},
    }
    user.update(overrides)
    return user
```

- `build_user()` gives you a valid user.
- `build_user(age=17)` gives the same user with only the age changed. That's ideal for negative tests.

### 3.8 Create a user with POST

At the **top** of `test_users.py`, add the import. **Use the full path:**

```python
from tests.api.helpers import build_user
```

> `from helpers import build_user` fails with `ModuleNotFoundError: No module named 'helpers'`. The `importlib` import mode needs the full path from the repository root.

Then add the test:

```python
def test_create_user(api):
    new_user = build_user()

    response = api.post("/api/users", data=new_user)

    assert response.status == 201
    created = response.json()
    assert created["name"] == new_user["name"]
    assert created["email"] == new_user["email"]
    assert created["age"] == new_user["age"]
    assert created["address"]["city"] == "Melaka"
    assert response.headers["location"] == f"/api/users/{created['id']}"

    # Read it back to prove it was really saved
    saved = api.get(f"/api/users/{created['id']}")
    assert saved.status == 200
    assert saved.json() == created
```

**Things to notice:**
- `data=new_user` sends the dictionary as JSON. Playwright sets the `Content-Type: application/json` header for you.
- Header names in `response.headers` are **lowercase**, so it's `"location"`, not `"Location"`.
- The test **doesn't assume** the new ID is 6. It uses whatever ID the API returned.
- Reading the user back proves it was really **saved**, not just echoed back in the response.

Run the whole API suite:

```powershell
python -m pytest tests/api -v
```

✅ **Checkpoint:** 6 tests pass, including your own `test_search_with_no_match_returns_empty_list`.

### 3.9 Commit and push

```powershell
git add tests/api
git status --short
```

You should see:

```
A  tests/api/conftest.py
A  tests/api/helpers.py
A  tests/api/test_users.py
```

> **Check your token isn't in any of these files** before committing. It should only be in your terminal's `$env:API_TOKEN`.

```powershell
git commit -m "Add API tests for listing, reading and creating users"
git push -u origin feature/api-tests
```

✅ **Checkpoint:** Your branch is on GitHub with three files in `tests/api`.

---

## 4. Automation part 2: PUT, DELETE, negative, authentication and hybrid tests (about 40 minutes)

There's a lot in 40 minutes, so aim for these times:

| Step | Time |
|---|---|
| Get ready | 3 min |
| 4.1 Update and delete | 7 min |
| 4.2 Negative tests and boundaries, including your turn | 12 min |
| 4.3 Authentication tests (copy them in) | 5 min |
| 4.4 A hybrid test | 10 min |
| 4.5 and 4.6 Run everything, then commit | 3 min |

Open a new terminal, then get ready again. This time you also need the practice website's URL and the workshop password, for the hybrid test in 4.4:

```powershell
cd $HOME\repos\playwright-automation
git switch feature/api-tests
.venv\Scripts\Activate.ps1
$env:API_BASE_URL = "<API URL>"
$env:API_TOKEN = "<your token>"
$env:APP_PASSWORD = "<workshop password>"
```

> **Using `.env`?** If you put `API_BASE_URL` and `API_TOKEN` in `.env` in 3.2, skip the three `$env:` lines. `APP_PASSWORD` is already in `.env` from the Day 2 Codegen lab.

### 4.1 Update and delete

Add these to `test_users.py`:

```python
def test_update_user(api):
    changes = build_user(
        name="Aisha R.",
        email="aisha.rahman@example.com",
        age=30,
        address={"street": "12 Jalan Bukit", "city": "Kuala Lumpur", "postcode": "50450"},
    )

    response = api.put("/api/users/1", data=changes)

    assert response.status == 200
    updated = response.json()
    assert updated["id"] == 1
    assert updated["name"] == "Aisha R."
    assert updated["age"] == 30
    assert api.get("/api/users/1").json()["name"] == "Aisha R."


def test_update_unknown_user_returns_404(api):
    response = api.put("/api/users/999", data=build_user())

    assert response.status == 404


def test_delete_user(api):
    response = api.delete("/api/users/3")

    assert response.status == 204
    assert response.text() == ""
    assert api.get("/api/users/3").status == 404
    assert api.get("/api/users").json()["count"] == 4
```

- `PUT` **replaces** the whole user, so you must send every required field, not just the one you're changing.
- A `204` has **no body**, so check `response.text()` is empty. Calling `response.json()` here would fail.
- After a DELETE, the real proof is that a GET returns `404`.

### 4.2 Negative tests and boundaries

Create `tests/api/test_validation.py`:

```python
import pytest

from tests.api.helpers import build_user


def test_missing_fields_are_all_reported(api):
    response = api.post("/api/users", data={})

    assert response.status == 400
    body = response.json()
    assert body["error"] == "Validation failed"
    assert body["details"] == {
        "name": "Name is required",
        "email": "Email is required",
        "age": "Age is required",
    }


@pytest.mark.parametrize("age, expected_status", [
    (17, 400),
    (18, 201),
    (120, 201),
    (121, 400),
])
def test_age_boundaries(api, age, expected_status):
    response = api.post("/api/users", data=build_user(age=age))

    assert response.status == expected_status


def test_duplicate_email_returns_409(api):
    response = api.post("/api/users", data=build_user(email="AISHA.RAHMAN@example.com"))

    assert response.status == 409
    assert response.json()["error"] == "A user with this email already exists"


def test_unknown_field_is_rejected(api):
    response = api.post("/api/users", data=build_user(phone="0123456789"))

    assert response.status == 400
    assert response.json()["details"]["phone"] == "Unknown field"
```

**Why `AISHA.RAHMAN@example.com` in capitals?** User 1 already has `aisha.rahman@example.com`. Emails are compared regardless of upper and lower case, so the capitals still count as a duplicate. Testing with a different case checks the API really does that.

**About `@pytest.mark.parametrize`:** it runs the same test once for **each row** of data. The age rule is "18 to 120", so we test just outside and just inside each edge: **17, 18, 120 and 121**. This is called **boundary value testing**, and it's where bugs like `>` instead of `>=` hide.

Run it and look at the test names:

```powershell
python -m pytest tests/api/test_validation.py -v
```

```
test_validation.py::test_age_boundaries[17-400] PASSED
test_validation.py::test_age_boundaries[18-201] PASSED
test_validation.py::test_age_boundaries[120-201] PASSED
test_validation.py::test_age_boundaries[121-400] PASSED
```

Each row is reported as its own test, so you can see exactly which value failed.

**Your turn:** age must be a **whole number**. Write a parametrized test, `test_age_must_be_a_whole_number`, that sends `"30"` (a string), `30.5` and `True`, and checks each one returns `400` with `details["age"]` equal to `"Age must be a whole number"`. Use `@pytest.mark.parametrize` with three rows, as in `test_age_boundaries`, so the test runs three times.

### 4.3 Authentication tests

Create `tests/api/test_auth.py`. To save time, **copy these tests in** rather than typing them, then read them with your pair. They use `anonymous_api`, which sends **no** token:

```python
def test_request_without_token_returns_401(anonymous_api):
    response = anonymous_api.get("/api/users")

    assert response.status == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_request_with_invalid_token_returns_401(anonymous_api):
    response = anonymous_api.get(
        "/api/users", headers={"Authorization": "Bearer not-a-real-token"}
    )

    assert response.status == 401


def test_login_with_wrong_password_returns_401(anonymous_api):
    response = anonymous_api.post(
        "/api/auth/login", data={"username": "trainee99", "password": "wrong-password"}
    )

    assert response.status == 401
    assert response.json()["error"] == "Invalid username or password"
```

`headers=` on a single request adds headers for that request only.

> **Why test that things fail?** If the API accidentally stopped checking tokens, every positive test would still pass. Only a test like `test_request_without_token_returns_401` would catch it.

### 4.4 A hybrid test

A **hybrid test** uses the API to **set up** data quickly, then checks it through the UI. Creating data through the API takes milliseconds, while filling in a form through the UI takes seconds and can break when the form changes.

This test needs a browser, so it lives in its own folder, `tests/hybrid`, not in `tests/api`. You installed the browsers in the setup lab. Create `tests/hybrid/test_api_to_ui.py`:

```python
import os

import pytest
from playwright.sync_api import Page, expect


@pytest.fixture
def api(playwright):
    context = playwright.request.new_context(
        base_url=os.environ["API_BASE_URL"],
        extra_http_headers={"Authorization": f"Bearer {os.environ['API_TOKEN']}"},
    )
    yield context
    context.dispose()


def test_user_created_through_api_appears_in_ui(api, page: Page):
    # Arrange: create the test data through the API (fast and reliable)
    api.post("/api/reset")
    username = api.get("/api/auth/me").json()["username"]
    response = api.post("/api/users", data={
        "name": "Hybrid Tester",
        "email": "hybrid.tester@example.com",
        "age": 40,
        "address": {"city": "Kuching"},
    })
    assert response.status == 201

    # Act: sign in to the website as the same username, then search
    page.goto("/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(os.environ["APP_PASSWORD"])
    page.get_by_role("button", name="Sign in").click()
    page.get_by_label("Search users").fill("Hybrid Tester")
    page.get_by_role("button", name="Search").click()

    # Assert: the user created through the API is shown in the UI
    expect(page.get_by_test_id("result-count")).to_have_text("Showing 1 user")
    row = page.get_by_test_id("user-row")
    expect(row).to_contain_text("hybrid.tester@example.com")
    expect(row).to_contain_text("Kuching")
```

**Things to notice:**
- The `api` fixture is defined in this file because the one in `tests/api/conftest.py` is only available to tests inside `tests/api`.
- `/api/auth/me` tells you which username your token belongs to, so you sign in to the website as the **same** user and see the **same** data.
- The website password comes from an environment variable too, `APP_PASSWORD`.

Run it, passing the website URL:

```powershell
python -m pytest tests/hybrid -v --base-url "<practice app URL>"
```

✅ **Checkpoint:** `1 passed`.

> **Always give a folder when you run tests from now on**, for example `python -m pytest tests/api`. A bare `python -m pytest` also runs `tests/hybrid`, which fails with `Cannot navigate to invalid URL` if you don't pass `--base-url`.

> The GitHub Actions workflows only run `tests/ui` and `tests/api`, so this test runs on your laptop only, for now.

### 4.5 Run the full API suite

```powershell
python -m pytest tests/api -v
```

✅ **Checkpoint:** 22 API tests pass, including your two "Your turn" tests. Each parametrized row counts as one test. Your repository now has:

```
tests/
├── api/
│   ├── conftest.py         (fixtures: api, anonymous_api, reset_data)
│   ├── helpers.py          (build_user)
│   ├── test_auth.py        (authentication)
│   ├── test_users.py       (GET, POST, PUT, DELETE)
│   └── test_validation.py  (invalid data and boundaries)
└── hybrid/
    └── test_api_to_ui.py   (API to UI)
```

### 4.6 Commit, push and open a pull request

```powershell
git add tests/api tests/hybrid
git commit -m "Add API tests for update, delete, validation, authentication and a hybrid test"
git push
```

On GitHub, open a pull request from `feature/api-tests` to `main`, ask your pair to review it, then merge it. You'll run these tests in GitHub Actions in the next session.

---

## Optional challenges

1. **Search by email.** Add a test that searches for `ben.tan@` and finds exactly one user.
2. **Emails are stored in lowercase.** Create a user with `Farah.Ali@Example.COM` and check the response has `farah.ali@example.com`.
3. **Unsupported methods.** Send `api.patch("/api/users/1", data={"age": 31})` and check you get `405` and `"Method not allowed"`.
4. **The API ignores read-only fields.** Create a user with `"id": 999` in the body. Is the new user's `id` 999? Should it be?
5. **IDs are never reused.** Delete user 5, create a new user and check the new ID is **not** 5.
6. **More boundaries.** A name can be up to 100 characters. Test 100 characters (`"a" * 100`) and 101 characters.
7. **Use AI, then review it.** Ask the company-approved AI assistant to suggest 5 more negative tests for `POST /api/users`, based on the validation rules in the practice API's README. Run them. Which ones are wrong, and why? **Don't commit any test you can't explain.**
8. **A full lifecycle test.** Write `test_full_user_lifecycle`: create a user, change its age with PUT, delete it, then check a GET returns `404`. Pass the new user's ID from one step to the next, and don't assume it's 6.

---

## Troubleshooting

| Problem | What to try |
|---|---|
| `KeyError: 'API_BASE_URL'`, `KeyError: 'API_TOKEN'` or `KeyError: 'APP_PASSWORD'` | The setting isn't available to this run. If you use `$env:`, set it again in **this** terminal: variables are lost when you close it. If you use `.env`, check that it's in the repository root, the name is spelled exactly, and the root `conftest.py` from the Day 2 Codegen lab exists |
| The hybrid test fails with `waiting for get_by_label("Search users")` | Signing in to the website failed. The screenshot in `test-results` shows **Invalid username or password.** Check `APP_PASSWORD` is the workshop password, not your API token |
| `AssertionError: {"error":"Missing or invalid token. ..."}` in `reset_data` | Your token is wrong or incomplete. Sign in again in Postman, copy the whole token and set `$env:API_TOKEN` again |
| `connect ECONNREFUSED` | The API URL is wrong or the API isn't running. Check `$env:API_BASE_URL` and open `<API URL>/health` in your browser |
| `TimeoutError: ... Timeout 30000ms exceeded` on the first test or request of the day | The API was asleep and is starting up, which can take up to a minute. Open `<API URL>/health` in your browser, wait for it to load, then run the tests again. If it keeps happening, tell the trainer |
| `ModuleNotFoundError: No module named 'helpers'` | Use the full path: `from tests.api.helpers import build_user` |
| `fixture 'api' not found` | `conftest.py` is missing, misspelled or in the wrong folder. It must be `tests/api/conftest.py` |
| `fixture 'playwright' not found` | `pytest-playwright` isn't installed in your virtual environment. Activate `.venv` and run `python -m pip install -r requirements.txt` |
| `pytest.exe`: "Access is denied", or `pytest` isn't recognised | Use `python -m pytest` instead |
| `DLL load failed ... The filename or extension is too long` | Your repository's folder path is too long for Windows. Keep it at `C:\Users\<you>\repos\playwright-automation`, not deep inside OneDrive or other folders |
| `Page.goto: ... Cannot navigate to invalid URL` | The hybrid test ran without `--base-url`. Pass it, or run only `tests/api` |
| `JSONDecodeError` when checking a DELETE response | A `204` response has no body. Use `response.text() == ""`, not `response.json()` |
| `KeyError: 'Location'` | Header names are lowercase in Playwright: use `response.headers["location"]` |
| `409` when you expected `201` | The email already exists. Check `reset_data` is in `conftest.py` with `autouse=True`, or use a different email |
| Tests pass on their own but fail when the whole suite runs | A test depends on data another test changed. Make sure every test starts from reset data and doesn't rely on fixed IDs it created itself |
| pytest finishes with **exit code 5** | No tests were found. Check file and function names start with `test_` |
| `PytestRemovedIn10Warning: Session-scoped fixtures defined as instance methods` | Comes from one of pytest's plugins, not your code. You can ignore it |
| `.venv\Scripts\Activate.ps1` is blocked with a message about running scripts | Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, then try again. If your company policy blocks this, ask IT |
| Postman shows `401` on every request | Check the **Practice API** environment is selected at the top right, `bearerToken` has a value, and the collection's **Authorization** uses `{{bearerToken}}` |

---

## Official references

| Topic | Official documentation |
|---|---|
| Playwright API testing (Python) | [https://playwright.dev/python/docs/api-testing](https://playwright.dev/python/docs/api-testing) |
| `APIRequestContext` (`get`, `post`, `put`, `delete`) | [https://playwright.dev/python/docs/api/class-apirequestcontext](https://playwright.dev/python/docs/api/class-apirequestcontext) |
| `APIResponse` (`status`, `json()`, `headers`) | [https://playwright.dev/python/docs/api/class-apiresponse](https://playwright.dev/python/docs/api/class-apiresponse) |
| pytest fixtures and `conftest.py` | [https://docs.pytest.org/en/stable/how-to/fixtures.html](https://docs.pytest.org/en/stable/how-to/fixtures.html) |
| pytest `parametrize` | [https://docs.pytest.org/en/stable/how-to/parametrize.html](https://docs.pytest.org/en/stable/how-to/parametrize.html) |
| pytest import modes (`importlib`) | [https://docs.pytest.org/en/stable/explanation/pythonpath.html](https://docs.pytest.org/en/stable/explanation/pythonpath.html) |
| HTTP methods (MDN) | [https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods) |
| HTTP status codes (MDN) | [https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) |
| Postman: importing OpenAPI | [https://learning.postman.com/docs/getting-started/importing-and-exporting/importing-from-openapi/](https://learning.postman.com/docs/getting-started/importing-and-exporting/importing-from-openapi/) |
| Postman: writing tests and scripts | [https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/](https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/) |
| Practice API endpoints and validation rules | `practice-apps/practice-api/README.md` |

# Notes app: OWASP Top 10 2021 demo

This is a small Django notes application for the first course project. It intentionally demonstrates five vulnerabilities from the **OWASP Top 10 2021** list. The vulnerable backend code is active so each flaw can be reproduced. The secure alternative is commented out beside it, as required by the assignment.

The project uses Django, SQLite, and two models: `DemoUser` and `Note`. It is intentionally not suitable for production.

Installation instructions:

1. Ensure Python 3.10+ is installed.
2. Create a virtual environment:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
3. Install Django:
   - `pip install "Django>=3.1,<7"`
4. Apply the database schema:
   - `python manage.py migrate`
5. Start the development server:
   - `python manage.py runserver 0.0.0.0:8000`
6. Open `http://127.0.0.1:8000/` in a browser.

The demo users are created on the first visit to the home page:
- `user1 / password123`
- `user2 / password123`

The home page is intentionally clear that these are demo credentials. Do not use this project on a public server.

The screenshots are stored in the `screenshots/` folder and include paired before/after examples for each flaw.

The vulnerable code and commented fixes are in [securityapp/views.py](securityapp/views.py).
All pages use the unstyled layout in [templates/securityapp/index.html](templates/securityapp/index.html).

FLAW 1: Broken Access Control

Exact source link: [securityapp/views.py](securityapp/views.py#L137)

Description: A logged-in user can change the `user_id` in `/profile/<id>/` and read another user's email and secret. `admin_view` also omits a server-side role check. This is real backend access control failure, not only a hidden link.

How to fix it: The fix is to check ownership or administrator role on the server before rendering the record, and to protect the admin view in the same way. The commented fix is directly below each vulnerable view.

FLAW 2: Cryptographic Failures

Exact source link: [securityapp/views.py](securityapp/views.py#L13), [securityapp/views.py](securityapp/views.py#L55)

Description: Registration and seeded demo accounts store passwords as MD5 digests. MD5 is fast and obsolete for password storage, making offline guessing much easier. The settings file also contains a clearly hardcoded demo secret key.

How to fix it: Use Django's `make_password` and `check_password`, and keep `SECRET_KEY` in an environment variable or secret manager. The relevant commented code is in [securityapp/views.py](securityapp/views.py).

FLAW 3: Injection

Exact source link: [securityapp/views.py](securityapp/views.py#L79), [securityapp/views.py](securityapp/views.py#L157)

Description: The login and note search views concatenate request data into raw SQL. For example, the login username `admin' OR '1'='1' --` changes the query logic and can bypass authentication.

How to fix it: Use Django ORM queries or parameterized `cursor.execute` calls. The safe alternatives are commented beside both SQL queries.

FLAW 4: Identification and Authentication Failures

Exact source link: [securityapp/views.py](securityapp/views.py#L18)

Description: The application automatically creates predictable demo accounts with weak passwords. It also has no lockout or rate limiting, so repeated guesses are not slowed.

How to fix it: The fix is to create an administrator through a one-time setup process, enforce password validators, and add rate limiting or lockout. The seed function is the exact vulnerable source.

FLAW 5: Security Logging and Monitoring Failures

Exact source link: [securityapp/views.py](securityapp/views.py#L101)

Description: Failed logins are returned to the browser but are not logged. There is no audit trail for brute-force attempts.

How to fix it: Log failed attempts with a timestamp, username, IP address, and reason, then send the event to a protected and monitored log sink. The commented `logger.warning` line is the minimal fix shown in the backend.

The `screenshots/` folder contains the required paired filenames. Replace the example images with your own browser screenshots if the course requires evidence from your own run.

## Taking your own screenshots

1. Activate the virtual environment and start the local server with `python manage.py runserver 127.0.0.1:8000`.
2. Open `http://127.0.0.1:8000/` in a browser. Use a private/incognito window or clear the site's cookies between demonstrations so that one login session does not affect another.
3. Capture the normal page first, then reproduce one flaw at a time:
   - **Flaw 1:** sign in as `user2`, open `/profile/1/` or another user's profile ID, and open `/admin-panel/`.
   - **Flaw 2:** use the demo account or registration flow, then use the database viewer to show that the stored value is an MD5 digest rather than a password-hashing algorithm designed for passwords.
   - **Flaw 3:** submit the login payload or a note-search query containing the test input described above and capture the resulting behavior.
   - **Flaw 4:** show the automatically available demo accounts and the lack of rate limiting by making repeated failed login attempts.
   - **Flaw 5:** submit an incorrect login, then show that the browser displays an error while the development log has no failed-login audit entry.
4. Save the images using the existing names in `screenshots/`, such as `flaw-1-before-1.png` and `flaw-1-after-1.png`. The “before” image should show the vulnerable behavior; the “after” image should show the secure behavior or the secure code/fix explanation.
5. Do not expose this project to the internet. It deliberately contains insecure code and demo secrets.

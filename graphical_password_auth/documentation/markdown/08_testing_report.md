# Testing Report

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## 1. Introduction

This report describes how GraphiPass was tested and presents the real results of the automated test suite. All results in this report are copied from `documentation/testing/test_results.md`, which is generated automatically by `scripts/run_tests_report.py` from an actual test run. A test is marked PASS only if it actually executed and succeeded in that run.

**Summary of the final run:** 67 tests executed · 67 passed · 0 failed · 0 skipped · execution time 35.32 s.

## 2. Testing objectives

- Verify that registration, enrollment and graphical login work correctly from end to end.
- Verify the click-point algorithm: correct order, tolerance boundary (5 % of the image diagonal) and rejection of malformed input.
- Verify that click points are stored only in encrypted form and never appear in logs, pages or the database in readable form.
- Verify the lockout policy (5 consecutive failures, 5-minute lock), automatic expiry, administrator unlock, request throttling and behaviour under simultaneous requests.
- Verify role-based access control: users cannot open administrator pages, visitors are redirected, and users see only their own records.
- Verify image upload validation, account recovery, profile updates, the quiz and the analytics numbers.
- Verify that the main user interface flows work in a real browser.

## 3. Test environment

| Item | Value |
|---|---|
| Report generated | 2026-12-22 14:27:52 by `scripts/run_tests_report.py` |
| Operating system | Darwin 25.3.0 (macOS) |
| Python | 3.13.12 |
| Django | 5.2.20 |
| Database | SQLite; tests use a temporary file database `test_db.sqlite3` (not in-memory) so that the concurrency test behaves like the real application |
| Encryption key | A throw-away Fernet key generated for each test run |
| Browser | Google Chrome in headless mode, window size 1366 × 900, driver provided by Selenium Manager |

## 4. Testing tools

| Tool | Use |
|---|---|
| Django `TestCase` | Unit and integration tests with the Django test client; each test runs inside a transaction that is rolled back afterwards. A shared base class `GraphiPassTestCase` (in `core/testing.py`) provides helpers to create users, images and credentials |
| Django `TransactionTestCase` | The concurrent-lockout test (TC-LOCK-09), which needs real commits from several threads |
| Python `unittest` | The underlying test framework, assertions and the custom result collector in `scripts/run_tests_report.py` |
| Selenium WebDriver + headless Chrome | Browser-level tests on a live test server (`StaticLiveServerTestCase`); clicks are performed on the real HTML canvas |

## 5. Types of testing performed

| Type | What was tested | Example test cases |
|---|---|---|
| Unit testing | Individual functions: encryption and decryption, distance calculation, point parsing, image validation | TC-ENR-04, TC-ENR-05, TC-TOL-01, TC-TOL-02, TC-IMG-01 |
| Integration testing | Views, services, models and the database working together through HTTP requests | TC-AUTH-01, TC-REG-01, TC-REC-02 |
| Security testing | Encryption at rest, CSRF, generic errors, decoy image, lockout, throttling, access control, token tampering | TC-AUTH-11, TC-AUTH-12, TC-AUTH-15, TC-LOCK-08, TC-AUTHZ-01, TC-REC-03 |
| Boundary testing | Tolerance just inside (4 %) and just outside (6 %); 4 and 6 points instead of 5; minimum image size; maximum file size | TC-AUTH-06, TC-AUTH-07, TC-ENR-02, TC-IMG-02, TC-IMG-04 |
| Negative testing | Empty forms, duplicates, malformed requests, wrong passwords, missing flows | TC-REG-05, TC-AUTH-09, TC-ENR-10 |
| Concurrency testing | 8 simultaneous wrong attempts on one account | TC-LOCK-09 |
| System / UI testing | Complete flows in a real browser | TC-UI-01 to TC-UI-05 |
| Regression testing | The whole suite is re-run after every change with one command | All 67 tests |

## 6. How to run the tests

From the project folder, with the virtual environment active:

```bash
python manage.py test
```

This runs all 67 tests (62 unit and integration tests and 5 Selenium browser tests).

To run the tests and regenerate the report files `documentation/testing/test_results.md` and `documentation/testing/test_results.json`:

```bash
python scripts/run_tests_report.py
```

To run only one app's tests, name the app, for example `python manage.py test security`. The Selenium tests need Google Chrome; Selenium Manager downloads the matching driver automatically. If Chrome is not available the five browser tests are reported as *skipped*, not as passed.

<!-- pagebreak -->

## 7. Test case results

The table below is copied exactly from `documentation/testing/test_results.md`.

| Test case ID | Description | Expected result | Actual result | Status |
|---|---|---|---|---|
| TC-ANA-01 | Create 2 users, 3 successes, 1 failure, 1 lock | Admin overview and evaluation reflect exactly these numbers | As expected | PASS |
| TC-AUTH-01 | Correct image and exact points | HTTP 200, session created, success logged | As expected | PASS |
| TC-AUTH-02 | Sign in using the e-mail address (upper case) instead of username | Login succeeds | As expected | PASS |
| TC-AUTH-03 | Completely different points | HTTP 401, generic message, failure logged without coordinates | As expected | PASS |
| TC-AUTH-04 | Correct points submitted for a different image id | HTTP 401, IMAGE_MISMATCH recorded | As expected | PASS |
| TC-AUTH-05 | Correct points in reverse order | HTTP 401 (order matters) | As expected | PASS |
| TC-AUTH-06 | Every point shifted 40 px (4% of diagonal, inside 5%) | Login succeeds | As expected | PASS |
| TC-AUTH-07 | One point shifted 60 px (6% of diagonal, outside 5%) | Login fails | As expected | PASS |
| TC-AUTH-08 | Only 3 of 5 points submitted | Rejected (INVALID_REQUEST), counts as a failed attempt | As expected | PASS |
| TC-AUTH-09 | Verification request with no points / no image | Rejected, no session created | As expected | PASS |
| TC-AUTH-10 | Verify without first entering a username (no login challenge) | HTTP 400 'session expired' | As expected | PASS |
| TC-AUTH-11 | Sign in as a non-existent user | Same image page shown (decoy), generic failure message | As expected | PASS |
| TC-AUTH-12 | Inspect the graphical login page source | No stored coordinates or encrypted data present | As expected | PASS |
| TC-AUTH-13 | Deactivated user submits correct points | Login refused | As expected | PASS |
| TC-AUTH-14 | Logout via GET and then via POST | GET refused (405); POST ends the session | As expected | PASS |
| TC-AUTH-15 | Verification request without a CSRF token | Rejected with HTTP 403 | As expected | PASS |
| TC-AUTHZ-01 | Ordinary user opens every admin URL | HTTP 403 Forbidden for all | As expected | PASS |
| TC-AUTHZ-02 | Anonymous visitor opens user and admin pages | Redirected to the relevant login page | As expected | PASS |
| TC-AUTHZ-03 | Bob views his history while Alice has attempts | Only Bob's records are shown | As expected | PASS |
| TC-AUTHZ-04 | Ordinary user posts an image upload and delete; admin uploads one | User gets 403; admin upload saved | As expected | PASS |
| TC-AUTHZ-05 | Admin deactivates a user, and tries to deactivate himself | User inactive + audit log; self-change refused | As expected | PASS |
| TC-AUTHZ-06 | Admin login with valid admin, wrong password, and a normal user's password | Only the admin is signed in | As expected | PASS |
| TC-ENR-01 | Enroll 5 valid points with matching confirmation | Credential saved encrypted, user signed in | As expected | PASS |
| TC-ENR-02 | Enroll with 4 points and with 6 points | Rejected (HTTP 400), nothing stored | As expected | PASS |
| TC-ENR-03 | Enroll with a non-existent and an inactive image id | Rejected with 'image not available' | As expected | PASS |
| TC-ENR-04 | Encrypt a point sequence | Stored bytes contain no readable coordinates | As expected | PASS |
| TC-ENR-05 | Decrypt an encrypted sequence | Original image id and points returned in order | As expected | PASS |
| TC-ENR-06 | Re-enroll an existing user via the change-password flow | Old credential replaced, version incremented | As expected | PASS |
| TC-ENR-07 | Decrypt with a different key or tampered data | CredentialDecryptionError raised (no crash, no data leak) | As expected | PASS |
| TC-ENR-08 | Confirmation differs, or two points almost overlap | Both enrollments rejected | As expected | PASS |
| TC-ENR-09 | Change graphical password with a wrong recovery password | Refused; no enrollment session; audit logged | As expected | PASS |
| TC-ENR-10 | POST to enrollment save without an enrollment flow | HTTP 403 | As expected | PASS |
| TC-IMG-01 | Validate an 800×600 JPEG | Accepted; width/height stored automatically | As expected | PASS |
| TC-IMG-02 | Validate a 200×150 image | Rejected as too small | As expected | PASS |
| TC-IMG-03 | Validate a GIF and a fake .jpg text file | Both rejected | As expected | PASS |
| TC-IMG-04 | Validate a file larger than the 5 MB limit | Rejected with a size error | As expected | PASS |
| TC-IMG-05 | Open the enrollment gallery with one active and one inactive image | Only the active image is listed | As expected | PASS |
| TC-LOCK-01 | Three wrong attempts | Consecutive failure counter = 3, account not locked | As expected | PASS |
| TC-LOCK-02 | Five consecutive wrong attempts | 5th response HTTP 423 locked; lock lasts 5 minutes; audit + event logged | As expected | PASS |
| TC-LOCK-03 | Correct points submitted while locked | Rejected (HTTP 423), no session | As expected | PASS |
| TC-LOCK-04 | Correct points after the 5-minute lock has expired | Login succeeds and lock is cleared | As expected | PASS |
| TC-LOCK-05 | Four failures, one success, four more failures | Counter reset by success; account never locked | As expected | PASS |
| TC-LOCK-06 | Administrator unlocks a locked account | Lock removed, counter reset, audit entry written, user can log in | As expected | PASS |
| TC-LOCK-07 | Lock the account, then retry from a brand-new browser session | Still locked | As expected | PASS |
| TC-LOCK-08 | More verification requests than the throttle allows from one IP | HTTP 429 'too many attempts' | As expected | PASS |
| TC-LOCK-09 | 8 simultaneous wrong attempts from parallel threads | All recorded; exactly one lock; 3 blocked as locked | As expected | PASS |
| TC-PRO-01 | User updates name and e-mail on the profile page | Saved; e-mail marked unverified; audit logged | As expected | PASS |
| TC-PRO-02 | Open the e-mailed verification link | E-mail marked verified; link cannot be reused | As expected | PASS |
| TC-QUIZ-01 | Open awareness page and quiz | Both load; five active questions exist (data migration) | As expected | PASS |
| TC-QUIZ-02 | Signed-in user submits all-correct answers | Score 100% computed by server, QuizResult saved | As expected | PASS |
| TC-QUIZ-03 | Anonymous visitor submits one wrong answer set | Score returned (0%), nothing saved | As expected | PASS |
| TC-REC-01 | Request recovery for unknown and known e-mails | Same redirect page; e-mail sent only for real account | As expected | PASS |
| TC-REC-02 | Follow recovery link and enroll new points | New credential stored (v2), old points rejected, link single-use | As expected | PASS |
| TC-REC-03 | Open a recovery link with a tampered token | Invalid-link page (HTTP 400), no enrollment session | As expected | PASS |
| TC-REC-04 | Inspect stored recovery password | Stored as Django PBKDF2 hash, never plaintext | As expected | PASS |
| TC-REG-01 | Register with valid details | Account created, password hashed, redirected to enrollment | As expected | PASS |
| TC-REG-02 | Register with an e-mail already in use (different case) | Rejected with an e-mail error | As expected | PASS |
| TC-REG-03 | Register with an existing username (different case) | Rejected with a username error | As expected | PASS |
| TC-REG-04 | Invalid e-mail, mobile and weak/mismatched password | Each field reports a validation error | As expected | PASS |
| TC-REG-05 | Submit an empty registration form | Required-field errors, no account created | As expected | PASS |
| TC-TOL-01 | Distance of a 0.1 horizontal step on an 800×600 image | Equals 80px / 1000px = 0.08 | As expected | PASS |
| TC-TOL-02 | Parse out-of-range, non-numeric, NaN and missing points | PointValidationError for each | As expected | PASS |
| TC-UI-01 | In Chrome: register, pick an image, click 5 points, confirm them | Redirected to the user dashboard showing the enrolled image | As expected | PASS |
| TC-UI-02 | In Chrome: wrong-order clicks, then correct clicks | Generic error shown first; then signed in to the dashboard | As expected | PASS |
| TC-UI-03 | In Chrome: five wrong attempts | Locked warning displayed and Sign-in disabled | As expected | PASS |
| TC-UI-04 | In Chrome: administrator signs in | Admin dashboard shows statistics and renders 4 Chart.js charts without JS errors | As expected | PASS |
| TC-UI-05 | In Chrome: signed-in ordinary user opens /admin-dashboard/ | 403 Access denied page | As expected | PASS |

<!-- pagebreak -->

## 8. Results by module

| ID prefix | Module | Test file | Tests | Passed | Failed |
|---|---|---|---|---|---|
| TC-REG | Registration (Module 01) | `accounts/tests.py` | 5 | 5 | 0 |
| TC-PRO | Profile and e-mail verification (Module 06) | `accounts/tests.py` | 2 | 2 | 0 |
| TC-REC | Account recovery (Module 12) | `accounts/tests.py` | 4 | 4 | 0 |
| TC-IMG | Image gallery and upload validation (Module 02) | `gallery/tests.py` | 5 | 5 | 0 |
| TC-ENR | Enrollment, encryption and password change (Modules 03, 07) | `authentication/tests.py` | 10 | 10 | 0 |
| TC-TOL | Tolerance algorithm and point validation (Module 04) | `authentication/tests.py` | 2 | 2 | 0 |
| TC-AUTH | Graphical login (Module 04) | `authentication/tests.py` | 15 | 15 | 0 |
| TC-LOCK | Lockout and throttling (Module 05) | `security/tests.py` | 9 | 9 | 0 |
| TC-AUTHZ | Access control and administrator actions (Modules 08, 09) | `security/tests.py` | 6 | 6 | 0 |
| TC-ANA | Analytics and evaluation (Modules 09, 11) | `security/tests.py` | 1 | 1 | 0 |
| TC-QUIZ | Security awareness and quiz (Module 10) | `awareness/tests.py` | 3 | 3 | 0 |
| TC-UI | Browser-level user interface (Selenium) | `tests/test_ui_selenium.py` | 5 | 5 | 0 |
| **Total** | | | **67** | **67** | **0** |

## 9. Critical test cases

Some test cases protect the most important security properties of the system. Their results are illustrated with screenshots of the real application.

### 9.1 Generic failure message (TC-AUTH-03, TC-AUTH-05, TC-UI-02)

Wrong points, the right points in the wrong order and a wrong image all produce HTTP 401 and the same message, "Authentication failed. Please check your image and click sequence and try again." The message does not reveal which point was wrong, and the failure is logged without coordinates.

![Figure 1: Generic failure message after a wrong click sequence](../screenshots/12_login_failed.png)

### 9.2 Account lockout (TC-LOCK-02, TC-LOCK-03, TC-LOCK-07, TC-UI-03)

The fifth consecutive failure returns HTTP 423. The browser shows the lock warning and disables the Sign in button. Even the correct points are refused during the lock, and a new browser session does not remove it because the lock is stored in the database.

![Figure 2: Account locked after five consecutive failures](../screenshots/19_account_locked.png)

### 9.3 Administrator view and unlock (TC-LOCK-06)

The locked account appears on the administrator's Locked Accounts page. Unlocking removes the lock, resets the counter, writes an audit entry and lets the user sign in again.

![Figure 3: Locked accounts page of the administrator dashboard](../screenshots/28_admin_locked_accounts.png)

### 9.4 Other critical results

- **Encryption at rest (TC-ENR-04, TC-ENR-07):** the stored bytes contain no readable coordinates; decryption with a different key or tampered data raises a controlled error without crashing or leaking data.
- **Tolerance boundary (TC-AUTH-06, TC-AUTH-07):** a 40 px shift (4 % of the diagonal) is accepted; a 60 px shift (6 %) is rejected.
- **Concurrency (TC-LOCK-09):** 8 simultaneous wrong attempts from parallel threads were all recorded and produced exactly one lock, with 3 attempts blocked as locked. This confirms that the database transactions and SQLite's `IMMEDIATE` transaction mode prevent the counter from being bypassed.
- **CSRF (TC-AUTH-15):** a verification request without a CSRF token is rejected with HTTP 403.
- **Access control (TC-AUTHZ-01, TC-AUTHZ-02, TC-AUTHZ-03, TC-UI-05):** ordinary users get HTTP 403 for every administrator URL, visitors are redirected to the correct sign-in page, and users see only their own history.
- **Recovery (TC-REC-02, TC-REC-03):** recovery links are single-use and tampered tokens are rejected with HTTP 400.

## 10. Defects found and fixed during testing

Testing found the following real defects. Each was fixed and is now covered by an automated test.

| No. | Defect | How it was found | Cause | Fix | Covered by |
|---|---|---|---|---|---|
| 1 | Submitting an **empty** form (for example the registration form) showed no required-field errors | Test TC-REG-05 failed | Forms were built with `Form(request.POST or None)`. An empty POST produces an empty `QueryDict`, which Python treats as false, so the form stayed **unbound** and was never validated | Forms are now bound whenever `request.method == "POST"`, for example `RegistrationForm(request.POST if request.method == "POST" else None)` | TC-REG-05 |
| 2 | On the administrator dashboard **three of the four charts were blank** | Review of the screenshots captured with Selenium | A page element and the chart JSON data block (`json_script`) shared the same id, `admin-stats`. Because the id was not unique, the chart data could not be read correctly and three charts stayed blank | The duplicated id was renamed so that every id is unique | TC-UI-04 (checks that all 4 Chart.js charts render without JavaScript errors) |
| 3 | A Selenium test was **flaky** (sometimes passed, sometimes failed) | Repeated runs of the browser tests | After the administrator sign-in the test waited for a URL condition, but the sign-in URL `/admin-dashboard/login/` already matched that condition, so the test sometimes continued before the dashboard had loaded | The test now waits for the page content ("Security Overview") instead of the URL | TC-UI-04 |

After these fixes the complete suite passed in every run, with the final result of 67 out of 67.

## 11. Limitations of the testing

- **No load or performance testing** was carried out. The behaviour with many simultaneous users is not measured; only the 8-thread concurrency test exists.
- **No formal usability study** was carried out with real participants. The completion times shown on the evaluation pages come from demonstration and test data, not from a controlled experiment.
- **No penetration test** by an independent security tester was carried out. The security tests check the designed controls but cannot prove the absence of other weaknesses.
- The Selenium tests run only in Google Chrome (headless). Other browsers and real mobile devices were checked manually only through screenshots.
- The demonstration activity created by `seed_demo --with-activity` is simulated and is not evidence of real-world use.

## 12. Conclusion

All 67 automated test cases – 62 unit and integration tests and 5 browser tests – passed on Python 3.13.12 and Django 5.2.20. The tests cover all twelve modules, including the core security properties: encrypted storage of click points, ordered tolerance-based verification, generic error messages, database-backed lockout that is safe under concurrent requests, throttling, CSRF protection and role-based access control. Three real defects found during testing were fixed and are now guarded by automated tests. Within the limitations listed above, the testing shows that GraphiPass works as specified for an educational implementation.

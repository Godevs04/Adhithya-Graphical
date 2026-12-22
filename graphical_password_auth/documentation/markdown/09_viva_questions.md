# Viva Questions and Answers

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

This document prepares the student for the external viva. Answers are short and in simple words. All numbers match the actual project code and the final test run (67 of 67 tests passed).

## Section A – Project basics

### Q1. What is graphical password authentication?

Graphical password authentication is a way of proving who you are by interacting with an image instead of typing text. In this project the user chooses a picture and clicks five points on it in a fixed order. At login the same picture is shown and the user must click the same points in the same order. It is like remembering "the window, then the door, then the boat" in a photograph instead of remembering a word.

### Q2. Why was this topic selected?

Text passwords are often weak, reused or forgotten, and studies on memory show that people usually remember pictures better than random characters. The topic combines user interface design, security, encryption and database work in one project. It also allows a clear live demonstration, which is useful in a viva.

### Q3. What problem does it solve?

It offers an alternative to text passwords that is easier to remember, and it adds protections that simple login systems often miss. The system limits guessing through account lockout and throttling, protects stored credentials with encryption, and records every login attempt so an administrator can see suspicious activity. It does not solve every authentication problem, but it addresses weak memorability and missing monitoring.

### Q4. What are the objectives?

The objectives are: implement click-point enrollment on an image, verify the points in order with a configurable tolerance, encrypt the stored credentials, lock accounts after repeated failures, monitor all login attempts, provide an administrator dashboard with analytics, and evaluate the usability and security limits of graphical passwords. A further objective is complete academic documentation and testing.

### Q5. What are its limitations?

Graphical passwords can be watched by someone standing nearby (shoulder-surfing). Users tend to click obvious spots such as doors, tips of towers or bright objects, which makes passwords easier to guess (hot-spots). Because a tolerance area is needed, the number of practical combinations is smaller than for a long random text password. Clicking accurately can also be harder on small screens or for users with motor difficulties.

### Q6. What is the scope of the project?

The project is an academic web application for a single server with a small number of users. It covers registration, graphical enrollment, graphical login, lockout, account recovery by e-mail link, credential change, user and administrator dashboards, analytics and a security awareness quiz. It is an educational implementation and is not a certified production authentication product.

### Q7. Who are the users of the system?

There are two roles. Ordinary users register, enroll a graphical password, sign in with clicks and view their own security history. Administrators sign in with a username and text password on a separate admin login page and manage users, images, locked accounts, analytics and audit logs.

### Q8. What are the main modules of the project?

The modules are registration and e-mail verification, image gallery, graphical enrollment, graphical login, tolerance verification, account lockout and throttling, user dashboard, graphical password change, login monitoring, administrator dashboard, login analytics (evaluation), account recovery and security awareness with a quiz. In the code these are grouped into Django apps: accounts, gallery, authentication, security, dashboard, awareness and core.

### Q9. What is PassPoints?

PassPoints is a well-known graphical password scheme proposed by Wiedenbeck and colleagues around 2005. The user clicks a sequence of points anywhere on a single image, and login succeeds if each click is within a tolerance of the original point. This project follows the PassPoints idea: one image, five ordered points, and a tolerance circle around each point.

### Q10. How is this different from a normal text-password login?

In a text login the user types a secret string that must match exactly, so the server can store only a hash. Here the user clicks points, which are never exactly the same twice, so the server checks "close enough" with a tolerance. Ordinary users therefore do not type a password at login; they only type their username or e-mail and then click on the picture.

### Q11. Is this project ready for real production use?

No, and the documentation says so honestly. It is an educational implementation that follows good practices such as encryption, lockout, CSRF protection and secure sessions, but it uses SQLite, a single server and an in-memory cache for throttling. A real deployment would need HTTPS, a production database, shared caching, security review and usability studies.

## Section B – Technology

### Q12. What is Python?

Python is a high-level, general-purpose programming language known for readable syntax. It has a large standard library and many third-party packages. In this project Python is used for all server-side logic, including verification, encryption and lockout.

### Q13. What is Django?

Django is a free, open-source web framework written in Python. It provides URL routing, an ORM for databases, a template engine, forms, an authentication system, sessions, and protection against common attacks such as CSRF. It lets a developer build a secure web application without writing everything from scratch.

### Q14. Why was Django selected?

Django comes with a ready, well-tested authentication framework, session handling, password hashing and CSRF protection, which are all important for a security project. Its ORM and migrations make database work simple, and its admin site helps during development. Its clear structure is also easy for a student to explain.

### Q15. What is MVT?

MVT stands for Model–View–Template, the pattern Django follows. The Model describes data and talks to the database, the View contains the logic that handles a request and decides the response, and the Template is the HTML page shown to the user. For example, the graphical login view reads the GraphicalCredential model and renders the graphical_login template.

### Q16. What is ORM?

ORM means Object-Relational Mapping. It lets the program work with database rows as Python objects instead of writing SQL by hand. For example, `GraphicalCredential.objects.filter(user=user).first()` fetches a user's credential without writing a SELECT statement. The ORM also uses parameterised queries, which protects against SQL injection.

### Q17. What is a migration?

A migration is a Python file that describes a change to the database structure, such as creating a table or adding a column. Django generates migrations from the models, and `python manage.py migrate` applies them to the database. This project also uses a data migration to insert the five security quiz questions.

### Q18. What is SQLite?

SQLite is a lightweight relational database stored in a single file (here `db.sqlite3`). It needs no separate database server and is built into Python. It supports SQL, transactions and foreign keys, which is enough for this project.

### Q19. What is HTML Canvas?

The HTML Canvas is an HTML5 element that provides a drawing area controlled by JavaScript. In this project the selected image is drawn on a canvas, and JavaScript captures the user's clicks and draws numbered markers and tolerance circles on top of the image during enrollment.

### Q20. What is JavaScript?

JavaScript is the programming language that runs inside the web browser and makes pages interactive. Here it captures clicks on the canvas, converts them to normalised coordinates, supports undo and reset, sends the points to the server as JSON with the fetch API, and draws the Chart.js charts.

### Q21. What is Pillow?

Pillow is a Python library for opening and processing images. In this project it checks every uploaded authentication image: it verifies that the file is a real JPEG, PNG or WEBP image, reads its width and height, and rejects images smaller than 400 by 300 pixels. The stored width and height are later used for tolerance calculation.

### Q22. What is Fernet encryption?

Fernet is a symmetric encryption recipe from the Python cryptography library. It encrypts data with AES-128 in CBC mode and adds an HMAC-SHA256 signature, so the data is both secret and protected against tampering. The same key is used to encrypt and decrypt, so the key must be kept private.

### Q23. What is Bootstrap?

Bootstrap 5 is a CSS framework with ready-made layout grids, buttons, forms, cards and modals. It makes the interface responsive, so pages work on desktop and mobile screens. Bootstrap Icons supplies the icons used in the menus and dashboards.

### Q24. What is Chart.js?

Chart.js is a JavaScript library that draws charts on HTML canvas elements. The administrator dashboard uses it for four charts: successful versus failed attempts, daily login activity, user registrations and image category distribution. The data for the charts is prepared by Django on the server.

### Q25. What is Selenium?

Selenium is a tool that controls a real web browser automatically, like a robot user. It can open pages, click buttons and check what appears on screen. This project has five Selenium tests that run in headless Google Chrome and check complete user and administrator journeys.

### Q26. What is a virtual environment and what is the .env file?

A virtual environment is a private folder of Python packages for one project, so its library versions do not conflict with other projects. The `.env` file stores secret settings such as the Django SECRET_KEY and the Fernet encryption key outside the source code. The `.env` file must never be committed to Git or shared.

### Q27. Why does the browser send JSON to the server?

The click points are a list of numbers, and JSON is a simple text format for sending such structured data. The browser sends the image id and the five points as JSON with the fetch API, and the server replies with JSON saying success or failure. This allows the page to show messages without reloading.

## Section C – Technical implementation

### Q28. How is a graphical password created?

After registration the user chooses an image from the gallery of active images. On the canvas the user clicks five points in order; undo and reset buttons are available and numbered markers with tolerance circles are shown. The user then repeats the same five clicks on a confirm step, like typing a new password twice. The server validates the points, checks that the confirmation matches and that no two points are too close, then encrypts and saves them.

### Q29. How are click coordinates captured?

JavaScript listens for clicks (and keyboard selection) on the canvas. For each click it reads the mouse position and subtracts the canvas position obtained from `getBoundingClientRect()`. It then divides by the displayed width and height to get values between 0 and 1. The canvas is sized to the exact aspect ratio of the image, so the canvas area equals the displayed picture.

### Q30. What are normalised coordinates?

Normalised coordinates express a position as a fraction of the image size instead of in pixels. For example, x = 0.5 and y = 0.25 means half-way across and a quarter of the way down. Because the picture may be shown at different sizes on a laptop and a phone, normalised values make the same password work on any screen size.

### Q31. How is tolerance calculated?

A click is accepted if its distance from the enrolled point is at most 5 percent of the image diagonal. The server converts both normalised points back into real pixel proportions using the image's stored width and height, calculates the straight-line distance, and divides it by the diagonal. On an 800 by 533 image the diagonal is about 961 pixels, so the tolerance radius is about 48 pixels. The percentage is configurable with `GP_TOLERANCE_PERCENT`.

### Q32. Why does enrollment reject points that are too close together?

If two points are closer than the tolerance radius, their accepted circles overlap and the password becomes ambiguous and easier to guess. The function `points_too_close` checks every pair of points and rejects such a sequence. This encourages users to pick clearly separate points.

### Q33. How are credentials encrypted?

The image id and the five normalised points are put into a small JSON object and encrypted with Fernet. Only the encrypted bytes are saved in the `encrypted_coordinate_data` field of GraphicalCredential. The key is read from the `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` environment variable, which is separate from Django's SECRET_KEY. Even someone who opens the database file sees only unreadable ciphertext.

### Q34. How does the application verify a login?

The user first enters a username or e-mail, and the server remembers it in the session as a login challenge and shows the image. After five clicks, the browser sends the points to `/graphical-verify/`. Inside one database transaction the server checks the lockout status, decrypts the stored points, confirms the image id matches, and compares each submitted point with the enrolled point at the same position. If all are within tolerance the user is logged in; otherwise a failure is recorded and the lockout counter increases.

### Q35. Why does the order of points matter?

The comparison pairs the first click with the first enrolled point, the second with the second, and so on. If the order were ignored, anyone who saw the five spots could enter them in any sequence, and the number of possible passwords would be much smaller. The test case TC-AUTH-05 confirms that the correct points in reverse order are rejected.

### Q36. Why are all points checked without stopping at the first wrong one?

If the program stopped at the first wrong point, a wrong first point would give a slightly faster reply than a wrong fifth point. An attacker could measure these response times to learn which points are correct. Checking all five points every time removes this timing clue, and the message never says which point was wrong.

### Q37. How does session management work?

Django sessions store a session id in a cookie and the session data on the server. After a successful login, Django's `login()` function creates a new session key to prevent session fixation. The session cookie is HttpOnly and SameSite=Lax, lasts at most one hour and expires when the browser closes. Logout is allowed only by POST and flushes the whole session.

### Q38. How does account lockout work?

Each user has an AccountLockout row in the database that counts consecutive failed attempts. After 5 failures in a row the account is locked for 5 minutes, the time is stored in `lockout_until`, and an audit event is written. During the lock even correct clicks are refused with HTTP 423. A successful login resets the counter, the lock lifts automatically when the time passes, and an administrator can unlock it early. Because the state is in the database, clearing cookies or changing browser does not remove the lock.

### Q39. What is throttling and how is it implemented?

Throttling limits how many requests one client can send in a short time. The verification endpoint allows 20 requests per 60 seconds from one IP address; extra requests get HTTP 429. The counter is kept in Django's local-memory cache (LocMemCache), not in the database. Lockout protects one account, while throttling slows down one device trying many accounts.

### Q40. How are concurrent requests handled?

If two wrong attempts arrived at the same moment, both might read the old failure count and the lockout could be bypassed. To prevent this, the login check runs inside `transaction.atomic()`, the lockout row is fetched with `select_for_update()`, and SQLite is configured with the "IMMEDIATE" transaction mode so each transaction takes the write lock at the start. Requests are therefore processed one after another. Test TC-LOCK-09 sends 8 parallel wrong attempts and confirms exactly one lock.

### Q41. How does account recovery work?

The user enters an e-mail address on the recovery page and always sees the same "check your inbox" message, whether or not the account exists. If the account exists, a link with a signed token is e-mailed (printed in the terminal in development). The link expires after 30 minutes and includes the credential version, so once the user enrolls a new graphical password the link stops working. Completing recovery also resets the failed-attempt counter.

### Q42. Why does a recovery password exist?

Ordinary users log in with clicks, but sensitive actions such as changing the graphical password need an extra confirmation. At registration the user sets a recovery password, which is stored hashed with Django's PBKDF2 password hasher in the normal password field. Before re-enrolling, the user must re-enter it, so a person who finds an unattended signed-in session cannot quietly change the graphical password.

### Q43. How does changing the graphical password work?

A signed-in user opens the change page and enters the recovery password. If it is correct, an enrollment flow with purpose "change" starts and the user chooses an image and five new points. The old encrypted data is replaced and `credential_version` increases by one. The old click points are never displayed, and a wrong recovery password is recorded in the audit log.

### Q44. How is role-based access control implemented?

Each user has a role of USER or ADMIN, kept consistent with Django's staff flag. Custom decorators check the role before a view runs: user pages need a signed-in user, and administrator pages need an active staff user. An ordinary user who opens an admin URL receives HTTP 403 Forbidden, which is verified by test TC-AUTHZ-01.

### Q45. How was the project tested?

Testing used Django TestCase (built on Python unittest) for unit and integration tests and Selenium for browser tests. There are 67 automated tests: 62 unit/integration tests and 5 Selenium tests, covering enrollment, login, tolerance, lockout, throttling, concurrency, authorisation, images, recovery, quiz and analytics. In the final run all 67 passed in about 35 seconds, and the results are saved in `documentation/testing/test_results.md`.

### Q46. How are uploaded images validated?

An administrator uploads images through the image management page. The server accepts only JPEG, PNG or WEBP files up to 5 MB and at least 400 by 300 pixels. Pillow opens the file to confirm it is a real image, so a text file renamed to .jpg is rejected. The width and height are stored automatically.

## Section D – Database

### Q47. Explain the database schema.

The main tables are User (custom user with full name, e-mail, mobile, role and e-mail-verified flag), AuthenticationImage (title, file, width, height, category, active flag), GraphicalCredential (user, image, encrypted coordinate data, version), LoginAttempt (each login event with result and safe failure reason), AccountLockout (failure count and lock times per user), SecurityAuditLog (security actions such as enrollment and unlock), QuizQuestion and QuizResult. Django's own tables for sessions and permissions are also present.

### Q48. What are primary keys and foreign keys?

A primary key is a column that uniquely identifies each row, like a roll number for a student; Django adds an automatic `id` primary key to every table. A foreign key is a column that stores the primary key of a row in another table, creating a link between them. For example, `LoginAttempt.user` is a foreign key to the User table.

### Q49. Explain the relationship between users and graphical credentials.

It is a one-to-one relationship: each user has at most one GraphicalCredential, and each credential belongs to exactly one user. If the user is deleted, the credential is deleted too (CASCADE). The credential also has a foreign key to AuthenticationImage, which is many-to-one, because many users may choose the same image.

### Q50. Why is SQLite suitable?

SQLite needs no installation or separate server, so the project is easy to run on any examiner's laptop. It supports transactions, foreign keys and the IMMEDIATE locking mode used for safe lockout counting. For a small academic system with few users it is fast enough. For many users at the same time, a server database such as PostgreSQL would be better.

### Q51. Why does GraphicalCredential use PROTECT for the image foreign key?

PROTECT stops an image from being deleted while any credential uses it, because deleting it would make those users unable to log in. When an administrator tries to delete an image that is in use, the application deactivates it instead, hiding it from the gallery while keeping existing passwords working.

### Q52. What is stored in LoginAttempt, and what is never stored?

LoginAttempt stores the user (if known), the username typed, time, success flag, event type, whether the account became locked, a safe failure reason and the completion time in milliseconds. It never stores the clicked coordinates, so the log cannot be used to rebuild anyone's password. Failure reasons are general categories such as "click sequence did not match", never "point 3 was wrong".

### Q53. What is credential_version?

It is a number in GraphicalCredential that starts at 1 and increases each time the user re-enrolls. It shows on the dashboard how many times the password has changed. It is also mixed into the recovery token, so any old recovery link becomes invalid after a new enrollment.

### Q54. Why is the coordinate data stored in a BinaryField?

Fernet produces encrypted bytes, not readable text, so a binary field is the natural column type. The field is not editable in forms, and the data is only decrypted on the server at the moment of verification. No decrypted coordinates are saved anywhere.

### Q55. What is a database transaction?

A transaction is a group of database operations that succeed or fail together, following the ACID properties. If anything goes wrong in the middle, all changes are rolled back. In this project enrollment and login verification run inside transactions so the credential, lockout counter and logs always stay consistent.

### Q56. What is the AccountLockout table and why is it separate from User?

AccountLockout keeps the consecutive failure count, the time of locking, the lock end time, a locked flag and the total number of lockouts for each user. Keeping it separate keeps the User table clean and lets the lockout row be locked on its own during verification. It has a one-to-one link with User.

## Section E – Security

### Q57. What is brute force?

A brute-force attack tries every possible password, or a very large number of them, until one works. It is like trying every key on a big key ring. In this project lockout after 5 failures and throttling of 20 requests per minute per IP make online brute force very slow.

### Q58. What is a dictionary attack?

A dictionary attack tries a list of the most likely passwords, such as common words or "123456", instead of every combination. For graphical passwords the "dictionary" would be the most popular click spots on an image. Lockout limits how many guesses an attacker can make, but users should still avoid obvious points.

### Q59. What is shoulder-surfing?

Shoulder-surfing means watching someone's screen or hands while they enter a password. With click-based passwords an observer may see where the user clicks. The project reduces the risk a little by not showing markers or numbers during login, only a brief flash, but it cannot stop someone who watches carefully or records a video.

### Q60. Can graphical passwords prevent shoulder-surfing completely?

No. Click-point passwords are actually quite visible because the positions on a picture are easy to notice. Hiding markers during login helps against casual glances only. Stronger protection would need techniques such as challenge-response schemes, randomised layouts or combining with another factor, which are listed as future work.

### Q61. Why is credential encryption required?

If the database file is copied or leaked, plain coordinates would reveal every user's password immediately. Encryption makes the stored data unreadable without the key. Fernet also detects tampering, so a modified record fails to decrypt instead of being accepted.

### Q62. Why are the coordinates encrypted instead of hashed?

A hash can only check an exact match, which works for typed text passwords. Clicks are never exactly the same twice, so the server needs the original numbers to calculate the distance and decide if a click is "close enough". Therefore reversible, authenticated encryption is used. This is a known trade-off of tolerance-based schemes, and it is why protecting the key is so important.

### Q63. What happens if the encryption key is lost?

The stored credentials can no longer be decrypted, so no ordinary user can log in with clicks. The system does not crash; it records a "stored credential could not be read" failure that does not count towards lockout. Users must then use account recovery to enroll a new graphical password. For this reason the key must be backed up securely and never changed casually.

### Q64. Why is the encryption key separate from Django's SECRET_KEY?

The two keys have different jobs: SECRET_KEY signs sessions and tokens, while the Fernet key protects stored credentials. Keeping them separate means changing one does not break the other, and a leak of one key does not automatically expose everything. Both are kept in the `.env` file, outside the source code.

### Q65. How are failed attempts monitored?

Every login attempt, successful or not, is saved in LoginAttempt with a safe reason. Users see their own history on the security history page and recent failures on their dashboard. Administrators see all activity, a failed-attempts page, a locked-accounts page, charts and analytics with date filters, and an audit log of security actions.

### Q66. What is a hot-spot attack?

Hot-spots are parts of an image that many people are likely to click, such as a door, the tip of a tower or a bright object. An attacker can build a list of these popular spots for an image and try them first, which works like a dictionary attack. This is a known weakness of PassPoints-style schemes; using images with many detailed areas and educating users helps reduce it.

### Q67. Roughly how many possible graphical passwords are there, and why does tolerance reduce this number?

For an 800 by 533 image the tolerance circle has a radius of about 48 pixels, so the picture contains roughly 59 separate circle-sized regions. Five ordered points then give about 59 × 58 × 57 × 56 × 55, which is around 600 million combinations (about 29 bits) in theory. A larger tolerance makes each region bigger, so there are fewer distinct regions and fewer combinations; a smaller tolerance increases security but makes login harder. In practice hot-spots reduce the real number further, so this is an upper estimate, smaller than for a long random text password.

### Q68. Why does the system show a decoy image for unknown usernames?

If the login page showed an error for unknown usernames, an attacker could discover which accounts exist (user enumeration). Instead, an unknown username receives a decoy image chosen by an HMAC of the typed identifier, so the same unknown name always gets the same picture. Real and fake accounts therefore look the same, and the final error message is identical.

### Q69. Why are generic error messages used?

Messages such as "point 3 was wrong" or "this user does not exist" would help an attacker. The system always says "Authentication failed. Please check your image and click sequence and try again." The detailed safe reason is only stored in the log for the administrator. The recovery page also shows the same message for known and unknown e-mail addresses.

### Q70. What is CSRF and how is it prevented?

CSRF (Cross-Site Request Forgery) tricks a signed-in user's browser into sending an unwanted request from another website. Django's CSRF middleware requires a secret token on every POST request; the JavaScript reads this token and sends it with the JSON request. Test TC-AUTH-15 confirms that a verification request without the token is rejected with HTTP 403.

### Q71. Are click coordinates ever exposed or logged?

No. The login page never contains the stored coordinates or encrypted data, which test TC-AUTH-12 checks. Coordinates are not written to LoginAttempt, the audit log or the application log, and error messages do not include them. They exist in plain form only briefly in server memory during verification.

### Q72. What is HMAC?

HMAC (Hash-based Message Authentication Code) combines a secret key with a hash function such as SHA-256 to produce a tag that only the key holder can create. Fernet uses HMAC-SHA256 to detect tampering, Django's recovery and verification tokens are signed with HMAC, and the decoy image is chosen using an HMAC of the identifier.

## Section F – Project demonstration

### Q73. Explain the architecture.

The project follows a three-tier, client–server design using Django's MVT pattern. The presentation layer is HTML templates with Bootstrap, the Canvas API and Chart.js running in the browser. The application layer is Django views and service modules for authentication, encryption, lockout and analytics, split into apps such as accounts, gallery, authentication, security, dashboard and awareness. The data layer is SQLite accessed through the Django ORM, with images stored in the media folder.

### Q74. Explain the graphical enrollment workflow.

The user registers with name, e-mail, username, optional mobile number and a recovery password, and a verification link is sent. An enrollment session valid for 30 minutes starts and the user chooses an image from the gallery. The user clicks five points with markers and tolerance circles visible, then confirms by clicking them again. The server validates the count and range of points, checks the confirmation and spacing, encrypts and saves the credential, writes an audit entry and signs the user in.

### Q75. Explain the login workflow.

The user enters a username or e-mail on the login page. The server stores a login challenge in the session (valid for 5 minutes) and shows the user's image, or a decoy if the account is unknown. The user clicks five points without visible markers and the browser sends them as JSON. The server checks throttling, the challenge, lockout status and the points within tolerance in order, records the attempt, and either logs the user in or returns a generic failure or lock message.

### Q76. Explain the administrator dashboard.

The administrator signs in at `/admin-dashboard/login/` with a username and password, under the same lockout policy. The dashboard shows eight live statistics and four Chart.js charts: successful versus failed attempts, daily activity for 14 days, registrations for 30 days and image category distribution. Separate pages manage users (activate or deactivate), images (add, edit, remove or deactivate), login activity, failed attempts, locked accounts with an unlock button, analytics, audit logs and settings.

### Q77. What are the limitations of this project?

It uses SQLite and a local-memory cache, so it is designed for one server and a small number of users. Click-point passwords remain open to shoulder-surfing and hot-spot guessing, and need precise clicking. Coordinates must be stored with reversible encryption, so security depends on keeping the key safe. No formal usability study with many real users was carried out, and e-mail uses the console backend by default.

### Q78. What would you improve in the future?

Possible improvements are multi-factor authentication, shoulder-surfing-resistant schemes such as cued click points or persuasive cued click points, image hot-spot analysis to warn users about predictable points, a PostgreSQL database with a shared cache like Redis, storing keys in a key management service, and a proper usability study. A mobile app and an accessibility-focused alternative login could also be added.

### Q79. What does the seed_demo command do?

`python manage.py seed_demo` loads the sample images and creates demonstration accounts, including an administrator and the `lockout.demo` test account. With `--with-activity` it also creates 14 days of simulated login activity, clearly labelled as demo data, so the charts are not empty. It also clears any existing locks.

### Q80. What will you do if something fails during the demonstration?

If an account is already locked, I will sign in as administrator and unlock it from the locked accounts page. If the database is in a bad state, I can rerun `seed_demo --with-activity`. All front-end libraries are stored locally, so no internet connection is needed, and screenshots in the documentation can be shown as a backup.

## Five-minute project explanation script

**[0:00 – 0:40] Introduction**

Good morning. My project is titled "Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring", and the application is called GraphiPass. Instead of typing a text password, a user proves their identity by clicking five points on a picture in a fixed order. I built it as a Django web application with an SQLite database.

**[0:40 – 1:20] Problem and motivation**

Text passwords are a well-known weak point. People choose short passwords, reuse them on many sites, or forget them. Research shows that humans remember images better than random characters. At the same time, many simple login systems do not stop repeated guessing and do not record who tried to log in. My project tries to address both problems. It follows the well-known PassPoints idea from research, where a password is a sequence of click points on one image, and adds encryption, lockout and monitoring around it.

**[1:20 – 2:20] How the graphical password works**

When a user registers, they pick an image from a gallery of twelve pictures in six categories. On an HTML canvas they click five points, and each point shows a number and a tolerance circle. They then click the same points again to confirm. JavaScript converts every click into normalised coordinates between zero and one, so the password works on any screen size. At login, the user types a username or e-mail, sees their picture, and clicks the same five points in the same order. The server accepts a click if it is within five percent of the image diagonal from the original point. On a typical 800 by 533 image, that is about 48 pixels. All five points are always checked, so the response time does not reveal which point was wrong.

**[2:20 – 3:20] Security features**

Because clicks are never exactly the same, coordinates cannot be hashed like text passwords, so I encrypt them with Fernet, which uses AES-128 and an HMAC-SHA256 signature. The key is stored in an environment file, separate from Django's secret key. After five consecutive failures the account is locked for five minutes; this is stored in the database, so clearing cookies does not help an attacker. The verification is done inside a database transaction, so even simultaneous requests cannot bypass the counter. There is also throttling of twenty requests per minute per IP address, generic error messages, a decoy image for unknown usernames, CSRF protection and secure sessions. Clicked coordinates are never logged.

**[3:20 – 4:10] Monitoring and administration**

Every attempt is recorded with a safe failure reason. Users can see their own history on their dashboard. The administrator dashboard shows eight live statistics and four Chart.js charts, and has pages for users, images, failed attempts, locked accounts with an unlock button, analytics with date filters and an audit log. There is also account recovery by a single-use e-mail link that expires in thirty minutes, and a security awareness page with a five-question quiz. If a user wants to change their graphical password, they must first re-enter a recovery password, which is stored hashed with PBKDF2, so an unattended signed-in session cannot be misused to change the credential.

**[4:10 – 4:40] Testing**

I wrote 67 automated tests using Django TestCase and Selenium. They cover enrollment, tolerance inside and outside five percent, wrong order, lockout, concurrent requests, throttling, authorisation, image validation, recovery and analytics. In the final run, all 67 tests passed. For example, one test moves every point by four percent of the diagonal and expects success, and another moves one point by six percent and expects failure.

**[4:40 – 5:00] Limitations and conclusion**

The system has honest limitations: click-point passwords can be observed by shoulder-surfing, users may choose obvious hot-spots, and the project is designed for academic use on one server. In future I would add multi-factor authentication and shoulder-surfing-resistant schemes. Thank you; I will now demonstrate the application.

## Ten-minute demonstration script

Prepare everything in the checklist of the separate demonstration guide before the examiner arrives. Keep the terminal running `runserver` visible, because verification e-mails are printed there.

**[0:00 – 0:45] Homepage**

- Open `http://127.0.0.1:8000/`.
- Scroll through the landing page and point at the "how it works" steps.
- Say: "This is the public homepage. It explains the three steps: choose an image, click five points, and sign in by repeating them."

**[0:45 – 1:45] Register a new user**

- Click Register. Fill in full name, e-mail, a new username, optional mobile number and a recovery password.
- Say: "The recovery password is not used for normal login. It is hashed with PBKDF2 and is only used to confirm sensitive actions like changing the graphical password."
- Submit and point at the terminal: "A verification e-mail is printed here because the console e-mail backend is used for development."

**[1:45 – 2:15] Select an image**

- The gallery opens. Show the category filter, then choose a detailed photograph.
- Say: "Only images that the administrator has marked active are shown. I choose a picture with many distinct details."

**[2:15 – 3:30] Enroll five points**

- Click five clearly separate points. Show the numbered markers and the circles. Use Undo once to show it works, then add the point again.
- Say: "Each circle is the tolerance area, five percent of the image diagonal. At login a click anywhere inside the circle is accepted. The order is shown by the numbers. Points that are too close together are rejected because their circles would overlap."

**[3:30 – 4:00] Confirm**

- Click Continue to confirm and click the same five points again in order. Submit.
- Say: "Like typing a new password twice, I confirm the sequence. The server now encrypts the points with Fernet and stores only the ciphertext."

**[4:00 – 4:30] User dashboard**

- The user dashboard opens. Show the enrollment status, version 1, and the activity timeline.
- Say: "I am signed in. The dashboard shows my image, credential version, sign-in counts and recent security activity."

**[4:30 – 4:45] Logout**

- Click Logout. Say: "Logout is a POST request and the whole session is cleared."

**[4:45 – 5:30] Login with the same image and points**

- Click Login, type the new username, continue. The image appears without markers.
- Click the five points in order.
- Say: "Notice that no numbers or circles appear now, only a brief flash, to reduce shoulder-surfing. The points are sent to the server, which checks each one within tolerance and in order." The dashboard opens.

**[5:30 – 6:00] Incorrect login (wrong order)**

- Log out, log in again with the same username, and click the correct five points in a different order.
- Say: "The points are the right places but in the wrong order, so the login fails. The message is generic and does not tell which point was wrong. The attempt is recorded and the failure counter increases."
- Then sign in correctly once, which resets the counter.

**[6:00 – 6:45] Lockout with the test account**

- Log out. Enter the username `lockout.demo` (its correct credential is in the README; it is not needed here).
- Click five random points and submit, five times.
- Say: "After five consecutive failures the account is locked for five minutes. Even the correct points are now refused. The lock is stored in the database, so a new browser or clearing cookies does not remove it."

**[6:45 – 7:15] User dashboard and security history**

- Sign in again as the newly registered user. Open Security History.
- Say: "Here the user sees their own successful and failed attempts with time and a safe reason. Click coordinates are never stored in this log."

**[7:15 – 7:45] Admin login and dashboard charts**

- Log out. Open `/admin-dashboard/login/` and sign in as the administrator (credentials in the README).
- Say: "Administrators use a separate username and password login with the same lockout policy. The dashboard shows eight live statistics and four charts: successful versus failed attempts, daily activity, registrations and image categories."

**[7:45 – 8:15] Login analytics**

- Open Analytics and change the date range.
- Say: "This evaluation module calculates total attempts, success rate, average completion time, lockout events and failure reasons for any date range. The older data was created by the seed command and is labelled as simulated."

**[8:15 – 8:45] Image management**

- Open Images. Show the list and the Add image form.
- Say: "The administrator can add, edit or remove images. Pillow checks that each upload is a real JPEG, PNG or WEBP image of at least 400 by 300 pixels and at most 5 MB. An image that is in use is deactivated instead of deleted so existing users can still log in."

**[8:45 – 9:15] Locked accounts and unlock**

- Open Locked Accounts. Show `lockout.demo` with its remaining time. Click Unlock and confirm.
- Say: "The administrator can remove a lock early. This action is written to the audit log."
- Optionally open Audit Logs to show the unlock entry.

**[9:15 – 9:35] Security awareness quiz**

- Open Security Awareness, scroll the topics, then answer the quiz.
- Say: "This page teaches users about strong graphical passwords, hot-spots and shoulder-surfing. The quiz gives instant feedback and the score is calculated on the server."

**[9:35 – 10:00] Explain encryption and lockout (closing)**

- Say: "To summarise the security: click points are stored only as Fernet ciphertext using AES-128 and HMAC-SHA256, with a key kept separate from Django's secret key. Encryption is used instead of hashing because tolerance needs the original values. Five consecutive failures lock the account for five minutes inside a database transaction, so parallel requests cannot bypass it. Thank you."

## Likely examiner follow-ups and tips

- Be ready to open `authentication/services.py` and point at `normalized_distance` and `sequences_match`; they are short and easy to explain.
- If asked "why not hash?", answer: clicks are never exactly equal, so the server needs the original numbers to measure distance.
- If asked "what if someone steals the database?", answer: they get only Fernet ciphertext; without the key in `.env` it is unreadable, and tampering is detected.
- If asked "what if someone watches you?", admit that shoulder-surfing is a real limitation; hidden markers only help against casual observation.
- If asked to change the tolerance, explain the `GP_TOLERANCE_PERCENT` setting in `.env` and the trade-off between security and ease of use.
- If asked about the test count, say 67 tests (62 unit/integration and 5 Selenium), all passed in the final run.
- Never claim the system is "unhackable" or production-ready; say it is an educational implementation that follows good security practices.
- Do not read the demo credentials aloud or show the README during the presentation; register a fresh account instead.
- If you do not know an answer, say so honestly and explain how you would find out, rather than guessing.

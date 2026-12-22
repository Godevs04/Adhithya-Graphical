# Demonstration Script

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

This guide describes how to prepare and present a ten-minute live demonstration of GraphiPass to the external examiner. Demo credentials are listed only in the project README and must not be shown during the presentation.

## 1. Pre-demo checklist

Complete these steps at least fifteen minutes before the examiner arrives.

1. Open a terminal in the `graphical_password_auth` folder.
2. Activate the virtual environment: `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\activate` on Windows.
3. Confirm that the `.env` file is present and contains `DJANGO_SECRET_KEY` and `GRAPHICAL_PASSWORD_ENCRYPTION_KEY`. If it is missing, run `python manage.py generate_encryption_key --write` and then reseed (step 5). Never change the key of an existing database, because stored credentials would no longer decrypt.
4. Apply migrations: `python manage.py migrate`.
5. Load demo data and simulated history: `python manage.py seed_demo --with-activity`. This also clears any existing account locks.
6. Start the server: `python manage.py runserver`.
7. Open `http://127.0.0.1:8000/` in Chrome or Edge and check that the homepage loads.
8. Set browser zoom to 100 percent (or 110 percent on a projector) so the image is large enough to click accurately.
9. Close other browser tabs, notifications and unrelated applications.
10. Keep the terminal window visible beside the browser, because verification and recovery e-mails are printed there by the console e-mail backend.
11. Decide in advance which image and which five clearly separate points you will use for the new demo user, and practise them once.
12. Keep the README open on your own device only, in case you need the administrator credentials.

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py seed_demo --with-activity
python manage.py runserver
```

## 2. Ten-minute demonstration

| Step | Time | Action | What to say |
|---|---|---|---|
| 1. Homepage | 0:00 – 0:45 | Open the homepage and scroll to the "How it works" section. | "This is GraphiPass. Instead of typing a password, users click five points on a picture in order." |
| 2. Register | 0:45 – 1:45 | Click Register, fill in name, e-mail, a new username and a recovery password, then submit. Point at the terminal. | "The recovery password is hashed with PBKDF2 and is only used for sensitive actions. The verification e-mail appears in the terminal." |
| 3. Select image | 1:45 – 2:15 | In the gallery, choose a detailed photograph. | "Only active images chosen by the administrator are offered." |
| 4. Enroll five points | 2:15 – 3:30 | Click five separate points. Show the numbered markers and circles; use Undo once. | "Each circle is the tolerance, five percent of the image diagonal. Order matters, and points that are too close are rejected." |
| 5. Confirm | 3:30 – 4:00 | Click Continue to confirm, repeat the five clicks, submit. | "Like typing a new password twice. The server encrypts the points with Fernet and stores only ciphertext." |
| 6. Dashboard | 4:00 – 4:30 | Show enrollment status, version 1 and the activity list. | "The dashboard shows my image, credential version and recent security activity." |
| 7. Logout | 4:30 – 4:45 | Click Logout. | "Logout is a POST request that clears the whole session." |
| 8. Login | 4:45 – 5:30 | Enter the username, then click the same five points in order. | "No markers are shown during login to reduce shoulder-surfing. The server checks every point within tolerance and in order." |
| 9. Incorrect login | 5:30 – 6:00 | Log out, log in again and click the correct points in a different order. Then sign in correctly once. | "Right places, wrong order, so it fails with a generic message. A correct login resets the failure counter." |
| 10. Lockout | 6:00 – 6:45 | Log out. Enter `lockout.demo` and submit five random click sequences. | "After five consecutive failures the account is locked for five minutes. The lock is stored in the database, so a new browser does not help." |
| 11. Security history | 6:45 – 7:15 | Sign in as the new user and open Security History. | "Users see their own attempts with safe reasons. Click coordinates are never stored." |
| 12. Admin login and charts | 7:15 – 7:45 | Log out, open `/admin-dashboard/login/`, sign in as administrator. | "Administrators use a username and password with the same lockout policy. Here are eight live statistics and four charts." |
| 13. Login analytics | 7:45 – 8:15 | Open Analytics and change the date range. | "This shows attempts, success rate, average completion time, lockouts and failure reasons. Older data is simulated by the seed command." |
| 14. Image management | 8:15 – 8:45 | Open Images and show the Add image form. | "Pillow validates every upload. An image in use is deactivated rather than deleted." |
| 15. Locked accounts | 8:45 – 9:15 | Open Locked Accounts, click Unlock for `lockout.demo`, confirm. Optionally open Audit Logs. | "The administrator can lift a lock early, and the action is recorded in the audit log." |
| 16. Awareness quiz | 9:15 – 9:35 | Open Security Awareness and answer the quiz. | "Users learn about hot-spots and shoulder-surfing. The quiz gives instant feedback." |
| 17. Closing | 9:35 – 10:00 | Return to the admin dashboard. | Deliver the closing statement in section 4. |

## 3. Backup plan

| Problem | What to do |
|---|---|
| `lockout.demo` is already locked before step 10 | Sign in as administrator and unlock it on the Locked Accounts page, or rerun `python manage.py seed_demo --with-activity`. |
| Your new demo user becomes locked by mistake | Unlock it from the administrator Locked Accounts page, or wait five minutes for the lock to expire automatically. |
| Login keeps failing for the new user | Use account recovery: enter the e-mail, copy the link from the terminal and enroll new points. Explain that this is the recovery feature. |
| "Too many attempts from this device" (HTTP 429) | The throttle allows 20 verification requests per 60 seconds per IP address. Wait one minute, then continue, and explain the throttling feature. |
| "Your login session expired" | The login challenge lasts five minutes. Start again from the login page. |
| Charts are empty | Run `python manage.py seed_demo --with-activity` and refresh the page. |
| Server stopped or port busy | Restart with `python manage.py runserver`, or use another port such as `python manage.py runserver 8001`. |
| No internet connection | No action needed. Bootstrap, Bootstrap Icons and Chart.js are stored locally in `static/vendor/`, so the application runs fully offline. |
| Browser or laptop failure | Show the application screenshots in `documentation/screenshots/` and the test results in `documentation/testing/test_results.md`. |
| Examiner asks to see the tests | Run `python manage.py test` (67 tests; the final recorded run passed all 67 in about 35 seconds). |

## 4. Closing statement

"To conclude, GraphiPass demonstrates a complete graphical password system. Users enroll five ordered points on an image, and the server verifies each click within a tolerance of five percent of the image diagonal using normalised coordinates. The points are stored only as Fernet ciphertext, using AES-128 and HMAC-SHA256, with a key kept separate from Django's secret key. Five consecutive failures lock an account for five minutes inside a database transaction, and every attempt is monitored without storing coordinates. All 67 automated tests passed. The system still has known limitations, such as shoulder-surfing and hot-spot guessing, which I have identified as areas for future work. Thank you."

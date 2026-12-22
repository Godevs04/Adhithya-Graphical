# Administrator Manual

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## 1. About this manual

This manual is for the administrator of GraphiPass. Administrators manage users and authentication images and monitor login activity, failed attempts, locked accounts and audit logs. Administrators do **not** use a graphical password: they are Django staff (or superuser) accounts and sign in with a username and a conventional password on a separate administrator sign-in page.

GraphiPass is an educational implementation built for academic demonstration. It is not a certified production authentication product.

Who counts as an administrator? Any **active** account with Django's `is_staff` or `is_superuser` flag set. The `role` field of such an account is set to `ADMIN` automatically. Every administrator page checks this; a signed-in ordinary user who opens an administrator URL gets the page "403 – Access denied", and a visitor who is not signed in is redirected to the administrator sign-in page.

## 2. Creating an administrator account

There are two ways to create an administrator.

### 2.1 With createsuperuser (recommended for a real installation)

1. Open a terminal in the project folder and activate the virtual environment.
2. Run `python manage.py createsuperuser`.
3. Enter a **username**, an **e-mail address**, a **full name** (required by this project) and a **password** twice.

```bash
python manage.py createsuperuser
```

The password is checked by Django's password validators and stored only as a PBKDF2 hash.

### 2.2 With seed_demo (for demonstrations)

`python manage.py seed_demo` creates twelve authentication images, one demonstration administrator and four synthetic demonstration users. Adding `--with-activity` also simulates 14 days of login attempts so that the charts have data (this data is labelled as simulated demo data). `--reset` removes the demo users and all login and audit logs first.

```bash
python manage.py seed_demo --with-activity
```

The demonstration administrator's username and password are listed in `README.md` for development only. Do not use demonstration credentials on any computer that other people can reach, and do not show them in the final presentation.

## 3. Administrator sign-in

1. Open `http://127.0.0.1:8000/admin-dashboard/login/` (or click **Administrator? Use the administrator sign in** on the normal sign-in page).
2. Enter the **Username** and **Password**.
3. Click **Sign in**.

![Figure 1: Administrator sign-in page](../screenshots/21_admin_login.png)

Important behaviour:

- A wrong password, an unknown username or the password of a non-administrator account all produce the same message: "Invalid administrator credentials."
- Administrator sign-in attempts are logged (event type "Administrator login") and use **the same lockout policy** as graphical sign-in: after 5 consecutive failures the account is locked for 5 minutes.
- Too many attempts from one computer within a minute produce "Too many attempts. Please wait a minute."

After signing in you arrive at the administrator dashboard. The left sidebar contains: **Dashboard**, **Analytics**, **User Management**, **Image Management**, **Login Activity**, **Failed Attempts**, **Locked Accounts**, **Audit Logs**, **Settings** and **Django Admin**. The top bar shows the **Admin console** label, a **View site** button that opens the public site, and the account menu (your initials) with links to your own dashboard, profile and **Logout**. On a phone or narrow window the sidebar is hidden; tap the menu button (three lines) at the top left to open it. Confirmation messages appear briefly as notifications in the bottom-right corner.

## 4. Dashboard

The **Security Overview** page (`/admin-dashboard/`) is calculated live from the database. Nothing is hard-coded.

### 4.1 The eight statistics

| Statistic | Meaning |
|---|---|
| Registered users | Number of ordinary (non-administrator) accounts |
| Active users | Ordinary accounts that are active |
| Inactive users | Ordinary accounts that were deactivated |
| Active images | Authentication images currently offered in the gallery |
| Authentication attempts | All graphical and administrator login attempts |
| Successful attempts | Login attempts that succeeded |
| Failed attempts | Login attempts that failed |
| Currently locked accounts | Accounts whose lock has not yet expired |

### 4.2 The four charts

| Chart | What it shows |
|---|---|
| Successful vs failed attempts | Proportion of successful and failed login attempts |
| Daily login activity (last 14 days) | Successful and failed attempts per day |
| User registrations (last 30 days) | New ordinary users per day |
| Image category distribution | Active images and enrolled users per category |

Below the charts, **Latest authentication events** lists the eight most recent attempts (with a **View all** link), and **Locked right now** lists up to five locked accounts with an **Unlock** button. The buttons **Analytics** and **Add image** at the top of the page are shortcuts.

![Figure 2: Administrator dashboard](../screenshots/22_admin_dashboard.png)

## 5. User management

Open **User Management** (`/admin-dashboard/users/`). The table shows, for each account: name, username and e-mail, role, enrolled image (or "Not enrolled"), number of attempts and failures, lock state, join date, status and an action button. Fifteen users are shown per page.

To find users:

1. Type part of a username, full name or e-mail in the search box.
2. Choose a status (**All statuses**, **Active**, **Inactive**) and a role (**All roles**, User, Administrator).
3. Click **Filter**.

To deactivate or activate a user:

1. Click **Deactivate** (or **Activate**) in the user's row.
2. A confirmation dialog appears, for example "Deactivate asha? They will be signed out and unable to sign in."
3. Click the confirm button in the dialog. Click **Cancel** to abort.
4. A message such as "Account 'asha' is now inactive." confirms the change, and an audit entry ("User deactivated" or "User activated") is written.

Rules:

- You cannot change the status of your own account (your row shows **You** instead of a button; the server also refuses with "You cannot change the status of your own account.").
- Only a superuser can change another superuser.
- Deactivation is used instead of deletion, so the account's history is kept.

![Figure 3: User management](../screenshots/23_admin_users.png)

## 6. Image management

Open **Image Management** (`/admin-dashboard/images/`). Each card shows the image, status (Active / Inactive), category, title, description, size in pixels and how many users have enrolled with it. You can search by title or description and filter by category and status. Twelve images are shown per page.

![Figure 4: Image management](../screenshots/24_admin_images.png)

### 6.1 Adding an image

1. Click **Add image**.
2. Fill in **Title** (at least 3 characters, must be unique), **Category**, **Image** file, **Description**, **Alt text** (read by screen readers), **Attribution** (photographer or licence) and tick **Active (visible in the gallery)** if users should see it.
3. Click **Save image**.

![Figure 5: Add image form](../screenshots/25_admin_image_add.png)

Upload rules (checked on the server):

- Format must be **JPEG, PNG or WEBP**. The file is opened with Pillow, so renaming another file to `.jpg` does not work; corrupted files are rejected.
- Maximum size **5 MB**.
- Minimum dimensions **400 × 300 pixels**.
- Width and height are recorded automatically.

Possible error messages are "Image file is too large. The maximum size is 5 MB.", "The uploaded file is not a valid image.", "Unsupported image format. Allowed formats: JPEG, PNG, WEBP." and "Image is too small … Minimum size is 400×300 pixels."

Tip: images with plenty of distinct details make better graphical passwords.

### 6.2 Editing an image

1. Click **Edit** on the image card.
2. Change the title, category, description, alt text, attribution or active status.
3. Click **Save image**. An "Image updated" audit entry is written.

The edit page shows how many users use the image. **If at least one user has enrolled with an image, its file cannot be replaced.** The users' click points belong to the old picture; replacing it would lock them out. The form then shows "This image is used by N user(s). Add a new image instead of replacing the file."

### 6.3 Removing an image

1. Click **Remove** on the image card.
2. Confirm in the dialog.

What happens depends on whether the image is in use:

- **Not in use:** the image and its file are deleted permanently and an "Image removed" audit entry is written.
- **In use by enrolled users:** the image is **deactivated instead of deleted** (hidden from the gallery). The message "'Title' is used by enrolled users, so it was deactivated (hidden from the gallery) instead." is shown. Users who already use it can still sign in with it.

## 7. Login activity

Open **Login Activity** (`/admin-dashboard/login-activity/`). Each row shows: timestamp (date with the time underneath), account (the attempted username, with "Linked to <user>" or "No matching account" underneath), event (Graphical login, Administrator login, Account locked), result (Success / Failed), safe failure reason, lockout flag and duration (time to complete in milliseconds).

Filters:

- Search text (attempted username or linked username).
- Result: **All results**, **Successful**, **Failed**.
- Event type: **All events** or a specific event.
- Start date and end date.

Click **Filter** to apply and **Reset** to clear the filters. Submitted click coordinates are never stored in these records.

![Figure 6: Login activity](../screenshots/26_admin_login_activity.png)

## 8. Failed attempts and reasons

Open **Failed Attempts** (`/admin-dashboard/failed-attempts/`). It uses the same table and filters as Login Activity, shows only failed attempts and adds a **reason** filter. The reasons are safe classifications that never reveal which point was wrong:

| Reason (as shown) | Meaning |
|---|---|
| Click sequence did not match | Correct image, but points or order wrong |
| Wrong image submitted | A different image id was submitted |
| Malformed or incomplete submission | Not exactly five valid points |
| Unknown account | The username or e-mail does not exist |
| Account inactive | The account is deactivated |
| Account temporarily locked | Attempt during a lock, or the lock event itself |
| No graphical password enrolled | The account has no graphical credential |
| Stored credential could not be read | Decryption failed, for example after the encryption key changed |
| Login session expired | Verification without a valid login challenge |
| Too many requests | Request throttling was triggered |
| Invalid administrator credentials | Wrong administrator password |
| Account is not an administrator | A non-staff account tried the administrator sign-in |

![Figure 7: Failed attempts](../screenshots/27_admin_failed_attempts.png)

A sudden rise of "Unknown account" or "Click sequence did not match" for one account may indicate a guessing attack.

## 9. Locked accounts and unlocking

Open **Locked Accounts** (`/admin-dashboard/locked-accounts/`).

- **Currently locked** lists every account whose lock has not expired: user and e-mail, failed attempts, locked at, locked until, remaining seconds and an **Unlock** button.
- **Lockout history** lists up to 20 accounts that have ever been locked, with total lockouts, most recent lock, current counter and state.

Locks expire automatically after 5 minutes. To unlock an account earlier:

1. Click **Unlock** in the account's row (also available in the **Locked right now** panel on the dashboard).
2. Confirm the dialog "Unlock username before the lockout expires? Their failure counter will be reset."
3. The message "Account '…' has been unlocked." appears. The lock and the failure counter are cleared and an "Account unlocked by administrator" audit entry is written.

Before unlocking, make sure the request really comes from the account owner.

![Figure 8: Locked accounts](../screenshots/28_admin_locked_accounts.png)

## 10. Analytics and evaluation

Open **Analytics** (`/admin-dashboard/analytics/`). The **Evaluation & Analytics** page shows, for all recorded login attempts in the chosen period:

- Login attempts, Successful, Failed, Success rate.
- Avg. completion time and the average time of successful sign-ins.
- Lockout events and the number of attempts blocked while locked.
- A **Daily authentication attempts** chart and a **Failure reasons** list.
- A section on the **Limitations of graphical authentication**.

By default the last 30 days are shown. Enter **From** and **To** dates and click **Apply** to change the period (at most 366 days), or click **Last 30 days** to return to the default.

![Figure 9: Analytics](../screenshots/29_admin_analytics.png)

## 11. Audit logs

Open **Audit Logs** (`/admin-dashboard/audit-logs/`). Every security-relevant action is listed with timestamp, event, actor (or "system"), affected account and description. Search by description or username and filter by event type, then click **Filter**.

Recorded events: User registered, E-mail verified, Graphical password enrolled, Graphical password changed, Account recovery requested, Account recovery completed, Profile updated, Logged out, Account locked, Account unlocked by administrator, User activated, User deactivated, Image added, Image updated, Image removed and Recovery-password confirmation failed.

![Figure 10: Audit logs](../screenshots/30_admin_audit_logs.png)

## 12. Settings (read-only)

Open **Settings** (`/admin-dashboard/settings/`). This page only **shows** the configuration; it cannot be changed in the browser. The values are read from environment variables (the `.env` file) when the server starts. To change a value, edit `.env` and restart the server.

| Setting | Default | `.env` variable |
|---|---|---|
| Click points per password | 5 | `GP_CLICK_POINTS` |
| Tolerance radius | 5 % of the image diagonal | `GP_TOLERANCE_PERCENT` |
| Max consecutive failures | 5 | `GP_MAX_FAILED_ATTEMPTS` |
| Lockout duration | 5 minutes | `GP_LOCKOUT_MINUTES` |
| Throttle | 20 requests per 60 seconds | `GP_THROTTLE_MAX_REQUESTS`, `GP_THROTTLE_WINDOW_SECONDS` |
| Login challenge lifetime | 300 seconds | `GP_LOGIN_CHALLENGE_SECONDS` |

The **Platform** panel also shows whether the encryption key is configured, the number of stored graphical credentials, the session lifetime (60 minutes, ends when the browser closes), the recovery link lifetime (30 minutes), the e-mail back-end, the image upload rules and whether debug mode is on.

![Figure 11: Settings](../screenshots/31_admin_settings.png)

Changing the number of click points or the tolerance affects all users. Existing credentials were created with the old settings, so plan such changes carefully (users may need to re-enroll).

## 13. Django admin site

The **Django Admin** link (`/django-admin/`) opens Django's built-in administration site for low-level data maintenance by staff users. It lists users, authentication images, graphical credentials, login attempts, account lockouts, audit logs, quiz questions and quiz results.

- Graphical credentials are **read-only** there, and the encrypted coordinate data is deliberately not displayed.
- Login attempts and audit-log entries cannot be edited.
- Quiz questions can be added or edited there.

For everyday work use the GraphiPass administrator dashboard, which writes audit entries for every action.

## 14. Backup and the encryption key

### 14.1 What to back up

| Item | Location | Why |
|---|---|---|
| Database | `db.sqlite3` | All accounts, credentials, logs and quiz data |
| Uploaded images | `media/authentication_images/` | The pictures users enrolled with |
| Configuration and keys | `.env` | `DJANGO_SECRET_KEY` and `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` |

To back up, stop the server (or make sure no one is signing in) and copy these files to a safe location. To restore, copy them back and start the server.

```bash
cp db.sqlite3 backups/db-2026-12-22.sqlite3
cp -r media backups/media-2026-12-22
```

### 14.2 Why the encryption key matters

The click points of every user are encrypted with the Fernet key `GRAPHICAL_PASSWORD_ENCRYPTION_KEY`. This key is deliberately separate from Django's `SECRET_KEY` and is not stored in the database.

- If the key is **lost or changed**, no stored graphical password can be decrypted. Sign-in attempts then fail with the reason "Stored credential could not be read" (these failures do not count towards lockout), and every user must re-enroll through account recovery.
- If the key **and** the database are stolen together, an attacker could decrypt the click points. Store backups of `.env` separately from backups of the database and protect both.
- `python manage.py generate_encryption_key --write` never overwrites an existing key, for this reason.
- Never commit `.env` to Git or send it by e-mail.

## 15. Administrator checklist

| Task | When |
|---|---|
| Review Failed Attempts and Locked Accounts | Daily during use |
| Check Audit Logs for unexpected changes | Weekly |
| Back up `db.sqlite3`, `media/` and `.env` | Before every demonstration and after major changes |
| Deactivate accounts that are no longer needed | As required |
| Deactivate images that are no longer wanted (instead of replacing files in use) | As required |
| Keep `.env` private | Always |

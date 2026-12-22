# User Manual

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## 1. About this manual

This manual explains, step by step, how an ordinary user works with GraphiPass. In GraphiPass you do not type a password to sign in. Instead you choose a picture and click **five points on it, in a fixed order**. The next time you sign in you click the same five points in the same order. Small differences are accepted: a click counts as correct if it is within 5 % of the image diagonal from the point you chose.

GraphiPass is an educational implementation built for academic demonstration. It is not a certified production authentication product.

The manual covers:

- Installing and starting the application (section 2)
- Registering and creating your graphical password (sections 3 to 5)
- Signing in, failed attempts and lockout (sections 6 and 7)
- Your dashboard, profile, security history and evaluation (sections 8 to 10)
- Changing your graphical password (section 11)
- Security awareness and the quiz (section 12)
- Recovering your account (section 13)
- Signing out (section 14)
- Troubleshooting and frequently asked questions (section 15)

## 2. Installing and starting the application

These steps are normally done once by the person who runs the server (for example the student presenting the project). You need Python 3.11 or later.

1. Open a terminal and go to the project folder `graphical_password_auth`.
2. Create a virtual environment: `python -m venv .venv`
3. Activate it. On Windows: `.venv\Scripts\activate`. On macOS or Linux: `source .venv/bin/activate`
4. Install the packages: `pip install -r requirements.txt`
5. Create the secret keys: `python manage.py generate_encryption_key --write` (this creates the `.env` file with a Django secret key and the Fernet encryption key)
6. Create the database: `python manage.py migrate` (this also inserts the five quiz questions)
7. Load the demonstration images and accounts: `python manage.py seed_demo --with-activity`
8. Start the server: `python manage.py runserver`
9. Open a browser at `http://127.0.0.1:8000/`

```bash
cd graphical_password_auth
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py generate_encryption_key --write
python manage.py migrate
python manage.py seed_demo --with-activity
python manage.py runserver
```

Demonstration accounts exist after step 7. Their details are listed in `README.md` and are for development only. For a demonstration it is better to register a fresh account, as described below.

The landing page explains the idea of graphical passwords and offers the **Get Started** and **Sign in** buttons.

![Figure 1: Landing page](../screenshots/01_landing_page.png)

The **About** page describes the project, and **Security Awareness** explains the security ideas behind it (see section 12).

![Figure 2: About page](../screenshots/02_about_page.png)

## 3. Registering an account

1. Click **Get Started** on the landing page (or open `/register/`).
2. Fill in the form fields described in the list below.
3. Tick **I understand this is an academic demonstration system.**
4. Click **Continue to graphical password**.

The form fields are:

- **Full name** – at least 3 characters.
- **E-mail address** – must not already be used by another account (capital letters do not matter).
- **Username** – at least 4 characters; letters, digits and the characters @ . + - _ only; must not already be taken.
- **Mobile number (optional)** – 10 to 15 digits, with an optional leading +.
- **Recovery password** and **Confirm recovery password** – at least 8 characters, not entirely numeric, not a common password and not too similar to your username or e-mail. This password is stored only as a secure hash. You will not use it to sign in; it is asked for only when you change your graphical password.

If something is wrong, the form shows a message under the field concerned, for example "This username is already taken." or "The two recovery passwords do not match." If you submit an empty form, every required field is marked.

![Figure 3: Registration page](../screenshots/04_registration_page.png)

After a successful registration GraphiPass also sends an e-mail verification link. In the local demonstration set-up, e-mails are not really sent; they are printed in the terminal window where `python manage.py runserver` is running. Copy the link into the browser to verify your address. The link is valid for 30 minutes.

## 4. Choosing your image

After registration you see **Choose your authentication image**.

1. Optionally use the category buttons (**All images**, Nature, Animals, Landscapes, Buildings, Abstract patterns, Flowers) to filter the pictures.
2. Pick a picture with plenty of details you can remember.
3. Click **Select this image**.

![Figure 4: Image gallery](../screenshots/05_image_gallery.png)

Tip: avoid pictures where only one or two spots stand out, because other people may guess the same spots.

## 5. Creating your graphical password

The enrollment page has two steps.

### 5.1 Step 1 of 2 – Create

1. Click **five memorable points** on the picture. Each click shows a numbered marker and a shaded circle. The circle is the tolerance area (5 % of the image diagonal) – a later click anywhere inside it will be accepted.
2. The counter shows how many points you have chosen, for example "3 / 5 points selected".
3. Use **Undo last** to remove the most recent point or **Reset all** to start again.
4. The order is part of the password. Remember which point is first, second, and so on.
5. Keep the points apart. If two circles overlap, the server will reject the sequence with "Two of your points are too close together. Choose clearly separate points."
6. When five points are chosen, click **Continue to confirm**.

![Figure 5: Enrollment in progress](../screenshots/06_enrollment_progress.png)

![Figure 6: Five points selected](../screenshots/07_enrollment_five_points.png)

You can also use the keyboard: click on (or tab to) the image, move the cross-hair with the arrow keys (hold Shift to move faster), press Enter to select a point and Backspace to undo.

If you change your mind about the picture, click **Choose a different image**.

### 5.2 Step 2 of 2 – Confirm

1. The markers are now hidden. Click the same five points again, in the same order. This checks that you really remember them, just like typing a new text password twice.
2. Click **Save graphical password**.
3. If the confirmation clicks match, the message "Graphical password saved securely. Redirecting…" appears and you are taken to your dashboard, already signed in.
4. If they do not match, you see "The confirmation clicks did not match your chosen points. Please try again." and the page returns to Step 1. Click **Choose points again** at any time to restart.

![Figure 7: Confirming the points](../screenshots/08_enrollment_confirm.png)

Your points are converted to positions between 0 and 1, encrypted with Fernet on the server and never shown again – not even to administrators.

![Figure 8: User dashboard after first sign-in](../screenshots/09_user_dashboard_first_login.png)

The enrollment session is valid for 30 minutes. If it expires, you see "Your enrollment session has expired." In that case sign in again, or use account recovery.

## 6. Signing in

Signing in has two steps.

### 6.1 Step 1 – Tell GraphiPass who you are

1. Click **Sign in** in the navigation bar (or open `/login/`).
2. Type your **username or e-mail address** (capital letters do not matter).
3. Click **Continue**.

![Figure 9: Login – enter username or e-mail](../screenshots/10_login_identifier.png)

### 6.2 Step 2 – Click your points

1. Your picture appears with the heading **Click your 5 points in order**.
2. Click your five points in the correct order. **No markers are drawn** – this protects you from people watching your screen. Only the progress indicator ("0 / 5", "1 / 5" …) changes.
3. Use **Undo** to remove the last click or **Clear** to start again.
4. When all five points are clicked, the **Sign in** button becomes active. Click it.
5. If the points are correct you see "Verified! Signing you in…" and arrive at your dashboard.

![Figure 10: Graphical login in progress](../screenshots/11_graphical_login_progress.png)

If the page shows a different account name under "Signing in as", click **Not you? Change account**.

You must finish step 2 within 5 minutes of step 1. Otherwise you see "Your login session expired. Please start again." and are sent back to step 1.

## 7. Failed sign-in and account lockout

### 7.1 Failed attempt

If the image or the points are wrong, GraphiPass always shows the same message:

"Authentication failed. Please check your image and click sequence and try again."

The message never tells you which point was wrong. This is deliberate, so that an attacker learns nothing from a failure. The clicks are cleared and you can try again.

![Figure 11: Failed sign-in attempt](../screenshots/12_login_failed.png)

Note: if you type a username that does not exist, GraphiPass still shows a picture. This also is deliberate – it prevents strangers from finding out which usernames are registered.

### 7.2 Lockout

After **5 consecutive failed attempts** the account is **locked for 5 minutes**. You see a message such as:

"This account is temporarily locked because of repeated failed attempts. Please try again in about 5 minutes."

The **Sign in** button is disabled. During the lock even the correct points are refused. The lock is stored on the server, so closing the browser or using another browser does not remove it.

![Figure 12: Account locked](../screenshots/19_account_locked.png)

What you can do:

- Wait until the lock time has passed. The lock is lifted automatically and you can try again.
- Ask the administrator to unlock the account early.
- If you have forgotten your points, use account recovery (section 13).

A successful sign-in resets the failure counter to zero. If too many sign-in requests come from the same computer in a short time (more than 20 in one minute), you may also see "Too many attempts from this device. Please wait a minute."

## 8. Your dashboard

After signing in you arrive at the **Dashboard** ("Welcome," followed by your name). It shows:

- **Successful sign-ins** and **Failed attempts (all time)**.
- **Previous successful sign-in** (or "First sign-in").
- **Graphical password** status, for example "Enrolled · v1".
- Your profile card with links to **My Profile** and **History**.
- Your **Authentication image** title, category and the date it was last changed.
- **Recent failed sign-in attempts** with a **View all** link.
- **Recent security activity** (for example "Graphical password enrolled").
- **Security recommendations** and a link to the security quiz.

If your e-mail is not verified yet, a banner with a **Resend link** button is shown. If there were failed attempts since your last successful sign-in, a warning suggests changing your graphical password if it was not you.

![Figure 13: User dashboard](../screenshots/13_user_dashboard.png)

## 9. Your profile

Open **My Profile** from the user menu (top right). The page shows your name, username, role, e-mail verification status, join date, last login, account status and your authentication image with its version number.

To edit your details:

1. Change **Full name**, **E-mail address** or **Mobile number**. (Usernames cannot be changed.)
2. Click **Save changes**.
3. You see "Profile updated successfully." If you changed the e-mail address it becomes unverified and a new verification link is sent.

![Figure 14: Profile page](../screenshots/14_profile.png)

## 10. Security history and evaluation

### 10.1 Security history

Click **Security History** in the navigation bar. The page lists every sign-in attempt on your account with the date and time, the result (for example "Successful sign-in", "Failed sign-in attempt", "Blocked – account was locked" or "Account temporarily locked"), the type and the lockout status. Use the **All**, **Successful** and **Failed** buttons to filter the list. The **Account activity** panel lists your recent security events. Clicked coordinates are never recorded, and you can only ever see your own records.

![Figure 15: Security history](../screenshots/15_security_history.png)

### 10.2 Evaluation

Click **Evaluation** in the navigation bar to see **My Authentication Evaluation**, calculated from the real attempts on your account:

- Login attempts, Successful, Failed and Success rate.
- Avg. completion time (how long you take to click your points).
- Lockout events.
- A **Daily authentication attempts** chart and a **Failure reasons** list.
- A short explanation of the **Limitations of graphical authentication** (observation attacks, memorability, guessing and hot-spots).

By default the page shows the last 30 days. Choose dates in **From** and **To** and click **Apply** to change the period, or click **Last 30 days** to return to the default.

![Figure 16: Personal evaluation page](../screenshots/16_user_evaluation.png)

## 11. Changing your graphical password

1. Click **Change graphical password** on the dashboard, on the profile page or in the user menu.
2. The page shows the title of your current image. Your current points are never displayed.
3. Enter your **Recovery password** and click **Confirm and continue**.
4. If the recovery password is wrong you see "The recovery password is incorrect." (Several quick wrong tries cause "Too many attempts. Please wait a minute and try again.")
5. If it is correct, the image gallery opens. Choose an image (it may be the same one or a new one) and create and confirm five new points exactly as in section 5.
6. You see "Your graphical password has been changed. Use the new image and points next time." The version number of your graphical password increases by one.

![Figure 17: Confirming the change with the recovery password](../screenshots/17_change_password_confirm.png)

If you have forgotten your recovery password, use the **Use e-mail recovery** link on the same page.

## 12. Security awareness and quiz

### 12.1 Security Awareness page

Open **Security Awareness** in the navigation bar. It explains eight topics: text-based passwords, graphical passwords, dictionary attacks, brute-force attempts, shoulder-surfing, account lockout, credential protection and usability. A table compares conventional text passwords with click-point graphical passwords, and a short section explains why graphical passwords are not a silver bullet.

![Figure 18: Security awareness page](../screenshots/03_security_awareness.png)

### 12.2 Security quiz

1. Click **Start the quiz** (or **Quiz** / **Security Quiz** in the menu).
2. Answer the five multiple-choice questions. After each answer you get instant feedback with a short explanation.
3. At the end **Your score** is shown. The score is calculated on the server.
4. Click **Try again** to retake the quiz, or **Review topics** to go back to the awareness page.

If you are signed in, your result is saved and shown under **Your previous results** and on your dashboard. Visitors who are not signed in see their score, but it is not saved. The quiz is purely educational and never touches your real credentials.

![Figure 19: Quiz with instant feedback](../screenshots/18_quiz_feedback.png)

## 13. Account recovery

Use account recovery if you have forgotten your image or your points.

1. On the sign-in page click **Forgot your points?** (or **Recover your account** on the image page), or open `/account/recovery/`.
2. Enter your **Registered e-mail address** and click **Send recovery link**.
3. The page **Check your inbox** appears. It looks the same whether or not the e-mail address belongs to an account, so nobody can use this page to discover accounts.
4. In the local demonstration set-up the e-mail is printed in the terminal running `python manage.py runserver`. Copy the link from there into your browser.
5. The page says "Identity verified. Please create a new graphical password." Choose an image and create and confirm five new points (section 5).
6. You see "Account recovered. Please sign in with your new graphical password." Sign in as described in section 6.

![Figure 20: Account recovery page](../screenshots/20_account_recovery.png)

Important points about the recovery link:

- It is valid for **30 minutes**.
- It works **only once**: after you have set a new graphical password the same link stops working.
- Your previous graphical password is never shown or sent by e-mail.
- Completing recovery also clears the failed-attempt counter.
- An expired or altered link shows "This link is no longer valid" with a **Request a new link** button.

## 14. Signing out

1. Open the user menu (your initials, top right).
2. Click **Logout**.
3. You see "You have been signed out securely." and return to the landing page.

Your session also ends automatically after one hour or when you close the browser.

## 15. Using GraphiPass on a mobile phone

The pages adapt to small screens. On a touch screen, tap your points instead of clicking them; everything else works in the same way.

![Figure 21: Graphical login on a mobile screen](../screenshots/33_mobile_graphical_login.png)

## 16. Troubleshooting and frequently asked questions

| Problem or question | Explanation and solution |
|---|---|
| "Authentication failed…" although I am sure my points are right | Check that you clicked in the correct **order** and close enough to each point (within the tolerance circle you saw during enrollment). Click **Clear** and try again calmly. |
| The account is locked | Wait 5 minutes, ask the administrator to unlock it, or use account recovery. |
| "Your login session expired. Please start again." | More than 5 minutes passed between entering your username and clicking Sign in. Enter your username again. |
| "Too many attempts from this device. Please wait a minute." | Too many sign-in requests came from your computer in one minute. Wait one minute. |
| I see a picture I do not recognise | Check the username under "Signing in as". If it is wrong, click **Not you? Change account**. An unknown username always shows a picture too. |
| I did not receive the verification or recovery e-mail | In the local set-up e-mails are printed in the terminal window running the server. Look there. |
| "This link is no longer valid" | The link is older than 30 minutes or was already used. Request a new link. |
| "Your enrollment session has expired." | The enrollment page was left open for more than 30 minutes. Sign in again (to change the password) or start account recovery. |
| "Two of your points are too close together." | Choose points whose tolerance circles do not overlap. |
| Can the administrator see my points? | No. Points are stored only in encrypted form and are never shown to anyone. |
| Can I sign in with my e-mail address instead of my username? | Yes. Either works, and capital letters do not matter. |
| Can I use the keyboard instead of the mouse? | Yes. Focus the image, move with the arrow keys (Shift = faster), press Enter to select and Backspace to undo. |
| Why is there a recovery password if I sign in with pictures? | It protects sensitive actions: nobody can change your graphical password from an unattended signed-in browser without knowing it. |
| I forgot my recovery password | Use e-mail account recovery to set a new graphical password. |
| My account was deactivated | Only an administrator can reactivate it. Contact the administrator. |

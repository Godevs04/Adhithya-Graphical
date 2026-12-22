# Data Dictionary

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## 1. Introduction

This data dictionary describes every table that GraphiPass stores in its SQLite database (`db.sqlite3`). The information is taken directly from the Django models (`models.py`) and the generated migrations (`migrations/0001_initial.py` in each app), so it matches the running system exactly.

How to read the tables:

- **Data type** shows the Django field class first and the SQLite column type that Django creates second.
- **Key** uses PK (primary key), FK (foreign key) and UK (unique key). A one-to-one field is both FK and UK.
- **Constraints / default** lists `NULL` permission, default values, maximum lengths, validators and `on_delete` behaviour.
- Fields marked "blank" may be left empty in forms. Text fields that are blank are stored as an empty string, not `NULL`.
- Every table has an automatic primary key `id` of type `BigAutoField` (setting `DEFAULT_AUTO_FIELD`).
- SQLite stores `PositiveIntegerField` and `PositiveSmallIntegerField` with a `CHECK (value >= 0)` constraint.

The database contains eight application tables:

| Model | Django app | SQLite table |
|---|---|---|
| User | accounts | `accounts_user` |
| AuthenticationImage | gallery | `gallery_authenticationimage` |
| GraphicalCredential | authentication | `authentication_graphicalcredential` |
| LoginAttempt | security | `security_loginattempt` |
| AccountLockout | security | `security_accountlockout` |
| SecurityAuditLog | security | `security_securityauditlog` |
| QuizQuestion | awareness | `awareness_quizquestion` |
| QuizResult | awareness | `awareness_quizresult` |

Django also creates its own framework tables (for example `django_session`, `auth_group`, `auth_permission`, `django_content_type`, `django_admin_log`, `django_migrations`) and two link tables for the user's groups and permissions. These are standard Django tables and are not described field by field here.

![Figure: ER diagram](../diagrams/er/er_diagram.png)

<!-- pagebreak -->

## 2. Table: User (`accounts_user`)

**Purpose.** Stores every account of the application – ordinary users and administrators. The model extends Django's `AbstractUser`, so it keeps Django's password hashing, permissions and admin support. For ordinary users the `password` column holds the hashed *recovery password*, which is used only to confirm sensitive actions such as changing the graphical password; the everyday sign-in uses the graphical password stored in `GraphicalCredential`. Administrators are Django staff users and sign in with username and password. When a user is saved, the `role` field is set automatically from the staff flags and the e-mail address is stored in lower case.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique row identifier |
| password | CharField / varchar(128) | – | NOT NULL, max 128 | Django password hash (PBKDF2) of the recovery or administrator password; never plain text |
| last_login | DateTimeField / datetime | – | NULL allowed, blank | Date and time of the last Django `login()` call |
| is_superuser | BooleanField / bool | – | NOT NULL, default False | Has all permissions without explicit assignment |
| username | CharField / varchar(150) | UK | NOT NULL, unique, max 150, `UnicodeUsernameValidator` (letters, digits and @ . + - _); registration additionally requires at least 4 characters and case-insensitive uniqueness | Login name; cannot be changed on the profile page |
| first_name | CharField / varchar(150) | – | NOT NULL, blank allowed, max 150 | Inherited from `AbstractUser`; not used by the application (full_name is used instead) |
| last_name | CharField / varchar(150) | – | NOT NULL, blank allowed, max 150 | Inherited from `AbstractUser`; not used by the application |
| is_staff | BooleanField / bool | – | NOT NULL, default False | Designates whether the user can log into the admin site; staff users are administrators |
| is_active | BooleanField / bool | – | NOT NULL, default True | Inactive accounts cannot sign in; administrators deactivate instead of deleting |
| date_joined | DateTimeField / datetime | – | NOT NULL, default `timezone.now` | Registration date and time; default ordering is newest first |
| full_name | CharField / varchar(150) | – | NOT NULL, max 150; registration requires at least 3 characters | Name shown in the interface |
| email | EmailField / varchar(254) | UK | NOT NULL, unique, max 254, stored in lower case | E-mail address used for verification and recovery; may be used to sign in |
| mobile_number | CharField / varchar(16) | – | NOT NULL, blank allowed, max 16, regex `^\+?[0-9]{10,15}$` | Optional mobile number (10–15 digits, optional leading +) |
| role | CharField / varchar(10) | – | NOT NULL, default `USER`, choices `USER`, `ADMIN` | Kept consistent with `is_staff` / `is_superuser` on every save |
| email_verified | BooleanField / bool | – | NOT NULL, default False | True after the user opens a valid verification link; reset to False when the e-mail changes |
| groups | ManyToManyField / link table `accounts_user_groups` | FK | Blank allowed | Django permission groups (inherited) |
| user_permissions | ManyToManyField / link table `accounts_user_user_permissions` | FK | Blank allowed | Individual Django permissions (inherited) |

## 3. Table: AuthenticationImage (`gallery_authenticationimage`)

**Purpose.** Stores the pictures that users can choose for their graphical password. Administrators add, edit, deactivate or remove them. The real width and height of each picture are filled in automatically from the uploaded file and are used by the verification algorithm to measure distances in true image proportions. Only images with `is_active = True` are offered in the enrollment gallery.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique image identifier; also stored inside the encrypted credential |
| title | CharField / varchar(120) | UK | NOT NULL, unique, max 120; form requires at least 3 characters | Image name shown in the gallery |
| description | TextField / text | – | NOT NULL, blank allowed, max 500 (form level) | Short description shown under the image |
| alt_text | CharField / varchar(200) | – | NOT NULL, max 200 | Text read by screen readers; also used as the canvas label |
| image | ImageField / varchar(100) | – | NOT NULL; `upload_to="authentication_images/"`; validator `validate_authentication_image` (JPEG, PNG or WEBP, at most 5 MB, at least 400×300 px) | Relative path of the image file under `media/` |
| width | PositiveIntegerField / integer unsigned | – | NOT NULL, default 0, not editable | Width in pixels, filled automatically (`width_field`) |
| height | PositiveIntegerField / integer unsigned | – | NOT NULL, default 0, not editable | Height in pixels, filled automatically (`height_field`) |
| category | CharField / varchar(20) | – | NOT NULL, max 20, indexed, choices see section 10 | Gallery category |
| attribution | CharField / varchar(255) | – | NOT NULL, blank allowed, max 255 | Photographer or licence credit |
| is_active | BooleanField / bool | – | NOT NULL, default True | Only active images are offered to users |
| created_at | DateTimeField / datetime | – | NOT NULL, set automatically on insert | Date and time the image was added |
| updated_at | DateTimeField / datetime | – | NOT NULL, set automatically on every save | Date and time of the last change |

## 4. Table: GraphicalCredential (`authentication_graphicalcredential`)

**Purpose.** Stores one user's graphical password. The five ordered click points are never stored as readable numbers. They are converted to JSON together with the image id (`{"v": 1, "image_id": …, "points": [[x, y], …]}`), encrypted with Fernet using the key `GRAPHICAL_PASSWORD_ENCRYPTION_KEY`, and only the encrypted token is saved. Encryption (not hashing) is used because login clicks are never exactly identical to the enrolled clicks, so the server needs the original values to compare them within the tolerance.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique credential identifier |
| user_id | OneToOneField(User) / bigint | FK, UK | NOT NULL, unique, `on_delete=CASCADE`, related name `graphical_credential` | Owner of the credential; one credential per user |
| authentication_image_id | ForeignKey(AuthenticationImage) / bigint | FK | NOT NULL, indexed, `on_delete=PROTECT`, related name `credentials` | Image on which the points were chosen; an image in use cannot be deleted |
| encrypted_coordinate_data | BinaryField / BLOB | – | NOT NULL, not editable | Fernet token containing the image id and the five normalised points |
| credential_version | PositiveIntegerField / integer unsigned | – | NOT NULL, default 1 | Increases by one at every re-enrollment; part of the recovery-token hash, so old recovery links stop working |
| created_at | DateTimeField / datetime | – | NOT NULL, set automatically on insert | First enrollment time |
| updated_at | DateTimeField / datetime | – | NOT NULL, set automatically on every save | Last change of the graphical password |

## 5. Table: LoginAttempt (`security_loginattempt`)

**Purpose.** Records one authentication event: a graphical login, an administrator login, or an "account locked" event. These rows feed the user's Security History, the administrator's Login Activity and Failed Attempts pages, the dashboard statistics and the evaluation metrics. The submitted click coordinates are never stored here; only a safe failure classification is kept.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique event identifier |
| user_id | ForeignKey(User) / bigint | FK | NULL allowed, blank, indexed, `on_delete=SET_NULL`, related name `login_attempts` | Account the attempt belongs to; empty for unknown usernames, throttled and expired requests |
| attempted_username | CharField / varchar(254) | – | NOT NULL, blank allowed, max 254 (truncated before saving) | Username or e-mail typed by the person |
| timestamp | DateTimeField / datetime | – | NOT NULL, default `timezone.now`, indexed | When the attempt happened |
| success | BooleanField / bool | – | NOT NULL, default False | True for a successful sign-in |
| event_type | CharField / varchar(20) | – | NOT NULL, default `GRAPHICAL_LOGIN`, choices see section 10 | Kind of event |
| lockout_status | BooleanField / bool | – | NOT NULL, default False | True if the account was locked after (or during) this event |
| safe_failure_reason | CharField / varchar(20) | – | NOT NULL, blank allowed, choices see section 10; empty for successes | Safe classification of the failure; never says which point was wrong |
| completion_time_ms | PositiveIntegerField / integer unsigned | – | NULL allowed, blank; limited to 0–600000 by the view | Time between the login image appearing and submission, in milliseconds |

## 6. Table: AccountLockout (`security_accountlockout`)

**Purpose.** Holds the consecutive-failure counter and the temporary lock state for one user. Because it is stored in the database (and not only in the browser session), clearing cookies or opening a new browser does not reset a lock. The row is created automatically the first time it is needed and is locked for update inside a transaction during every login check.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique row identifier |
| user_id | OneToOneField(User) / bigint | FK, UK | NOT NULL, unique, `on_delete=CASCADE`, related name `lockout` | Account this lockout state belongs to |
| failed_attempt_count | PositiveIntegerField / integer unsigned | – | NOT NULL, default 0 | Consecutive failed attempts; reset by a successful login, lock expiry, admin unlock or recovery |
| locked_at | DateTimeField / datetime | – | NULL allowed, blank | When the current or most recent lock started |
| lockout_until | DateTimeField / datetime | – | NULL allowed, blank, indexed | When the current lock ends (locked_at + 5 minutes by default) |
| is_locked | BooleanField / bool | – | NOT NULL, default False, indexed | True while a lock is in force |
| total_lockouts | PositiveIntegerField / integer unsigned | – | NOT NULL, default 0 | How many times the account has ever been locked (shown in Lockout history) |
| updated_at | DateTimeField / datetime | – | NOT NULL, set automatically on every save | Last change of this row |

## 7. Table: SecurityAuditLog (`security_securityauditlog`)

**Purpose.** Records security-relevant actions that are not login attempts, such as registration, enrollment, graphical password changes, recovery, profile updates, logout, locks and unlocks, user activation and image management. It stores who performed the action (actor) and which account was affected (target user). Administrators read it on the Audit Logs page; users see their own entries as "Recent security activity" and "Account activity".

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique entry identifier |
| actor_id | ForeignKey(User) / bigint | FK | NULL allowed, blank, indexed, `on_delete=SET_NULL`, related name `audit_actions` | Who performed the action; empty for system actions (shown as "system") |
| target_user_id | ForeignKey(User) / bigint | FK | NULL allowed, blank, indexed, `on_delete=SET_NULL`, related name `audit_events` | Which account the action affected |
| event_type | CharField / varchar(20) | – | NOT NULL, max 20, indexed, choices see section 10 | Kind of action |
| description | CharField / varchar(255) | – | NOT NULL, max 255 (truncated before saving) | Human-readable description; never contains coordinates |
| timestamp | DateTimeField / datetime | – | NOT NULL, default `timezone.now`, indexed | When the action happened |

## 8. Table: QuizQuestion (`awareness_quizquestion`)

**Purpose.** Stores the multiple-choice questions of the educational security quiz. Five questions are inserted by the data migration `awareness/migrations/0002_seed_quiz_questions.py`, so the quiz works immediately after `python manage.py migrate`. The quiz never touches real credentials.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique question identifier; used as the answer key in quiz submissions |
| question | CharField / varchar(300) | – | NOT NULL, max 300 | Question text |
| option_a | CharField / varchar(200) | – | NOT NULL, max 200 | Answer option A |
| option_b | CharField / varchar(200) | – | NOT NULL, max 200 | Answer option B |
| option_c | CharField / varchar(200) | – | NOT NULL, max 200 | Answer option C |
| option_d | CharField / varchar(200) | – | NOT NULL, max 200 | Answer option D |
| correct_option | CharField / varchar(1) | – | NOT NULL, max 1, choices `A`, `B`, `C`, `D` | Letter of the correct answer |
| explanation | TextField / text | – | NOT NULL, max 600 (form level) | Explanation shown as instant feedback |
| display_order | PositiveSmallIntegerField / smallint unsigned | – | NOT NULL, default 0 | Sort order of the questions |
| is_active | BooleanField / bool | – | NOT NULL, default True | Only active questions are used (at most five) |

## 9. Table: QuizResult (`awareness_quizresult`)

**Purpose.** Stores the score of a signed-in user who completed the quiz. The score is always recalculated on the server. Anonymous visitors receive their score but nothing is saved.

| Field | Data type (Django / SQLite) | Key | Constraints / default | Description |
|---|---|---|---|---|
| id | BigAutoField / integer | PK | Auto-increment, NOT NULL | Unique result identifier |
| user_id | ForeignKey(User) / bigint | FK | NOT NULL, indexed, `on_delete=CASCADE`, related name `quiz_results` | User who took the quiz |
| total_questions | PositiveSmallIntegerField / smallint unsigned | – | NOT NULL | Number of questions answered |
| correct_answers | PositiveSmallIntegerField / smallint unsigned | – | NOT NULL; check constraint `quiz_correct_lte_total` (correct_answers ≤ total_questions) | Number of correct answers |
| score | PositiveSmallIntegerField / smallint unsigned | – | NOT NULL, `MaxValueValidator(100)` | Percentage 0–100 |
| completed_at | DateTimeField / datetime | – | NOT NULL, set automatically on insert | When the quiz was submitted; results are listed newest first |

<!-- pagebreak -->

## 10. Choice and enumeration values

All enumerations are Django `TextChoices`. The stored value is the left column; the label shown to users is the right column.

### 10.1 User.Role

| Stored value | Label |
|---|---|
| USER | User |
| ADMIN | Administrator |

### 10.2 AuthenticationImage.Category

| Stored value | Label |
|---|---|
| NATURE | Nature |
| ANIMALS | Animals |
| LANDSCAPES | Landscapes |
| BUILDINGS | Buildings |
| ABSTRACT | Abstract patterns |
| FLOWERS | Flowers |

### 10.3 LoginAttempt.EventType

| Stored value | Label |
|---|---|
| GRAPHICAL_LOGIN | Graphical login |
| ADMIN_LOGIN | Administrator login |
| ACCOUNT_LOCKED | Account locked |

### 10.4 LoginAttempt.FailureReason

| Stored value | Label | When it is recorded |
|---|---|---|
| INVALID_SEQUENCE | Click sequence did not match | Correct image but points or order wrong |
| IMAGE_MISMATCH | Wrong image submitted | Submitted image id differs from the enrolled image |
| INVALID_REQUEST | Malformed or incomplete submission | Points missing, not exactly five, out of range or not numbers |
| UNKNOWN_ACCOUNT | Unknown account | Identifier does not match any account |
| ACCOUNT_INACTIVE | Account inactive | Account deactivated by an administrator |
| ACCOUNT_LOCKED | Account temporarily locked | Attempt while locked, and the "account locked" event row |
| NO_CREDENTIAL | No graphical password enrolled | Account has no graphical credential |
| CREDENTIAL_ERROR | Stored credential could not be read | Decryption failed (for example the key changed); not counted towards lockout |
| CHALLENGE_EXPIRED | Login session expired | Verification without a valid login challenge |
| THROTTLED | Too many requests | Throttle limit exceeded |
| INVALID_PASSWORD | Invalid administrator credentials | Wrong administrator password |
| NOT_ADMIN | Account is not an administrator | Correct password but the account is not staff |

### 10.5 SecurityAuditLog.EventType

| Stored value | Label |
|---|---|
| REGISTRATION | User registered |
| EMAIL_VERIFIED | E-mail verified |
| ENROLLMENT | Graphical password enrolled |
| CREDENTIAL_CHANGED | Graphical password changed |
| RECOVERY_REQUESTED | Account recovery requested |
| RECOVERY_COMPLETED | Account recovery completed |
| PROFILE_UPDATED | Profile updated |
| LOGOUT | Logged out |
| ACCOUNT_LOCKED | Account locked |
| ACCOUNT_UNLOCKED | Account unlocked by administrator |
| USER_ACTIVATED | User activated |
| USER_DEACTIVATED | User deactivated |
| IMAGE_ADDED | Image added |
| IMAGE_UPDATED | Image updated |
| IMAGE_REMOVED | Image removed |
| CONFIRM_FAILED | Recovery-password confirmation failed |

Note: in the Python code the last value is named `CREDENTIAL_CONFIRMATION_FAILED`, but the value stored in the database is `CONFIRM_FAILED` (it must fit in 20 characters).

### 10.6 QuizQuestion.Option

| Stored value | Label |
|---|---|
| A | A |
| B | B |
| C | C |
| D | D |

## 11. Relationships

| Relationship | Type | Cardinality | On delete | Meaning |
|---|---|---|---|---|
| User – GraphicalCredential | One-to-one | 1 user : 0..1 credential | CASCADE | A user has at most one graphical password; deleting the user deletes it |
| AuthenticationImage – GraphicalCredential | One-to-many | 1 image : 0..* credentials | PROTECT | Many users may choose the same image; an image in use cannot be deleted (the dashboard deactivates it instead) |
| User – AccountLockout | One-to-one | 1 user : 0..1 lockout row | CASCADE | Lock state per user, created on first use |
| User – LoginAttempt | One-to-many | 1 user : 0..* attempts | SET_NULL | Attempts are kept as history even if the user is deleted; attempts for unknown usernames have no user |
| User (actor) – SecurityAuditLog | One-to-many | 1 user : 0..* actions | SET_NULL | Who performed each action |
| User (target) – SecurityAuditLog | One-to-many | 1 user : 0..* events | SET_NULL | Which account each action affected |
| User – QuizResult | One-to-many | 1 user : 0..* results | CASCADE | Each completed quiz of a signed-in user |
| QuizQuestion – QuizResult | None | – | – | Results store only totals; individual answers are not stored |
| User – Group / Permission | Many-to-many | * : * | – | Standard Django permission system (inherited) |

## 12. Indexes

| Table | Index | Columns | Source |
|---|---|---|---|
| accounts_user | Unique index | `username` | `unique=True` (inherited) |
| accounts_user | Unique index | `email` | `unique=True` |
| accounts_user | `accounts_us_role_2b136f_idx` | `role`, `is_active` | `Meta.indexes` |
| gallery_authenticationimage | Unique index | `title` | `unique=True` |
| gallery_authenticationimage | Single-column index | `category` | `db_index=True` |
| gallery_authenticationimage | `gallery_aut_is_acti_603f53_idx` | `is_active`, `category` | `Meta.indexes` |
| authentication_graphicalcredential | Unique index | `user_id` | One-to-one field |
| authentication_graphicalcredential | Foreign-key index | `authentication_image_id` | ForeignKey (automatic) |
| security_loginattempt | Foreign-key index | `user_id` | ForeignKey (automatic) |
| security_loginattempt | Single-column index | `timestamp` | `db_index=True` |
| security_loginattempt | `security_lo_user_id_4b3427_idx` | `user_id`, `timestamp` descending | `Meta.indexes` |
| security_loginattempt | `security_lo_success_d1b75c_idx` | `success`, `timestamp` descending | `Meta.indexes` |
| security_loginattempt | `security_lo_event_t_475f56_idx` | `event_type`, `timestamp` descending | `Meta.indexes` |
| security_accountlockout | Unique index | `user_id` | One-to-one field |
| security_accountlockout | Single-column index | `lockout_until` | `db_index=True` |
| security_accountlockout | Single-column index | `is_locked` | `db_index=True` |
| security_securityauditlog | Foreign-key indexes | `actor_id`, `target_user_id` | ForeignKey (automatic) |
| security_securityauditlog | Single-column index | `event_type` | `db_index=True` |
| security_securityauditlog | Single-column index | `timestamp` | `db_index=True` |
| awareness_quizresult | Foreign-key index | `user_id` | ForeignKey (automatic) |

Default orderings: User by `-date_joined`; AuthenticationImage by `category`, `title`; LoginAttempt and SecurityAuditLog by `-timestamp`; QuizQuestion by `display_order`, `id`; QuizResult by `-completed_at`.

## 13. Constraints summary

| Constraint | Table | Rule |
|---|---|---|
| Unique | accounts_user | `username`, `email` |
| Unique | gallery_authenticationimage | `title` |
| Unique (one-to-one) | authentication_graphicalcredential, security_accountlockout | `user_id` |
| Check | awareness_quizresult | `quiz_correct_lte_total`: `correct_answers <= total_questions` |
| Check (automatic) | All positive integer columns | value `>= 0` |
| Protect | authentication_graphicalcredential → gallery_authenticationimage | An image referenced by a credential cannot be deleted |

## 14. Note on coordinate storage

There is **no plain-text coordinate field** anywhere in the database. The only place where click points exist is `GraphicalCredential.encrypted_coordinate_data`, a binary Fernet token. The `LoginAttempt` table stores only a safe failure reason and the completion time, never the submitted points. The audit-log descriptions do not contain coordinates, and the Django admin page for graphical credentials deliberately excludes the encrypted field, so not even administrators can view it. Automated tests TC-ENR-04 (stored bytes contain no readable coordinates), TC-AUTH-03 (failure logged without coordinates) and TC-AUTH-12 (login page source contains no stored coordinates or encrypted data) confirm this.

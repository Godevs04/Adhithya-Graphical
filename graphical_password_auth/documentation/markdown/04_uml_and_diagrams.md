# UML and System Diagrams

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

All diagrams are written as Mermaid source files (`documentation/diagrams/**/*.mmd`) and rendered to PNG with `python scripts/render_diagrams.py`. Every element shown corresponds to code that exists in the project: the Django apps `core`, `accounts`, `gallery`, `authentication`, `security`, `dashboard` and `awareness`, the eight models, and the routes listed in README.md.

| No. | Diagram | Source file |
|---|---|---|
| 1 | System architecture | diagrams/architecture/system_architecture.mmd |
| 2 | Context diagram | diagrams/dfd/context_diagram.mmd |
| 3 | DFD Level 0 | diagrams/dfd/dfd_level0.mmd |
| 4 | DFD Level 1 | diagrams/dfd/dfd_level1.mmd |
| 5 | DFD Level 2 – graphical authentication | diagrams/dfd/dfd_level2_authentication.mmd |
| 6 | Use-case diagram | diagrams/uml/use_case.mmd |
| 7 | Use-case descriptions | this document, section 7 |
| 8 | Class diagram | diagrams/uml/class_diagram.mmd |
| 9 | Sequence diagram – registration | diagrams/uml/seq_registration.mmd |
| 10 | Sequence diagram – graphical login | diagrams/uml/seq_graphical_login.mmd |
| 11 | Sequence diagram – account lockout | diagrams/uml/seq_account_lockout.mmd |
| 12 | Activity diagram – enrollment | diagrams/uml/activity_enrollment.mmd |
| 13 | Activity diagram – login | diagrams/uml/activity_login.mmd |
| 14 | ER diagram | diagrams/er/er_diagram.mmd |
| 15 | Component diagram | diagrams/architecture/component_diagram.mmd |
| 16 | Deployment diagram | diagrams/architecture/deployment_diagram.mmd |
| 17 | Authentication workflow flowchart | diagrams/uml/flowchart_authentication.mmd |

<!-- pagebreak -->

## 1. System Architecture

The system follows a three-tier architecture. The browser renders Bootstrap templates and runs the Canvas component that converts clicks into normalised coordinates. Django's middleware applies security headers, sessions, CSRF protection and authentication before the URL router passes requests to the views of each app. Views delegate business rules to `services.py` modules. Data is stored in SQLite and uploaded images in the `media` folder; secrets come from `.env`.

![Figure 1: System architecture](../diagrams/architecture/system_architecture.png)

## 2. Context Diagram

![Figure 2: Context diagram](../diagrams/dfd/context_diagram.png)

## 3. DFD Level 0

Five major processes operate on six data stores. Process 3.0 (Authenticate user) is the core of the project.

![Figure 3: DFD Level 0](../diagrams/dfd/dfd_level0.png)

## 4. DFD Level 1 – Account management and enrollment

![Figure 4: DFD Level 1](../diagrams/dfd/dfd_level1.png)

## 5. DFD Level 2 – Graphical authentication

![Figure 5: DFD Level 2 for graphical authentication](../diagrams/dfd/dfd_level2_authentication.png)

<!-- pagebreak -->

## 6. Use-Case Diagram

![Figure 6: Use-case diagram](../diagrams/uml/use_case.png)

## 7. Use-Case Descriptions

| ID | Use case | Actor | Pre-condition | Main flow | Post-condition / alternatives |
|---|---|---|---|---|---|
| UC-01 | Register account | Visitor | Not signed in | Fill name, e-mail, username, optional mobile, recovery password; system validates and creates the user | Enrollment flow starts; verification e-mail sent. Duplicate username/e-mail → error |
| UC-02 | Enroll graphical password | User | Valid enrollment flow (registration, recovery or confirmed change) | Choose image → click 5 points → confirm the 5 points → server validates and encrypts | Credential saved (version 1 or incremented). Mismatch or close points → restart |
| UC-03 | Log in with graphical password | User | Account with credential | Enter username/e-mail → image appears → click 5 points → server verifies | Session created. Failure → generic error and counter + 1; 5 failures → lock |
| UC-04 | Verify e-mail | User | Verification e-mail received | Open link | `email_verified` set; invalid/expired link → message |
| UC-05 | Recover account | User | Registered active e-mail | Request link → open link (valid 30 min, single use) → enroll new graphical password | Old credential replaced, lockout cleared, user signs in again |
| UC-06 | View dashboard | User | Signed in | Open /dashboard/ | Profile, image, status, last login, failures, activity shown |
| UC-07 | View security history | User | Signed in | Open /security-history/, filter success/failed | Only the user's own records shown |
| UC-08 | View evaluation | User | Signed in | Open /evaluation/, choose dates | Personal metrics and chart |
| UC-09 | Update profile | User | Signed in | Edit name, e-mail, mobile | Saved; e-mail change resets verification |
| UC-10 | Change graphical password | User | Signed in | Enter recovery password → enroll new points | New credential (version + 1). Wrong recovery password → refused and audited |
| UC-11 | Take security quiz | Visitor / User | – | Answer 5 questions with instant feedback | Score computed on server; saved for signed-in users |
| UC-12 | Log out | User | Signed in | Click Logout (POST) | Session flushed |
| UC-13 | Admin login | Administrator | Staff account | Username + password at /admin-dashboard/login/ | Admin session; same lockout policy applies |
| UC-14 | View admin dashboard and analytics | Administrator | Signed in as admin | Open dashboard / analytics, filter dates | Live statistics and four charts |
| UC-15 | Manage users | Administrator | Signed in as admin | Search, filter, activate/deactivate after confirmation | Status changed and audited; own account cannot be changed |
| UC-16 | Manage images | Administrator | Signed in as admin | Add, edit, remove; upload validated by Pillow | Image in use → deactivated instead of deleted |
| UC-17 | Review login activity / failed attempts | Administrator | Signed in as admin | Filter by user, result, event, reason, date | Paginated records without coordinates |
| UC-18 | Unlock account | Administrator | Account currently locked | Click Unlock and confirm | Counter reset, lock removed, audit entry |
| UC-19 | Review audit logs | Administrator | Signed in as admin | Search and filter by event | Paginated audit entries |

<!-- pagebreak -->

## 8. Class Diagram

![Figure 7: Class diagram](../diagrams/uml/class_diagram.png)

## 9. Sequence Diagram – Registration and Enrollment

![Figure 8: Sequence diagram for registration](../diagrams/uml/seq_registration.png)

## 10. Sequence Diagram – Graphical Login

![Figure 9: Sequence diagram for graphical login](../diagrams/uml/seq_graphical_login.png)

## 11. Sequence Diagram – Account Lockout

![Figure 10: Sequence diagram for account lockout](../diagrams/uml/seq_account_lockout.png)

<!-- pagebreak -->

## 12. Activity Diagram – Graphical Enrollment

![Figure 11: Activity diagram for graphical enrollment](../diagrams/uml/activity_enrollment.png)

## 13. Activity Diagram – Graphical Login

![Figure 12: Activity diagram for graphical login](../diagrams/uml/activity_login.png)

## 14. ER Diagram

![Figure 13: Entity-relationship diagram](../diagrams/er/er_diagram.png)

## 15. Component Diagram

![Figure 14: Component diagram](../diagrams/architecture/component_diagram.png)

## 16. Deployment Diagram

![Figure 15: Deployment diagram](../diagrams/architecture/deployment_diagram.png)

## 17. Authentication Workflow Flowchart

The flowchart summarises the verification rule: for each of the five points the distance to the enrolled point, measured in real image proportions and divided by the image diagonal, must be at most 0.05 (5 %), the image must match and the order must be the same.

![Figure 16: Authentication workflow flowchart](../diagrams/uml/flowchart_authentication.png)

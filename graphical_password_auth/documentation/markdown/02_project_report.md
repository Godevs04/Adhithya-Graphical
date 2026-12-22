# Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

**Project Report**

Submitted in partial fulfilment of the requirements for the degree of **Master of Computer Applications**

Submitted by: **[Student Name]**

Register Number: **[Register Number]**

Under the guidance of: **[Guide Name]**, [Designation], Department of Computer Applications

**[College Name]**

[University Name]

**[Month Year]**

<!-- pagebreak -->

## Certificate

This is to certify that the project report entitled **"Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring"** is a bona fide record of the project work carried out by **[Student Name]** ([Register Number]) in partial fulfilment of the requirements for the award of the degree of Master of Computer Applications of [University Name], during the academic year [Academic Year], under my guidance and supervision.

Project Guide: [Guide Name] — Signature: ____________________

Head of the Department: [HOD Name] — Signature: ____________________

Internal Examiner: ____________________

External Examiner: ____________________

Date of Viva-Voce: [Date]

Place: [Place]

<!-- pagebreak -->

## Declaration

I, **[Student Name]** ([Register Number]), hereby declare that the project report entitled **"Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring"**, submitted to [College Name] in partial fulfilment of the requirements for the award of the degree of Master of Computer Applications, is a record of original work done by me under the guidance of [Guide Name]. This work has not been submitted, in full or in part, for the award of any other degree or diploma.

Place: [Place]

Date: [Date]

Signature of the Student: ____________________

<!-- pagebreak -->

## Acknowledgement

I express my sincere gratitude to the Management and the Principal of [College Name] for providing the facilities required to complete this project.

I thank [HOD Name], Head of the Department of Computer Applications, for the encouragement and support given throughout the course.

I am deeply grateful to my project guide, [Guide Name], for the valuable guidance, suggestions and constant motivation that helped me complete this work.

I also thank all the faculty members of the department, my family and my friends for their support and encouragement.

[Student Name]

<!-- pagebreak -->

## Abstract

Text passwords remain the most common way of signing in to web applications, yet they suffer from well-known problems: users choose short or predictable passwords, reuse them across sites and find strong passwords difficult to remember. Graphical passwords have been proposed as an alternative because people are generally good at remembering pictures. This project, named **GraphiPass**, is an educational implementation of a click-based (cued-recall) graphical password system built with Python 3, Django 5.2 and SQLite.

During registration a user enters basic account details and a recovery password, chooses one picture from a gallery of twelve images in six categories, and clicks five points on that picture in a chosen order. The points are captured on an HTML5 Canvas as normalised coordinates (values between 0 and 1), so the password works at any screen size. The server stores the ordered points only in encrypted form, using Fernet authenticated encryption with a key kept separately from the Django secret key. During login, the user enters a username or e-mail address, sees the enrolled picture and clicks the five points again without any visible markers. The server accepts the attempt only if every point lies, in the correct order, within a tolerance radius equal to 5 % of the image diagonal.

The system adds supporting security features: temporary account lockout after five consecutive failures, request throttling, a decoy image for unknown usernames, generic error messages, login-activity logging without coordinates, a security audit log, an administrator dashboard with Chart.js analytics, a security awareness module with a quiz, and e-mail-based account recovery. The implementation was verified with 67 automated tests (62 unit and integration tests and 5 Selenium browser tests), all of which passed. No formal usability study was conducted; the limitations of the approach are discussed in the report.

**Keywords:** graphical password, click-based authentication, PassPoints, cued recall, account lockout, Fernet encryption, Django.

<!-- pagebreak -->

## Table of Contents

1. Chapter 1 — Introduction
2. Chapter 2 — Literature Survey
3. Chapter 3 — System Analysis
4. Chapter 4 — System Design
5. Chapter 5 — Implementation
6. Chapter 6 — Testing
7. Chapter 7 — Results and Discussion
8. Chapter 8 — Conclusion and Future Enhancement
9. References
10. Appendix A — Installation Guide
11. Appendix B — User Manual Summary
12. Appendix C — Administrator Manual Summary
13. Appendix D — Sample Test Data
14. Appendix E — Additional Screenshots

<!-- pagebreak -->

# Chapter 1 — Introduction

## 1.1 Authentication Systems

Authentication is the process by which a computer system confirms that a person is who they claim to be. It is the first line of defence of almost every application: if an attacker can pass the authentication step, every other protection (authorisation, auditing, data privacy) can be bypassed. Authentication methods are usually grouped into three classes:

- **Something you know** — a password, a PIN or a graphical password.
- **Something you have** — a mobile phone, a hardware token or a smart card.
- **Something you are** — a fingerprint, face or other biometric feature.

Knowledge-based methods ("something you know") are the cheapest to deploy because they need no extra hardware. For this reason they are still the default in most web applications.

## 1.2 Traditional Text-Based Passwords

The text password is the most widely used knowledge-based method. The user chooses a string of characters, and the server stores a one-way hash of that string. At login, the server hashes the typed string and compares the result.

Although simple, text passwords have practical weaknesses that have been reported repeatedly in the research literature [2], [14], [17]:

- Users tend to choose short, common or personally meaningful passwords that are easy to guess.
- Many users reuse the same password on several websites, so a leak from one site affects others.
- Complex password rules make passwords hard to remember, which leads users to write them down or reset them frequently [3].
- Typed passwords can be captured by keyloggers, phishing pages and shoulder-surfing.

## 1.3 Graphical Passwords

A graphical password replaces or supplements the typed string with an interaction on images. The idea was described in a 1996 patent by Blonder [1], in which a user touches predefined regions of a picture in sequence. Later research produced many variants, which are commonly grouped into three families [8], [15]:

- **Recognition-based** schemes, where the user picks previously seen images from a set (for example Déjà Vu [5]).
- **Recall-based** schemes, where the user reproduces a drawing without any cue (for example Draw-A-Secret [4]).
- **Cued-recall** schemes, where the image itself acts as a memory cue and the user clicks points on it (for example PassPoints [6] and Cued Click-Points [12]).

The motivation for graphical passwords comes partly from psychology: experiments such as Shepard's [19] reported that people recognise previously seen pictures remarkably well. This project implements a click-based, cued-recall scheme that is closely modelled on PassPoints [6].

## 1.4 Need for the System

Educational institutions and small organisations need authentication methods that are both easy to remember and reasonably resistant to simple attacks. A click-point password is attractive for demonstrating these ideas because:

- the user does not need to remember a string of characters;
- the picture itself reminds the user where to click;
- the password space is large in theory, because each click can be anywhere on the image.

At the same time, a graphical password is only useful if the surrounding system is secure: the stored points must be protected, repeated guessing must be stopped, and administrators must be able to see what is happening. This project therefore combines the graphical password with lockout, monitoring and administration features.

## 1.5 Motivation

The motivation for this project is threefold:

1. To understand, by building it, how a graphical password scheme works internally — how clicks are captured, normalised, stored and compared with a tolerance.
2. To apply standard web security practices (hashing, encryption, CSRF protection, generic error messages, lockout, audit logging) in a realistic application.
3. To produce a complete, demonstrable academic project that a student can explain clearly, including its limitations.

## 1.6 Problem Statement

Text-based passwords are often weak, reused and hard to remember. Graphical click-point passwords are a possible alternative, but a naive implementation may store click coordinates in readable form, accept unlimited guesses, reveal which point was wrong, or give administrators no visibility of attacks. The problem addressed by this project is:

*To design and implement a web-based graphical password authentication system in which users enroll and verify an ordered sequence of click points on an image with a configurable tolerance, where the stored credential is encrypted, repeated failures cause a temporary lockout, every authentication event is recorded without revealing coordinates, and administrators can monitor activity through a dashboard.*

## 1.7 Objectives

1. Develop a functional graphical password authentication web application.
2. Implement image-based click-point password enrollment with five ordered points.
3. Implement ordered click-point verification on the server.
4. Support a configurable click-position tolerance (5 % of the image diagonal by default).
5. Protect stored graphical credentials using Fernet encryption.
6. Prevent repeated unauthorised login attempts using temporary account lockout and request throttling.
7. Record successful and unsuccessful authentication attempts and security events.
8. Provide an administrator dashboard with statistics, charts and management pages.
9. Discuss the usability and security limitations of graphical authentication.
10. Produce academic documentation, diagrams and presentation material.

## 1.8 Scope

The scope of the project covers:

- User registration with a hashed recovery password and e-mail verification link.
- A gallery of twelve authentication images in six categories, managed by the administrator.
- Enrollment, login, change and recovery of a five-point graphical password.
- Account lockout (5 consecutive failures, 5 minutes), administrator unlock and IP-based throttling.
- User dashboard, profile, security history and personal evaluation metrics.
- Administrator dashboard with users, images, login activity, failed attempts, locked accounts, analytics, audit logs and a read-only settings page.
- A security awareness page with eight topics and a five-question quiz.
- Automated unit, integration and Selenium browser tests.

The system runs locally on the Django development server with SQLite. It is intended for academic demonstration.

## 1.9 Limitations

- It is an **educational implementation**, not a certified production authentication product.
- Click-based passwords may contain predictable "hot-spots" on an image [13]; the system does not analyse or prevent hot-spot selection beyond rejecting points that are too close together.
- Markers are hidden during login, but an observer who watches the screen can still see where the cursor or finger goes; shoulder-surfing resistance is therefore limited [9].
- Coordinates are stored with reversible encryption rather than a one-way hash, because tolerance matching requires the original values. Security therefore depends on keeping the encryption key secret.
- Throttling uses Django's local-memory cache and works per server process only.
- E-mails are printed to the terminal by default; real delivery requires SMTP configuration.
- No formal usability study with real participants was conducted.

<!-- pagebreak -->

# Chapter 2 — Literature Survey

This chapter reviews published work that is relevant to the project. The findings are summarised cautiously; the reader is referred to the original papers for full details. The final section clearly separates what the literature reports from what this project actually implements.

## 2.1 Text-Based Authentication

Morris and Thompson [2] described the design of password security in early UNIX systems. They reported that a large share of the passwords they examined could be found by trying short strings and dictionary words, and they described countermeasures that are still used today, such as storing passwords in a salted, deliberately slow one-way form rather than as plain text.

Adams and Sasse [3] studied how employees actually use passwords. They found that many insecure behaviours, such as writing passwords down, were caused by password policies that ignored human memory limitations and by poor communication from security departments. Their main message — that users are not the enemy and security must be designed around people — is an important motivation for alternatives such as graphical passwords.

Florêncio and Herley [14] conducted a large-scale study of web password habits by collecting data from browser users. They reported that users manage many web accounts while using a relatively small number of distinct passwords, so passwords are frequently reused across sites, and that most chosen passwords were weak.

Bonneau [17] analysed an anonymised corpus of about 70 million passwords and proposed statistical metrics for measuring guessing resistance. The study reported that real password distributions provide considerably less security against guessing than their length and character set would suggest.

Bonneau, Herley, van Oorschot and Stajano [18] proposed a framework that rates authentication schemes against a list of usability, deployability and security benefits. Comparing many proposals, including graphical passwords, they reported that no scheme examined offered every benefit of text passwords while also improving security, which helps explain why passwords remain in use.

## 2.2 Graphical Password Authentication

### 2.2.1 Origins and Psychological Basis

Blonder's patent [1] described a graphical password in which the user touches a sequence of predetermined "tap regions" on a displayed image. Shepard [19] carried out recognition memory experiments and reported very high recognition accuracy for pictures, higher than for words and sentences. This "picture superiority" observation is often cited as the psychological basis for graphical passwords.

### 2.2.2 Recognition, Recall and Cued Recall

Suo, Zhu and Owen [8] surveyed early graphical password techniques and classified them mainly into recognition-based and recall-based approaches, discussing their security and usability, including the risk of shoulder-surfing. Biddle, Chiasson and van Oorschot [15] later reviewed twelve years of research and organised schemes into three categories: recognition, (pure) recall and cued recall. They also discussed evaluation methodology and common pitfalls in security analysis.

- **Recognition-based:** Dhamija and Perrig [5] built Déjà Vu, in which users recognise their own previously chosen abstract "random art" images among decoys. In their user study they reported that participants could recognise their images reliably and with fewer failures than with passwords or PINs, although login took longer.
- **Recall-based:** Jermyn et al. [4] proposed Draw-A-Secret, where the user draws a figure on a grid. They argued that graphical input could provide a larger practical password space than text passwords, while also noting that users may choose predictable, symmetric drawings.
- **Cued-recall:** In cued-recall schemes the image acts as a hint for the secret. PassPoints [6] and Cued Click-Points [12] belong to this category, and so does the system built in this project.

## 2.3 PassPoints and Click-Based Schemes

Wiedenbeck et al. [6] introduced **PassPoints**, in which the user clicks an ordered sequence of points anywhere on a single image, and a login is accepted when each click falls within a tolerance area around the corresponding enrolled point. In a longitudinal study comparing PassPoints with alphanumeric passwords, they reported that participants were able to create and remember PassPoints passwords, but needed more practice and took longer to log in than with text passwords.

In a related study, Wiedenbeck et al. [7] examined how the size of the tolerance area and the choice of image affected performance. They reported that a smaller tolerance made successful login more difficult, illustrating the trade-off between security (small tolerance) and usability (large tolerance).

Because tolerance matching means two slightly different clicks must be treated as equal, click points cannot simply be hashed like a text password. Birget, Hong and Memon [11] proposed **robust discretisation**, which places click points into overlapping grids so that a tolerant comparison can be made on discretised values, allowing the credential to be stored in hashed form.

Chiasson, van Oorschot and Biddle [12] proposed **Cued Click-Points (CCP)**, where the user clicks one point on each of a sequence of images and the next image depends on the previous click. This gives implicit feedback: an incorrect click leads to an unfamiliar image. Chiasson et al. [16] extended this idea in **Persuasive Cued Click-Points (PCCP)**, where a randomly positioned viewport encourages users to choose less predictable points; they reported that this reduced the formation of hot-spots while keeping usability acceptable.

Thorpe and van Oorschot [13] studied **hot-spots** — areas of an image that many users are likely to click. They reported that "human-seeded" attacks, which use points collected from a small group of people, could guess a substantial fraction of PassPoints-style passwords on some images. This is an important security limitation of single-image click schemes.

## 2.4 Shoulder-Surfing

Shoulder-surfing is the observation of a user while they enter their credentials. Tari, Ozok and Holden [9] compared perceived and real shoulder-surfing risk for alphanumeric and graphical passwords. They reported that users' perception of risk did not always match the measured risk, and that vulnerability depended on the scheme and the input method used.

Wiedenbeck et al. [10] designed a shoulder-surfing resistant scheme (often called the Convex Hull Click scheme) in which the user does not click the secret icons directly, but clicks inside the area formed by them. They reported improved resistance to observation, at the cost of longer login times.

## 2.5 Usability of Authentication

Usability is central to authentication research. Adams and Sasse [3] showed that ignoring human factors leads to insecure workarounds. For click-based schemes, the tolerance size [7], the image content [7], [13] and the practice required [6] all affect success rates and login time. Biddle et al. [15] emphasised that usability and security claims should be supported by careful user studies with appropriate methodology. This project does not include such a study; it only records objective metrics (attempt counts, success rate and completion time) that could support one in the future.

## 2.6 Authentication Security Mechanisms

**Hashing.** Morris and Thompson [2] established the practice of storing passwords in a one-way, salted and slow form. Modern frameworks follow this approach; Django, for example, hashes passwords with PBKDF2 by default [22].

**Encryption.** Fernet, provided by the Python cryptography library, is a symmetric authenticated encryption format that combines AES-128 in CBC mode with an HMAC-SHA256 authentication tag, so tampered tokens are rejected [23]. Unlike hashing, encryption is reversible with the key, which is necessary when stored values must be compared with a tolerance.

**Rate limiting and lockout.** NIST Special Publication 800-63B [20] requires verifiers to limit the number of consecutive failed authentication attempts on an account and allows techniques such as delays, CAPTCHAs and lockout. It also recommends storing memorised secrets using a salted, one-way key derivation function, and advises against arbitrary composition rules and forced periodic changes. The OWASP Authentication Cheat Sheet [21] recommends generic error messages that do not reveal whether the username or password was wrong, protection against automated attacks (including lockout and throttling), and awareness that lockout can be abused for denial of service.

**Web framework protections.** Django provides built-in protections that this project relies on, including CSRF tokens, session management, the clickjacking-protection header and password validators [22].

## 2.7 Summary of the Literature versus This Project

The following table separates what the cited works **report** from what **this project implements**. The project does not reproduce or validate any published experimental result.

| Topic | Reported in the literature | What this project implements |
|---|---|---|
| Weakness of text passwords | Many passwords are guessable [2], [17]; passwords are widely reused [14]; strict policies cause workarounds [3] | Uses a graphical password for login; a hashed text "recovery password" is kept only to confirm sensitive actions |
| Picture memory | High recognition memory for pictures [19]; recognition schemes reported fewer failures in a study [5] | Relies on the image as a memory cue; no memory experiment was performed |
| Click-based scheme | PassPoints: ordered clicks on one image within a tolerance [6] | Five ordered clicks on one image, as in PassPoints |
| Tolerance | Smaller tolerance made login harder [7] | Circular tolerance of 5 % of the image diagonal, configurable in `.env` |
| Storing click points | Robust discretisation allows hashing of tolerant points [11] | Points are encrypted with Fernet (reversible) instead; discretisation is listed as future work |
| Hot-spots | Human-seeded attacks exploited hot-spots [13]; PCCP reduced hot-spots [16] | Only rejects points that are closer to each other than the tolerance; no hot-spot prevention |
| Multiple images | CCP uses one click on each of several images [12] | Uses a single image per user |
| Shoulder-surfing | Risk depends on scheme and input [9]; special schemes improve resistance [10] | Markers are hidden during login; no specific shoulder-surfing resistant scheme |
| Comparative evaluation | No scheme dominates passwords on all benefits [18] | Records attempts, success rate and completion time; no comparative evaluation performed |
| Lockout and throttling | Limit consecutive failures [20]; generic errors, throttling, lockout DoS risk [21] | 5 failures cause a 5-minute lock; 20 requests per 60 s per IP; generic error message |
| Secure storage of text secrets | Salted, slow one-way hashing [2], [20] | Recovery and admin passwords hashed with Django's PBKDF2 hasher [22] |

<!-- pagebreak -->

# Chapter 3 — System Analysis

## 3.1 Existing System

In a typical existing web application, users authenticate with a username and a text password. The password is hashed and stored in a database. Many simple systems have additional weaknesses:

- unlimited login attempts, which allow automated guessing;
- detailed error messages ("wrong password" versus "unknown user") that reveal which accounts exist;
- little or no logging of failed attempts, so administrators cannot see attacks;
- no educational material to help users understand security risks.

### 3.1.1 Disadvantages of the Existing System

1. Users must remember complex strings, which encourages weak or reused passwords.
2. Typed passwords are exposed to dictionary and brute-force guessing.
3. Without lockout, an attacker can try many passwords against one account.
4. Without monitoring, suspicious behaviour goes unnoticed.
5. Users receive no feedback on their own login history.

## 3.2 Proposed System

The proposed system, GraphiPass, replaces the text password used for daily login with a graphical click-point password and surrounds it with monitoring and protective controls:

- Users choose an image and five ordered points; these are encrypted and stored.
- Login requires the same image and the same points in the same order, within a tolerance.
- Five consecutive failures lock the account for five minutes; the lock is stored in the database.
- Every attempt is logged with a safe failure reason and no coordinates.
- A decoy image is shown for unknown usernames, and the same generic error is shown for every failure.
- Administrators see statistics, charts, logs and locked accounts, and can unlock accounts and manage images.
- A security awareness page and quiz educate users.

### 3.2.1 Advantages of the Proposed System

1. No character string needs to be remembered for daily login; the image acts as a memory cue.
2. Stored click points are protected by authenticated encryption.
3. Lockout and throttling limit online guessing.
4. Generic responses and decoy images reduce account enumeration.
5. Users and administrators can review authentication history.
6. The design is simple enough to be explained and extended by a student.

## 3.3 Feasibility Study

### 3.3.1 Technical Feasibility

All technologies used are mature, open-source and well documented: Python, Django, SQLite, Pillow, the cryptography library, Bootstrap 5, Chart.js and the HTML5 Canvas API, which is supported by all modern browsers. Front-end libraries are stored locally in `static/vendor/`, so the application runs without internet access. The project is therefore technically feasible on an ordinary laptop.

### 3.3.2 Economic Feasibility

All software is free. SQLite needs no database server. The sample images are either Unsplash-licensed photographs or generated abstract images. No hardware beyond a standard computer is required, so the project is economically feasible.

### 3.3.3 Operational Feasibility

The user interface follows familiar patterns: a registration form, a picture gallery, and a picture on which the user clicks. Instructions, progress dots, undo and reset buttons guide the user. Administrators use a dashboard with clear navigation. The application can be installed with a few commands (Appendix A), so it is operationally feasible for demonstration.

## 3.4 Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall allow a visitor to register with full name, e-mail, username, optional mobile number and a recovery password. |
| FR-02 | The system shall reject duplicate usernames and e-mail addresses regardless of letter case. |
| FR-03 | The system shall hash the recovery password using Django's password hasher. |
| FR-04 | The system shall send an expiring e-mail verification link after registration. |
| FR-05 | The system shall display active authentication images grouped into six categories. |
| FR-06 | The system shall let the user click exactly five ordered points on the chosen image, with undo and reset. |
| FR-07 | The system shall require the user to confirm the five points a second time before saving. |
| FR-08 | The system shall reject enrollment if any two points are closer than the tolerance radius. |
| FR-09 | The system shall encrypt the image id and points with Fernet before storing them. |
| FR-10 | The system shall start login by asking for a username or e-mail address. |
| FR-11 | The system shall show the user's enrolled image (or a stable decoy image for unknown accounts) without markers. |
| FR-12 | The system shall verify all five submitted points in order against the enrolled points within the tolerance. |
| FR-13 | The system shall show one generic error message for every failed attempt. |
| FR-14 | The system shall lock an account for five minutes after five consecutive failures. |
| FR-15 | The system shall reset the failure counter after a successful login. |
| FR-16 | The system shall throttle verification requests per client IP address. |
| FR-17 | The system shall log every authentication attempt with a safe reason and without coordinates. |
| FR-18 | The system shall log security events such as enrollment, credential change, lockout and unlock in an audit log. |
| FR-19 | The system shall provide a user dashboard, profile page, security history and evaluation page. |
| FR-20 | The system shall allow the user to change the graphical password after confirming the recovery password. |
| FR-21 | The system shall provide account recovery through an expiring, single-use e-mail link. |
| FR-22 | The system shall provide an administrator login with the same lockout policy. |
| FR-23 | The system shall show eight statistics and four charts on the administrator dashboard. |
| FR-24 | The system shall let administrators activate/deactivate users, manage images and unlock accounts. |
| FR-25 | The system shall provide analytics with date-range filters. |
| FR-26 | The system shall provide a security awareness page and a five-question quiz. |
| FR-27 | The system shall restrict administrator pages to staff users and return HTTP 403 to ordinary users. |

## 3.5 Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Security | Coordinates must never appear in plain text in the database, logs or page source. |
| NFR-02 | Security | All state-changing requests must be protected by CSRF tokens; logout must use POST. |
| NFR-03 | Security | Lockout state must be stored in the database so that clearing cookies does not reset it. |
| NFR-04 | Reliability | Concurrent failed attempts must not bypass the lockout counter. |
| NFR-05 | Usability | Pages must be responsive on desktop and mobile screens. |
| NFR-06 | Accessibility | Images must have alternative text; the canvas must support keyboard selection. |
| NFR-07 | Maintainability | Business logic must be kept in service modules separate from views. |
| NFR-08 | Portability | The application must run on Windows, macOS and Linux with Python 3.11 or later. |
| NFR-09 | Performance | Verification of a login attempt should complete without noticeable delay on a standard laptop. |
| NFR-10 | Configurability | Point count, tolerance, lockout and throttle values must be configurable through environment variables. |

## 3.6 Hardware Requirements

The following is a recommended minimum configuration for development and demonstration:

| Component | Recommended minimum |
|---|---|
| Processor | Dual-core 64-bit processor |
| RAM | 4 GB (8 GB recommended when running Selenium tests) |
| Storage | 1 GB free disk space |
| Display | 1366 × 768 or higher |
| Input | Mouse, touchpad or touch screen |

## 3.7 Software Requirements

| Software | Version / Details |
|---|---|
| Operating system | Windows 10/11, macOS or Linux |
| Python | 3.11 or later (tested on Python 3.13.12) |
| Django | 5.2 (tested on 5.2.20) |
| Database | SQLite 3 (bundled with Python) |
| Python libraries | Pillow, cryptography, python-dotenv, Selenium |
| Front-end libraries | Bootstrap 5, Bootstrap Icons, Chart.js (stored locally) |
| Browser | Google Chrome, Firefox, Edge or Safari (Chrome required for Selenium tests) |
| Editor | Any code editor, for example Visual Studio Code |

<!-- pagebreak -->

# Chapter 4 — System Design

## 4.1 System Architecture

GraphiPass follows Django's Model–View–Template (MVT) architecture with an additional **service layer**. Views handle HTTP requests and responses, while business rules (verification, lockout, analytics) live in `services.py` and `analytics.py` modules. This keeps the code easy to test and explain.

The project is divided into seven Django applications:

| Application | Responsibility |
|---|---|
| `core` | Landing and about pages, access-control decorators, management commands (`seed_demo`, `generate_encryption_key`) |
| `accounts` | Custom `User` model, registration, profile, e-mail verification, account recovery tokens |
| `gallery` | `AuthenticationImage` model and upload validation with Pillow |
| `authentication` | `GraphicalCredential` model, Fernet encryption, point validation, enrollment and login views |
| `security` | `LoginAttempt`, `AccountLockout`, `SecurityAuditLog`, lockout, throttling, analytics, history |
| `dashboard` | User dashboard and the administrator dashboard |
| `awareness` | Security awareness page, `QuizQuestion` and `QuizResult` |

The browser runs a small JavaScript component (`GraphicalCanvas`) that draws the image on an HTML5 Canvas, collects clicks as normalised coordinates and sends them as JSON to the server. All decisions are made on the server.

![Figure 4.1: System architecture of GraphiPass](../diagrams/architecture/system_architecture.png)

![Figure 4.2: Component diagram](../diagrams/architecture/component_diagram.png)

![Figure 4.3: Deployment diagram](../diagrams/architecture/deployment_diagram.png)

## 4.2 Data Flow Diagrams

The context diagram shows the system as a single process interacting with three external entities: the user, the administrator and the e-mail service. The Level 0, Level 1 and Level 2 diagrams progressively decompose the main processes. The Level 2 diagram details the authentication process: identifier lookup, image selection, point validation, decryption, tolerance comparison, lockout update and logging.

![Figure 4.4: Context diagram](../diagrams/dfd/context_diagram.png)

![Figure 4.5: DFD Level 0](../diagrams/dfd/dfd_level0.png)

![Figure 4.6: DFD Level 1](../diagrams/dfd/dfd_level1.png)

![Figure 4.7: DFD Level 2 — Graphical authentication](../diagrams/dfd/dfd_level2_authentication.png)

## 4.3 UML Diagrams

### 4.3.1 Use-Case Diagram

The two main actors are the **User** and the **Administrator**. The user can register, enroll a graphical password, log in, view the dashboard, profile, history and evaluation, change the graphical password, recover the account and take the quiz. The administrator can log in, view statistics and analytics, manage users and images, view logs and unlock accounts.

![Figure 4.8: Use-case diagram](../diagrams/uml/use_case.png)

### 4.3.2 Class Diagram

![Figure 4.9: Class diagram](../diagrams/uml/class_diagram.png)

### 4.3.3 Sequence Diagrams

The registration sequence shows the form submission, user creation, verification e-mail and start of the enrollment flow. The graphical login sequence shows the identifier step, image display, JSON verification request and session creation. The account lockout sequence shows how the fifth consecutive failure sets the lock and how later requests are rejected with HTTP 423.

![Figure 4.10: Sequence diagram — Registration and enrollment](../diagrams/uml/seq_registration.png)

![Figure 4.11: Sequence diagram — Graphical login](../diagrams/uml/seq_graphical_login.png)

![Figure 4.12: Sequence diagram — Account lockout](../diagrams/uml/seq_account_lockout.png)

### 4.3.4 Activity Diagrams and Flowchart

![Figure 4.13: Activity diagram — Graphical password enrollment](../diagrams/uml/activity_enrollment.png)

![Figure 4.14: Activity diagram — Graphical login](../diagrams/uml/activity_login.png)

![Figure 4.15: Flowchart — Authentication decision logic](../diagrams/uml/flowchart_authentication.png)

## 4.4 Database Design

The database is SQLite, accessed through the Django ORM. There are eight application models. The full field-level description is given in the separate data dictionary; a summary follows.

| Model (app) | Purpose | Key fields |
|---|---|---|
| `User` (accounts) | Extends Django's `AbstractUser` | `full_name`, `email` (unique, stored lower case), `mobile_number`, `role` (USER/ADMIN), `email_verified`, inherited `username`, `password` (hash), `is_active`, `is_staff` |
| `AuthenticationImage` (gallery) | Picture offered for enrollment | `title` (unique), `description`, `alt_text`, `image`, `width`, `height` (filled automatically), `category`, `attribution`, `is_active`, timestamps |
| `GraphicalCredential` (authentication) | A user's graphical password | `user` (one-to-one), `authentication_image` (FK, PROTECT), `encrypted_coordinate_data` (binary Fernet token), `credential_version`, timestamps |
| `LoginAttempt` (security) | One authentication event | `user` (FK, nullable), `attempted_username`, `timestamp`, `success`, `event_type`, `lockout_status`, `safe_failure_reason`, `completion_time_ms` |
| `AccountLockout` (security) | Failure counter and lock state | `user` (one-to-one), `failed_attempt_count`, `locked_at`, `lockout_until`, `is_locked`, `total_lockouts`, `updated_at` |
| `SecurityAuditLog` (security) | Security-relevant actions | `actor` (FK), `target_user` (FK), `event_type`, `description`, `timestamp` |
| `QuizQuestion` (awareness) | Multiple-choice question | `question`, `option_a`..`option_d`, `correct_option`, `explanation`, `display_order`, `is_active` |
| `QuizResult` (awareness) | Score of a signed-in user | `user` (FK), `total_questions`, `correct_answers`, `score` (0–100), `completed_at`; check constraint `correct_answers <= total_questions` |

Important design decisions:

- `GraphicalCredential.authentication_image` uses `on_delete=PROTECT`, so an image in use cannot be deleted; the administrator page deactivates it instead.
- `LoginAttempt` never stores coordinates. `safe_failure_reason` uses fixed categories such as `INVALID_SEQUENCE`, `IMAGE_MISMATCH`, `UNKNOWN_ACCOUNT` and `ACCOUNT_LOCKED`, which never reveal which point was wrong.
- `LoginAttempt.event_type` distinguishes `GRAPHICAL_LOGIN`, `ADMIN_LOGIN` and `ACCOUNT_LOCKED` events, so lockout events can be counted separately in analytics.
- Indexes are defined on frequently filtered columns, for example `LoginAttempt(user, -timestamp)` and `AuthenticationImage(is_active, category)`.

![Figure 4.16: Entity–relationship diagram](../diagrams/er/er_diagram.png)

## 4.5 Module Design

The application is organised into the following functional modules:

1. **Registration** — account creation, recovery password hashing, e-mail verification.
2. **Image gallery** — browsing and filtering of active images by category.
3. **Enrollment** — selecting five points, confirming them and storing the encrypted credential.
4. **Graphical login** — identifier entry, image display without markers, JSON verification.
5. **Click-point verification** — validation, decryption and tolerance comparison on the server.
6. **Account lockout and throttling** — consecutive failure counter, timed lock, admin unlock, IP throttle.
7. **User dashboard** — profile, enrollment status, last login, failures, activity timeline, history.
8. **Graphical password management** — change of the graphical password after confirming the recovery password.
9. **Administrator dashboard** — statistics, charts and management pages.
10. **Security analytics and evaluation** — metrics calculated from real database records with date filters.
11. **Security awareness** — eight educational topics and a five-question quiz.
12. **Account recovery** — expiring, single-use e-mail link that leads to re-enrollment.

## 4.6 Security Design

| Concern | Design decision |
|---|---|
| Storage of click points | Fernet encryption with a dedicated key (`GRAPHICAL_PASSWORD_ENCRYPTION_KEY`) separate from `SECRET_KEY` |
| Storage of text passwords | Django PBKDF2 hashing for recovery and administrator passwords |
| Guessing attacks | 5 consecutive failures → 5-minute lock; 20 verification requests per 60 seconds per IP |
| Account enumeration | Decoy image for unknown identifiers; single generic failure message; same "check your inbox" message for recovery |
| Timing of comparison | All five points are always compared; the loop does not stop at the first wrong point |
| Race conditions | Verification runs inside `transaction.atomic()`; SQLite uses `IMMEDIATE` transaction mode |
| Request forgery | Django CSRF middleware; JSON requests send the `X-CSRFToken` header; logout is POST-only |
| Sessions | Session rotated at login; 1-hour cookie age; expires when the browser closes; HttpOnly and SameSite=Lax |
| Clickjacking and sniffing | `X_FRAME_OPTIONS = "DENY"`, `SECURE_CONTENT_TYPE_NOSNIFF = True` |
| Image uploads | Pillow checks real format (JPEG/PNG/WEBP), minimum 400 × 300 px, maximum 5 MB |
| Logging | Coordinates are never written to logs, database logs or error messages |

<!-- pagebreak -->

# Chapter 5 — Implementation

This chapter explains how each module was implemented. Code excerpts are copied from the project source; some long functions are shortened, and only the relevant lines are shown.

## 5.1 Registration Module

Registration is handled by `RegistrationForm` (`accounts/forms.py`) and the `register` view (`accounts/views.py`). The form collects full name, e-mail address, username, an optional mobile number and a recovery password (entered twice). It checks that the e-mail and username are not already in use, ignoring letter case, that the username has at least four characters, and that the recovery password passes Django's password validators (minimum length 8, not entirely numeric, not a common password and not too similar to the user's details).

The recovery password is **not** used for daily login. It is stored as a Django hash and is used only to confirm sensitive actions such as changing the graphical password.

```python
def save(self, commit=True):
    user = super().save(commit=False)
    user.set_password(self.cleaned_data["recovery_password"])  # hashed (PBKDF2)
    if commit:
        user.save()
    return user
```

After a successful registration the view writes a `REGISTRATION` audit entry, sends an e-mail verification link and starts an enrollment flow in the session:

```python
def register(request):
    """Module 01 – create an account, then continue to graphical password enrollment."""
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = services.register_user(form)
        services.send_verification_email(request, user)
        flow.start_enrollment(request, user, purpose="registration")
        ...
        return redirect("authentication:enroll")
    return render(request, "accounts/register.html", {"form": form})
```

The enrollment flow (`authentication/flow.py`) stores only the user id, the purpose (`registration`, `recovery` or `change`) and an expiry time of 30 minutes. The e-mail verification token is created by `EmailVerificationTokenGenerator`, which includes the `email_verified` flag in its hash, so the link stops working once the address is verified.

![Figure 5.1: Registration page](../screenshots/04_registration_page.png)

## 5.2 Image Gallery Module

Authentication images are stored in the `AuthenticationImage` model. The demonstration data contains twelve images, two in each of six categories: Nature, Animals, Landscapes, Buildings, Abstract patterns and Flowers. Ten are Unsplash photographs and two abstract images are generated by a script. Only images with `is_active=True` are offered to users, and the gallery can be filtered by category.

When an administrator uploads a new image, `validate_authentication_image` (`gallery/validators.py`) opens the file with Pillow rather than trusting its extension:

```python
max_bytes = settings.AUTH_IMAGE_MAX_UPLOAD_MB * 1024 * 1024
if uploaded_file.size > max_bytes:
    raise ValidationError(f"Image file is too large. The maximum size is {settings.AUTH_IMAGE_MAX_UPLOAD_MB} MB.")

try:
    uploaded_file.seek(0)
    with Image.open(uploaded_file) as img:
        img_format = img.format
        width, height = img.size
        img.verify()  # detects truncated / corrupted files
except (UnidentifiedImageError, OSError, SyntaxError):
    raise ValidationError("The uploaded file is not a valid image.")
finally:
    uploaded_file.seek(0)

if img_format not in settings.AUTH_IMAGE_ALLOWED_FORMATS:
    ...
```

The `width` and `height` fields are filled automatically by Django's `ImageField` and are later used by the verification algorithm to measure distances in the image's true proportions.

![Figure 5.2: Image gallery with category filters](../screenshots/05_image_gallery.png)

## 5.3 Enrollment Module

After choosing an image the user reaches the enrollment canvas. The browser component `GraphicalCanvas` (`static/js/graphical-canvas.js`) draws the image on an HTML5 Canvas with exactly the same aspect ratio as the picture, so the canvas area equals the visible image. Every click is converted to **normalised coordinates** between 0 and 1:

```javascript
_normalise(clientX, clientY) {
  const rect = this.canvas.getBoundingClientRect();
  const x = (clientX - rect.left) / rect.width;
  const y = (clientY - rect.top) / rect.height;
  return { x, y };
}

_addPoint(point) {
  // Reject anything outside the picture (e.g. on the rounded border).
  if (point.x < 0 || point.x > 1 || point.y < 0 || point.y > 1) return;
  if (this.isComplete()) { this.flash("shake"); return; }
  this.points.push({ x: +point.x.toFixed(5), y: +point.y.toFixed(5) });
  if (!this.options.showMarkers) this.flash("flash");
  this._changed();
}
```

Because the coordinates are fractions of the image size, the same spot on the picture produces the same numbers on a phone, a laptop or a large monitor.

During the first phase ("create"), numbered markers, dashed lines showing the order and a shaded **tolerance circle** around each point are drawn, so the user understands how precisely they will need to click. The user can undo the last point or reset all points. The canvas also supports the keyboard: arrow keys move a cross-hair (Shift for larger steps), Enter or Space selects a point and Backspace undoes.

In the second phase ("confirm"), the markers are hidden by default (a toggle can show them) and the user clicks the same five points again, just as one types a new text password twice. The browser then sends both sequences as JSON to `/graphical-enrollment/save/`.

On the server, `parse_points` (`authentication/validators.py`) checks that exactly five points are present and that every value is a finite number between 0 and 1. Then `enroll_graphical_password` (`authentication/services.py`) performs three further checks: the image must be active, no two points may be closer than the tolerance radius, and the confirmation must match the original sequence:

```python
if points_too_close(points, image.width, image.height):
    raise EnrollmentError("Two of your points are too close together. Choose clearly separate points.")

if not sequences_match(confirmation_points, points, image.width, image.height):
    raise EnrollmentError("The confirmation clicks did not match your chosen points. Please try again.")

encrypted = encrypt_points(image.pk, points)
credential = GraphicalCredential.objects.select_for_update().filter(user=user).first()
if credential is None:
    credential = GraphicalCredential.objects.create(
        user=user, authentication_image=image, encrypted_coordinate_data=encrypted
    )
    event = SecurityAuditLog.EventType.ENROLLMENT
    ...
else:
    credential.authentication_image = image
    credential.encrypted_coordinate_data = encrypted
    credential.credential_version += 1
    credential.save()
```

### 5.3.1 Encryption of the Credential

Click points can never be reproduced exactly, so a one-way hash of the raw numbers cannot be used for a tolerant comparison. The project therefore uses **Fernet** reversible authenticated encryption [23] (`authentication/encryption.py`). The image id is placed inside the encrypted payload, so the credential is bound to its image:

```python
def encrypt_points(image_id, points):
    payload = {
        "v": 1,
        "image_id": int(image_id),
        "points": [[round(float(x), 6), round(float(y), 6)] for x, y in points],
    }
    return _get_fernet().encrypt(json.dumps(payload).encode("utf-8"))
```

The key comes from the `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` environment variable, created with `python manage.py generate_encryption_key --write`. If decryption fails (wrong key or tampered data), `decrypt_points` raises `CredentialDecryptionError` with a message that never contains coordinate values. If the key is lost, users must re-enroll through account recovery.

After a successful registration enrollment the user is signed in and redirected to the dashboard.

![Figure 5.3: Enrollment in progress with numbered markers and tolerance circles](../screenshots/06_enrollment_progress.png)

![Figure 5.4: All five points selected](../screenshots/07_enrollment_five_points.png)

![Figure 5.5: Confirmation step](../screenshots/08_enrollment_confirm.png)

![Figure 5.6: User dashboard immediately after first enrollment](../screenshots/09_user_dashboard_first_login.png)

## 5.4 Graphical Login Module

Login is a two-step process:

1. **Identifier step** (`/login/`): the user types a username or e-mail address. The view calls `login_image_for(identifier)` and stores a *login challenge* (identifier, image id and issue time) in the session. The challenge expires after 300 seconds.
2. **Image step** (`/graphical-login/`): the image is shown on the canvas with `showMarkers: false`. Each click causes a short flash and fills a progress dot, but no marker is drawn, to reduce shoulder-surfing. The enrolled points are never sent to the browser; only public image information (id, URL, size, alt text, title) is included in the page.

If the identifier does not belong to a usable account, the system still shows an image — a **decoy** chosen deterministically from the identifier with an HMAC, so the same unknown username always sees the same picture:

```python
def decoy_image_for(identifier):
    images = list(active_images().order_by("pk").values_list("pk", flat=True))
    if not images:
        return None
    digest = hmac.new(settings.SECRET_KEY.encode(), identifier.strip().lower().encode(), hashlib.sha256).digest()
    index = int.from_bytes(digest[:4], "big") % len(images)
    return AuthenticationImage.objects.get(pk=images[index])
```

When five points have been clicked, the Sign-in button becomes active. The browser sends the image id, the points and the time taken (in milliseconds) to `/graphical-verify/`:

```javascript
const duration = startedAt ? Math.round(performance.now() - startedAt) : null;
const result = await postJSON(config.verifyUrl, {
  image_id: config.image.id,
  points: widget.getPoints(),
  duration_ms: duration,
});
if (result.success) {
  showAlert(els.alert, "success", "Verified! Signing you in…");
  window.location.assign(result.redirect);
  return;
}
```

The `postJSON` helper sends the CSRF token in the `X-CSRFToken` header. Error messages from the server are inserted with `textContent`, never as HTML.

The `graphical_verify` view first applies throttling, then checks the login challenge, parses the points and calls `attempt_graphical_login`. A successful login calls Django's `login()`, which rotates the session key, and returns a redirect URL (the administrator dashboard for staff users, otherwise the user dashboard). A failed attempt returns HTTP 401 with the generic message *"Authentication failed. Please check your image and click sequence and try again."*; a locked account returns HTTP 423; throttling returns HTTP 429.

![Figure 5.7: Login — identifier step](../screenshots/10_login_identifier.png)

![Figure 5.8: Graphical login in progress (no markers shown)](../screenshots/11_graphical_login_progress.png)

![Figure 5.9: Failed login with the generic error message](../screenshots/12_login_failed.png)

## 5.5 Click-Point Verification Module

### 5.5.1 Tolerance Formula

Two clicks match when the distance between them, measured in the image's real proportions, is at most a fixed fraction of the image diagonal. Let the enrolled point be (x1, y1) and the submitted point (x2, y2), both normalised to the range 0 to 1, and let the image be W pixels wide and H pixels high. With dx = x2 − x1 and dy = y2 − y1:

`distance = sqrt((dx*W)^2 + (dy*H)^2) / sqrt(W^2 + H^2)`

A point is accepted if `distance <= 0.05`, where 0.05 is `TOLERANCE_PERCENT / 100` with the default value of 5. Multiplying dx by W and dy by H converts the normalised difference back into pixels, so the accepted area is a true circle on the image, even on wide pictures. Dividing by the diagonal makes the tolerance independent of the image's pixel size.

```python
def normalized_distance(point_a, point_b, image_width, image_height):
    width = image_width or 1
    height = image_height or 1
    diagonal = math.hypot(width, height)
    dx_pixels = (point_a[0] - point_b[0]) * width
    dy_pixels = (point_a[1] - point_b[1]) * height
    return math.hypot(dx_pixels, dy_pixels) / diagonal


def sequences_match(submitted, enrolled, image_width, image_height):
    if len(submitted) != len(enrolled):
        return False
    limit = tolerance_fraction()
    all_points_match = True
    for submitted_point, enrolled_point in zip(submitted, enrolled):
        point_ok = normalized_distance(submitted_point, enrolled_point, image_width, image_height) <= limit
        all_points_match = all_points_match and point_ok
    return all_points_match
```

Two properties of `sequences_match` are important:

- **Order matters.** The submitted point at position *i* is compared only with the enrolled point at position *i*. The correct points in reverse order are rejected (test TC-AUTH-05).
- **All points are always checked.** The loop does not stop at the first wrong point, so the response time does not reveal which point was wrong.

### 5.5.2 Worked Example on an 800 × 600 Image

For an image of width W = 800 px and height H = 600 px:

- Diagonal = sqrt(800² + 600²) = sqrt(640 000 + 360 000) = sqrt(1 000 000) = **1000 px**.
- Tolerance radius = 0.05 × 1000 = **50 px**.

**Case 1 — accepted.** Enrolled point (0.500, 0.400); submitted point (0.540, 0.440).

- dx = 0.040 → 0.040 × 800 = 32 px
- dy = 0.040 → 0.040 × 600 = 24 px
- pixel distance = sqrt(32² + 24²) = sqrt(1024 + 576) = sqrt(1600) = 40 px
- normalised distance = 40 / 1000 = 0.040 ≤ 0.05 → **point accepted**

**Case 2 — rejected.** Enrolled point (0.500, 0.400); submitted point (0.560, 0.450).

- dx = 0.060 → 48 px; dy = 0.050 → 30 px
- pixel distance = sqrt(48² + 30²) = sqrt(2304 + 900) = sqrt(3204) ≈ 56.6 px
- normalised distance ≈ 0.0566 > 0.05 → **point rejected**, so the whole attempt fails.

These values agree with the automated tests: TC-TOL-01 checks that a 0.1 horizontal step on an 800 × 600 image gives 80 / 1000 = 0.08; TC-AUTH-06 shifts every point by 40 px (4 % of the diagonal) and the login succeeds; TC-AUTH-07 shifts one point by 60 px (6 %) and the login fails.

### 5.5.3 The Verification Procedure

`attempt_graphical_login` (`authentication/services.py`) runs the whole check inside one database transaction, in this order:

1. Find the user by username or e-mail (case-insensitive). If none exists, log `UNKNOWN_ACCOUNT` and fail.
2. Fetch and lock the user's `AccountLockout` row. If the account is currently locked, log a blocked attempt and return a locked result.
3. If the account is inactive (`ACCOUNT_INACTIVE`) or has no credential (`NO_CREDENTIAL`), fail.
4. If the submitted points were malformed, the reason is `INVALID_REQUEST`.
5. Decrypt the stored credential. If decryption fails, log `CREDENTIAL_ERROR` without counting towards lockout (it is not the user's fault).
6. Check that the submitted image id equals the stored image id (`IMAGE_MISMATCH` otherwise) and that the sequences match (`INVALID_SEQUENCE` otherwise).
7. On success, reset the failure counter and log a successful attempt. On failure, increase the counter, log the attempt and, if the limit is reached, lock the account.

```python
image_ok = submitted_image_id == stored_image_id == image.pk
points_ok = sequences_match(raw_points_or_error, stored_points, image.width, image.height)
if not image_ok:
    reason = Reason.IMAGE_MISMATCH
elif not points_ok:
    reason = Reason.INVALID_SEQUENCE

if reason is None:
    security_services.reset_failed_attempts(lockout)
    security_services.record_login_attempt(
        user=user, attempted_username=identifier, success=True, completion_time_ms=completion_time_ms
    )
    return LoginResult(success=True, user=user, message="Welcome back!")

newly_locked = security_services.register_failed_attempt(lockout)
```

Note that malformed and partial submissions (for example only 3 points) are still counted as failed attempts (test TC-AUTH-08), so an attacker cannot avoid the lockout by sending broken requests.

## 5.6 Account Lockout Module

The lockout state is held in the `AccountLockout` table, never only in the browser session, so opening a new browser or clearing cookies does not reset it (test TC-LOCK-07). The default policy is `MAX_FAILED_ATTEMPTS = 5` and `LOCKOUT_MINUTES = 5`, both configurable in `.env`.

```python
def register_failed_attempt(lockout):
    policy = _policy()
    lockout.failed_attempt_count += 1
    newly_locked = False
    if lockout.failed_attempt_count >= policy["MAX_FAILED_ATTEMPTS"]:
        now = timezone.now()
        lockout.is_locked = True
        lockout.locked_at = now
        lockout.lockout_until = now + timedelta(minutes=policy["LOCKOUT_MINUTES"])
        lockout.total_lockouts += 1
        newly_locked = True
    lockout.save()

    if newly_locked:
        record_audit_event(
            SecurityAuditLog.EventType.ACCOUNT_LOCKED,
            f"Account locked for {policy['LOCKOUT_MINUTES']} minutes after "
            f"{lockout.failed_attempt_count} consecutive failed attempts.",
            target_user=lockout.user,
        )
    return newly_locked
```

Other behaviour:

- **Consecutive** failures are counted: a successful login resets the counter (`reset_failed_attempts`), so four failures, one success and four more failures do not lock the account (TC-LOCK-05).
- When the lock time has passed, `_expire_if_needed` automatically lifts the lock the next time the row is read (TC-LOCK-04).
- An administrator can unlock an account early from the Locked Accounts page; this resets the counter and writes an `ACCOUNT_UNLOCKED` audit entry (TC-LOCK-06).
- A lockout also adds an `ACCOUNT_LOCKED` row to `LoginAttempt` so that lockout events can be counted in analytics.

**Concurrency.** `get_lockout_for_update` uses `select_for_update()`. Because SQLite does not support row locks, `settings.py` sets the SQLite `transaction_mode` to `IMMEDIATE`, which takes the write lock at the start of every atomic block. Simultaneous requests are therefore processed one after another. Test TC-LOCK-09 sends eight simultaneous wrong attempts from parallel threads and confirms that all are recorded, exactly one lock is created and three are blocked as locked.

**Throttling.** Independently of accounts, `is_throttled` counts verification requests per client IP address in Django's cache using a fixed window. By default more than 20 requests in 60 seconds return HTTP 429 (TC-LOCK-08). The IP address is used only as a temporary cache key and is not written to the database.

**Administrator login.** Administrators sign in with username and password at `/admin-dashboard/login/`. `attempt_admin_login` (`dashboard/services.py`) applies the same lockout policy and logs `ADMIN_LOGIN` events.

![Figure 5.10: Account locked after five consecutive failures](../screenshots/19_account_locked.png)

## 5.7 User Dashboard Module

The user dashboard (`/dashboard/`) is built from `user_dashboard_data` in `dashboard/services.py`. It shows the user's enrolled image and credential version, the previous successful login (the newest success is the current sign-in, so the one before it is shown), the total number of successful logins, the number of failed graphical login attempts, the five most recent failures, the lockout state, the latest quiz result and a timeline of recent security events from the audit log.

```python
def user_dashboard_data(user):
    attempts = LoginAttempt.objects.filter(user=user)
    successes = attempts.filter(success=True, event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN)
    # The newest success is the current sign-in, so "last login" is the one before it.
    recent_successes = list(successes[:2])
    previous_login = recent_successes[1] if len(recent_successes) > 1 else None
    lockout = AccountLockout.objects.filter(user=user).first()
    return {
        "credential": GraphicalCredential.objects.select_related("authentication_image").filter(user=user).first(),
        "previous_login": previous_login,
        "success_count": successes.count(),
        "recent_failures": attempts.filter(success=False)[:5],
        ...
    }
```

Related pages:

- **Profile** (`/profile/`): the user can update full name, e-mail and mobile number. Changing the e-mail marks it as unverified and sends a new verification link (TC-PRO-01, TC-PRO-02).
- **Security history** (`/security-history/`): a paginated list of the user's own login attempts with a success/failed filter. The query is always filtered by `request.user`, and there is no user id in the URL, so a user cannot view another user's records (TC-AUTHZ-03). Users see simplified results such as "Successful sign-in" or "Failed sign-in attempt"; coordinates are never shown.
- **Change graphical password** (`/graphical-password/change/`): the user first re-enters the recovery password. If it is correct, a `change` enrollment flow starts and the user enrolls a new image and points; the `credential_version` increases by one (TC-ENR-06). A wrong recovery password is refused and logged as `CONFIRM_FAILED` in the audit log (TC-ENR-09). The old points are never displayed.

![Figure 5.11: User dashboard](../screenshots/13_user_dashboard.png)

![Figure 5.12: Profile page](../screenshots/14_profile.png)

![Figure 5.13: Security history](../screenshots/15_security_history.png)

![Figure 5.14: Changing the graphical password — recovery password confirmation](../screenshots/17_change_password_confirm.png)

## 5.8 Administrator Dashboard Module

All administrator pages are protected by the `admin_required` decorator (`core/decorators.py`). Anonymous visitors are redirected to the administrator login page, and signed-in ordinary users receive HTTP 403 Forbidden (TC-AUTHZ-01, TC-UI-05).

```python
def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), login_url="dashboard:admin_login")
        if not request.user.is_administrator:
            raise PermissionDenied("Administrator access is required.")
        return view_func(request, *args, **kwargs)

    return wrapper
```

The dashboard home page (`/admin-dashboard/`) shows **eight statistics** computed by `admin_overview()` in `security/analytics.py`: total users, active users, inactive users, total login attempts, successful attempts, failed attempts, currently locked accounts and active images. Ordinary users are counted separately from administrators. It also shows **four Chart.js charts**:

1. A bar chart of successful and failed login attempts per day for the last 14 days.
2. A doughnut chart of successful versus failed attempts.
3. A line chart of new user registrations per day for the last 30 days.
4. A bar chart of active images and enrolled users per image category.

The home page also lists the eight most recent attempts and up to five locked accounts.

The other administrator pages are:

| Page | Route | Function |
|---|---|---|
| Users | `/admin-dashboard/users/` | List of users with attempt and failure counts; activate/deactivate (an administrator cannot change their own account) |
| Images | `/admin-dashboard/images/` | List, add, edit and remove images; an image in use is deactivated instead of deleted |
| Login activity | `/admin-dashboard/login-activity/` | All login attempts with search |
| Failed attempts | `/admin-dashboard/failed-attempts/` | Failed attempts only, with safe reasons |
| Locked accounts | `/admin-dashboard/locked-accounts/` | Currently locked accounts with remaining time and an Unlock button |
| Analytics | `/admin-dashboard/analytics/` | Application-wide evaluation metrics with date filters |
| Audit logs | `/admin-dashboard/audit-logs/` | Security audit log with search and event-type filter |
| Settings | `/admin-dashboard/settings/` | Read-only view of the security configuration (values are changed in `.env`) |

The image removal logic relies on the `PROTECT` rule of the foreign key:

```python
try:
    file_name = image.image.name
    storage = image.image.storage
    image.delete()
    storage.delete(file_name)
    record_audit_event(SecurityAuditLog.EventType.IMAGE_REMOVED, f"Image '{title}' removed.", actor=request.user)
    messages.success(request, f"Image '{title}' removed.")
except ProtectedError:
    image.is_active = False
    image.save(update_fields=["is_active", "updated_at"])
    ...
```

![Figure 5.15: Administrator login](../screenshots/21_admin_login.png)

![Figure 5.16: Administrator dashboard with statistics and charts](../screenshots/22_admin_dashboard.png)

![Figure 5.17: User management](../screenshots/23_admin_users.png)

![Figure 5.18: Image management](../screenshots/24_admin_images.png)

![Figure 5.19: Adding an authentication image](../screenshots/25_admin_image_add.png)

![Figure 5.20: Login activity](../screenshots/26_admin_login_activity.png)

![Figure 5.21: Failed attempts](../screenshots/27_admin_failed_attempts.png)

![Figure 5.22: Locked accounts](../screenshots/28_admin_locked_accounts.png)

![Figure 5.23: Security audit logs](../screenshots/30_admin_audit_logs.png)

## 5.9 Security Analytics Module

Analytics are calculated by `security/analytics.py` directly from database records; no number is hard-coded. The function `evaluation_summary(start, end, user=None)` is used both for the administrator analytics page (all users) and for the personal evaluation page (`/evaluation/`, filtered to the signed-in user). The date range is read from `?start=` and `?end=` parameters; the default is the last 30 days, and the range is limited to 366 days.

The metrics are:

- total login attempts (graphical and administrator logins), successful attempts, failed attempts and attempts blocked because the account was locked;
- number of lockout events (`ACCOUNT_LOCKED` rows, counted separately);
- success rate as a percentage;
- average completion time of graphical logins and average completion time of successful logins, in seconds;
- a breakdown of failure reasons;
- daily successful and failed attempts for a chart.

```python
attempts = qs.filter(event_type__in=LOGIN_EVENTS)
totals = attempts.aggregate(
    total=Count("id"),
    successful=Count("id", filter=Q(success=True)),
    failed=Count("id", filter=Q(success=False)),
    blocked=Count("id", filter=Q(safe_failure_reason=LoginAttempt.FailureReason.ACCOUNT_LOCKED)),
)
timing = attempts.filter(event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN, completion_time_ms__isnull=False)
avg_all = timing.aggregate(v=Avg("completion_time_ms"))["v"]
avg_success = timing.filter(success=True).aggregate(v=Avg("completion_time_ms"))["v"]

total = totals["total"] or 0
success_rate = round(100 * totals["successful"] / total, 1) if total else None
```

The completion time is measured in the browser from the moment the login image has loaded until the user submits, and the server limits it to the range 0 to 10 minutes. Test TC-ANA-01 creates a known set of records (2 users, 3 successes, 1 failure, 1 lock) and checks that the administrator overview and evaluation summary report exactly these numbers.

![Figure 5.24: Administrator analytics page](../screenshots/29_admin_analytics.png)

![Figure 5.25: Personal evaluation page of a user](../screenshots/16_user_evaluation.png)

## 5.10 Security Awareness Module

The public page `/security-awareness/` explains eight topics in simple language: text-based passwords, graphical passwords, dictionary attacks, brute-force attempts, shoulder-surfing, account lockout, credential protection and usability. It also contains a comparison table of text and graphical passwords.

The quiz at `/quiz/` presents five multiple-choice questions stored in the `QuizQuestion` model; the questions are inserted by a data migration (`awareness/migrations/0002_seed_quiz_questions.py`). Because the quiz is purely educational, the correct answers and explanations are sent to the browser so that instant feedback can be shown after each question. The final score is nevertheless **recalculated on the server**:

```python
questions = list(QuizQuestion.objects.filter(is_active=True)[:5])
if not questions:
    return JsonResponse({"success": False, "message": "The quiz has no questions yet."}, status=400)
correct = sum(1 for q in questions if str(answers.get(str(q.id), "")).upper() == q.correct_option)
total = len(questions)
score = round(100 * correct / total)
saved = False
if request.user.is_authenticated:
    QuizResult.objects.create(user=request.user, total_questions=total, correct_answers=correct, score=score)
    saved = True
```

Anonymous visitors receive their score but nothing is saved (TC-QUIZ-03); for signed-in users a `QuizResult` is stored and the latest result appears on the dashboard.

![Figure 5.26: Security awareness page](../screenshots/03_security_awareness.png)

![Figure 5.27: Quiz with instant feedback](../screenshots/18_quiz_feedback.png)

## 5.11 Account Recovery Module

A user who forgets the graphical password opens `/account/recovery/` and enters an e-mail address. The page always shows the same "check your inbox" message, whether or not the address belongs to an account, so it cannot be used to discover accounts (TC-REC-01). If an active account exists, a link is e-mailed (printed to the terminal in development).

The link token is produced by `RecoveryTokenGenerator` (`accounts/tokens.py`), which extends Django's `PasswordResetTokenGenerator`. The token is signed with an HMAC and expires after `PASSWORD_RESET_TIMEOUT` (30 minutes). Its hash includes the current graphical credential version:

```python
class RecoveryTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "graphipass.accounts.RecoveryTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        credential = getattr(user, "graphical_credential", None)
        version = credential.credential_version if credential else 0
        return f"{user.pk}{user.password}{version}{user.is_active}{timestamp}"
```

When the user follows a valid link, a `recovery` enrollment flow starts and the user enrolls a new image and points. Enrollment increases `credential_version`, which automatically invalidates the link, making it single-use (TC-REC-02). The recovery enrollment also resets the failure counter, so a locked account can be recovered. A tampered token shows an "invalid link" page with HTTP 400 (TC-REC-03). The previous graphical password is never shown.

![Figure 5.28: Account recovery request page](../screenshots/20_account_recovery.png)

## 5.12 Demonstration Data

The management command `python manage.py seed_demo` creates the twelve images, one administrator and four synthetic demo users with graphical passwords. With the option `--with-activity`, it also creates simulated login history. This is explained further in Section 7.1.

<!-- pagebreak -->

# Chapter 6 — Testing

## 6.1 Testing Strategy

Testing was carried out at several levels, from individual functions to the complete user interface in a real browser. The tests are written with Django's `TestCase` (built on Python's `unittest`) and Selenium WebDriver. They are run with:

```bash
python manage.py test                      # 67 tests (62 unit/integration + 5 Selenium)
python scripts/run_tests_report.py         # same, and writes documentation/testing/test_results.md
```

Tests use a temporary SQLite file database (not in-memory) so that the concurrency test behaves like the real application, and a throw-away Fernet key generated for each run. The test files are:

| File | Number of tests | Main focus |
|---|---|---|
| `accounts/tests.py` | 11 | Registration, profile, e-mail verification, recovery |
| `authentication/tests.py` | 27 | Tolerance, enrollment, encryption, graphical login, authorisation |
| `security/tests.py` | 16 | Lockout, throttling, concurrency, history, analytics |
| `gallery/tests.py` | 5 | Image validation and gallery filtering |
| `awareness/tests.py` | 3 | Awareness page and quiz |
| `tests/test_ui_selenium.py` | 5 | End-to-end browser tests in headless Chrome |

## 6.2 Unit Testing

Unit tests check individual functions in isolation, for example:

- `normalized_distance` returns 0.08 for a 0.1 horizontal step on an 800 × 600 image (TC-TOL-01).
- `parse_points` rejects out-of-range, non-numeric, NaN and missing values (TC-TOL-02).
- `encrypt_points` produces bytes with no readable coordinates, and `decrypt_points` returns the original image id and points in order (TC-ENR-04, TC-ENR-05).
- Decryption with a different key or tampered data raises `CredentialDecryptionError` (TC-ENR-07).
- The image validator accepts an 800 × 600 JPEG and rejects small images, GIF files, fake `.jpg` text files and files over 5 MB (TC-IMG-01 to TC-IMG-04).

## 6.3 Integration Testing

Integration tests send real HTTP requests through Django's test client and check the database afterwards. Examples are the complete registration-to-enrollment flow (TC-REG-01, TC-ENR-01), login with correct and incorrect points (TC-AUTH-01 to TC-AUTH-13), the change-password flow (TC-ENR-06, TC-ENR-09) and the recovery flow (TC-REC-02).

## 6.4 Functional Testing

Functional tests verify each requirement from the user's point of view: registration validation messages (TC-REG-02 to TC-REG-05), only active images in the gallery (TC-IMG-05), the quiz score (TC-QUIZ-01 to TC-QUIZ-03), profile updates (TC-PRO-01, TC-PRO-02) and the analytics numbers (TC-ANA-01).

## 6.5 Security Testing

Security tests focus on the protective features:

- **Lockout and throttling:** TC-LOCK-01 to TC-LOCK-09, including expiry, reset on success, administrator unlock, persistence across new browser sessions, throttling and simultaneous requests.
- **Information leakage:** the login page source contains no stored coordinates or encrypted data (TC-AUTH-12); failures are logged without coordinates (TC-AUTH-03); unknown users see a decoy image and the generic message (TC-AUTH-11).
- **Request forgery and sessions:** requests without a CSRF token are rejected with HTTP 403 (TC-AUTH-15); logout via GET is refused with HTTP 405 (TC-AUTH-14).
- **Authorisation:** ordinary users receive HTTP 403 on every administrator URL (TC-AUTHZ-01); anonymous users are redirected to login (TC-AUTHZ-02); users see only their own history (TC-AUTHZ-03); only administrators can upload or delete images (TC-AUTHZ-04).
- **Credential storage:** the recovery password is stored as a Django PBKDF2 hash (TC-REC-04).

## 6.6 User Interface Testing (Selenium)

Five browser tests run in headless Google Chrome using Selenium; Selenium Manager downloads the matching driver automatically. If Chrome is not installed these tests are reported as skipped. The tests click on the real canvas element at computed positions:

- TC-UI-01: register, pick an image, click five points and confirm them.
- TC-UI-02: wrong-order clicks, then correct clicks.
- TC-UI-03: five wrong attempts lead to the locked warning and a disabled Sign-in button.
- TC-UI-04: the administrator dashboard renders four Chart.js charts without JavaScript errors.
- TC-UI-05: an ordinary user opening `/admin-dashboard/` sees the 403 page.

## 6.7 Test Results

The results below were generated by `scripts/run_tests_report.py` on 2026-12-22 14:36:54 using Python 3.13.12, Django 5.2.20 on Darwin 25.3.0.

**Summary: Total 67 · Passed 67 · Failed 0 · Skipped 0 · Execution time 32.84 s**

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

## 6.8 Test Summary by Category

| Category | Test IDs | Count | Passed |
|---|---|---|---|
| Registration and profile | TC-REG-01..05, TC-PRO-01..02 | 7 | 7 |
| Enrollment and encryption | TC-ENR-01..10 | 10 | 10 |
| Tolerance and parsing | TC-TOL-01..02 | 2 | 2 |
| Graphical login | TC-AUTH-01..15 | 15 | 15 |
| Authorisation | TC-AUTHZ-01..06 | 6 | 6 |
| Lockout and throttling | TC-LOCK-01..09 | 9 | 9 |
| Image validation and gallery | TC-IMG-01..05 | 5 | 5 |
| Account recovery | TC-REC-01..04 | 4 | 4 |
| Quiz | TC-QUIZ-01..03 | 3 | 3 |
| Analytics | TC-ANA-01 | 1 | 1 |
| Browser (Selenium) | TC-UI-01..05 | 5 | 5 |
| **Total** | | **67** | **67** |

<!-- pagebreak -->

# Chapter 7 — Results and Discussion

## 7.1 Source of the Results

It is important to be clear about what the results in this chapter represent:

1. **Automated test results.** The 67 automated tests listed in Chapter 6 all passed. These are the main verified results of the project.
2. **Functional walkthrough.** The screenshots in this report were captured by the script `scripts/capture_screenshots.py`, which drives the real user interface with Selenium and headless Chrome: it registers a new user, enrolls a graphical password by clicking on the canvas, signs in, demonstrates a failed attempt and a lockout, and then visits the administrator pages. The screenshots therefore show the application working end to end.
3. **Simulated dashboard history.** The login history, charts and statistics visible in the dashboard and analytics screenshots were produced by `python manage.py seed_demo --with-activity`. This command runs **real verification calls** through the same `attempt_graphical_login` service that the login page uses, but with **simulated user input**: for each demo user it makes 8 to 14 attempts, of which about 70 % are the correct points with small random "hand jitter" (up to ±0.012 in each normalised coordinate), about 15 % are the correct points in reverse order and about 15 % are random points. It also makes a few attempts with unknown usernames. It then **back-dates the timestamps** so the records are spread over the previous 14 days, and finally clears the lockout counters so demo accounts start unlocked.

Consequently, the numbers in the charts (success rates, average completion times, failure reasons) reflect simulated input and are **not** measurements of real users. **No usability study with human participants was conducted** for this project, and no claim is made about how easy GraphiPass is to remember or use compared with text passwords.

## 7.2 Functional Outcomes

All planned modules were implemented and work as designed. The following table summarises the outcome of each module, with the evidence for it.

| Module | Outcome | Evidence |
|---|---|---|
| Registration | Accounts created with hashed recovery password and verification e-mail | TC-REG-01..05, Figure 5.1 |
| Image gallery | 12 images in 6 categories, filtered, only active images shown | TC-IMG-05, Figure 5.2 |
| Enrollment | Five points, confirmation step, too-close points rejected, encrypted storage | TC-ENR-01..10, Figures 5.3–5.5 |
| Graphical login | Two-step login, markers hidden, decoy image, generic errors | TC-AUTH-01..15, Figures 5.7–5.9 |
| Verification | Ordered comparison within 5 % of the diagonal | TC-TOL-01, TC-AUTH-05..07 |
| Lockout | 5 failures → 5-minute lock, admin unlock, concurrency-safe, throttling | TC-LOCK-01..09, Figure 5.10 |
| User dashboard | Status, counts, history, profile, evaluation, change password | TC-AUTHZ-03, TC-PRO-01..02, Figures 5.11–5.14 |
| Administrator dashboard | 8 statistics, 4 charts, management pages | TC-UI-04, TC-AUTHZ-01..06, Figures 5.15–5.23 |
| Analytics | Metrics computed from database records with date filters | TC-ANA-01, Figures 5.24–5.25 |
| Awareness | 8 topics, 5-question quiz, server-side scoring | TC-QUIZ-01..03, Figures 5.26–5.27 |
| Recovery | Expiring, single-use link, enumeration-safe message | TC-REC-01..04, Figure 5.28 |

The landing page introduces the system and links to registration, login and the awareness material:

![Figure 7.1: Landing page](../screenshots/01_landing_page.png)

The interface is responsive. On a mobile-sized screen, the navigation collapses and the canvas scales to the screen width while keeping the image's aspect ratio. Because coordinates are normalised, a password enrolled on a desktop can be entered on a phone.

![Figure 7.2: Landing page on a mobile screen](../screenshots/32_mobile_landing.png)

![Figure 7.3: Graphical login on a mobile screen](../screenshots/33_mobile_graphical_login.png)

## 7.3 Authentication Evaluation

The behaviour of the verification algorithm was evaluated with deterministic tests rather than human participants:

- **Exact match** — correct image and exact points are accepted (TC-AUTH-01).
- **Within tolerance** — every point shifted by 40 px on an 800 × 600 image (4 % of the 1000 px diagonal) is accepted (TC-AUTH-06).
- **Outside tolerance** — a single point shifted by 60 px (6 %) causes the whole attempt to fail (TC-AUTH-07).
- **Order** — correct points in reverse order are rejected (TC-AUTH-05).
- **Image binding** — correct points submitted for another image are rejected with `IMAGE_MISMATCH` (TC-AUTH-04).
- **Partial input** — three of five points are rejected and still counted as a failure (TC-AUTH-08).

With the default settings, the tolerance radius is 5 % of the diagonal. For the 800 × 600 example this is 50 px; for an 800 × 533 image the radius is about 48 px. The literature suggests that this value represents a trade-off: a larger tolerance is more forgiving for users but reduces the effective password space, while a smaller tolerance makes login harder [7]. The value can be changed with `GP_TOLERANCE_PERCENT`, but the choice of 5 % was not validated with a user study.

## 7.4 Dashboard Analytics

The administrator dashboard (Figure 5.16) and analytics page (Figure 5.24) display statistics that are computed live from the database. The user evaluation page (Figure 5.25) shows the same metrics for one user. In the screenshots, these pages show the simulated 14-day history described in Section 7.1 together with the activity produced by the screenshot walkthrough (registration, a failed attempt and a lockout). The charts correctly separate successful and failed attempts per day, show failure reasons such as "Click sequence did not match" and "Unknown account", and count lockout events separately. Test TC-ANA-01 confirms that the calculations are exact for a known data set.

These analytics demonstrate that the monitoring functions work. They are not evidence of real-world login success rates.

## 7.5 Advantages Observed

1. **Device independence.** Normalised coordinates allow the same password to be used at any screen size.
2. **Protected storage.** The database contains only Fernet tokens; tests confirm that no readable coordinates appear in storage or in the page source.
3. **Effective lockout.** The database-backed lock survives new browser sessions and remains correct under simultaneous requests.
4. **Reduced information leakage.** One generic message, decoy images, uniform recovery responses and safe failure reasons avoid revealing which accounts exist or which point was wrong.
5. **Visibility.** Users and administrators can review authentication history and audit events.
6. **Educational value.** The awareness page and quiz explain the concepts behind the system.
7. **Simplicity.** The code is organised in small service functions that a beginner can follow and test.

## 7.6 Known Limitations

1. **Educational implementation.** The system has not been security-audited and is not intended for production use.
2. **Hot-spots.** Users may choose obvious points on an image, and published work has shown such hot-spots can be exploited [13]. The project only rejects points that are too close together.
3. **Reversible storage.** Points are encrypted rather than hashed. Anyone who obtains both the database and the encryption key can recover the points. Robust discretisation [11] would allow hashing and is suggested as future work.
4. **Shoulder-surfing.** Hiding markers helps, but an observer can still watch the cursor or finger [9].
5. **Lockout as denial of service.** An attacker who knows a username can lock the account deliberately by making five wrong attempts, a known risk of lockout policies [21]. The lock is short (5 minutes) and an administrator can unlock it.
6. **Throttling scope.** The throttle uses Django's local-memory cache, so its counts are per server process and are lost on restart.
7. **Single image.** All five points are on one image; multi-image schemes such as CCP [12] were not implemented.
8. **Accessibility.** A keyboard alternative exists, but graphical passwords remain difficult for users with visual impairments.
9. **E-mail.** By default e-mails are printed to the console; SMTP must be configured for real delivery.
10. **No user study.** Memorability, login time and error rates with real users were not measured.

## 7.7 Security Observations

- **Encryption key management** is critical. The Fernet key is stored in `.env`, separate from `SECRET_KEY`, and must never be committed to version control. If it is lost, all users must re-enroll through account recovery.
- **The recovery password is a fallback secret.** It is hashed with PBKDF2 and only confirms sensitive actions, but its strength still matters; Django's password validators are applied.
- **Recovery links** are signed, expire after 30 minutes and become invalid after re-enrollment because the credential version is part of the token hash.
- **CSRF and session protection** come from Django's middleware: JSON endpoints require the CSRF header, logout is POST-only, the session key is rotated at login, and cookies are HttpOnly with SameSite=Lax. In production mode (`DJANGO_DEBUG=False`) secure cookies, HSTS and HTTPS redirect are switched on.
- **Privacy of logs.** The `LoginAttempt` model has no field for coordinates and the client IP is used only as a temporary cache key, which limits the personal data stored.
- **Lockout threshold.** NIST SP 800-63B allows up to 100 consecutive failures before lockout [20]; the stricter threshold of 5 was chosen for demonstration and can be changed with `GP_MAX_FAILED_ATTEMPTS`.

<!-- pagebreak -->

# Chapter 8 — Conclusion and Future Enhancement

## 8.1 Conclusion

This project designed and implemented **GraphiPass**, an educational graphical password authentication system based on the click-point (cued-recall) approach introduced by PassPoints. Users choose one of twelve images and five ordered points; the points are captured as normalised coordinates on an HTML5 Canvas, encrypted with Fernet and verified on the server against a circular tolerance equal to 5 % of the image diagonal.

Around this core, the project implemented the supporting features that a realistic authentication system needs: registration with a hashed recovery password and e-mail verification, database-backed account lockout that is safe under concurrent requests, IP-based throttling, decoy images and generic errors against account enumeration, complete login and audit logging without coordinates, a user dashboard, an administrator dashboard with eight statistics and four charts, analytics with date filters, a security awareness module with a quiz, and expiring single-use account recovery links.

All 67 automated tests, including five Selenium browser tests, passed. The functional walkthrough performed by the screenshot script confirmed that the full user and administrator workflows operate in a real browser. The literature survey shows that click-based graphical passwords have real weaknesses, notably hot-spots and shoulder-surfing, and these limitations apply to this project as well. No usability study was carried out, so no claims are made about memorability or user preference. Within these limits, the project meets its objectives as a working, well-tested and explainable academic implementation.

## 8.2 Future Enhancements

1. **Robust discretisation** [11] so that click points can be stored as a salted hash rather than encrypted values.
2. **Multiple images per password** in the style of Cued Click-Points [12], with implicit feedback.
3. **Hot-spot reduction** using a persuasive viewport as in PCCP [16], or warnings when users select commonly chosen areas.
4. **Shoulder-surfing resistance**, for example a convex-hull style challenge [10].
5. **A formal usability study** with real participants, measuring memorability, login time and error rate over several weeks, following the methodological advice in [15].
6. **Two-factor authentication**, combining the graphical password with a one-time code.
7. **User-uploaded images**, with automatic checks for image complexity.
8. **Shared cache (for example Redis)** for throttling across multiple server processes.
9. **Production database** such as PostgreSQL with row-level locking.
10. **Improved accessibility**, including an alternative authentication path for users who cannot use visual passwords.
11. **Administrator notifications** by e-mail when an account is locked repeatedly.
12. **Key rotation support** for the Fernet key using `MultiFernet`.

<!-- pagebreak -->

# References

[1] G. E. Blonder, "Graphical password," U.S. Patent 5 559 961, Sep. 1996.

[2] R. Morris and K. Thompson, "Password security: A case history," *Communications of the ACM*, vol. 22, no. 11, pp. 594–597, 1979.

[3] A. Adams and M. A. Sasse, "Users are not the enemy," *Communications of the ACM*, vol. 42, no. 12, pp. 40–46, 1999.

[4] I. Jermyn, A. Mayer, F. Monrose, M. K. Reiter, and A. D. Rubin, "The design and analysis of graphical passwords," in *Proc. 8th USENIX Security Symposium*, 1999.

[5] R. Dhamija and A. Perrig, "Déjà Vu: A user study using images for authentication," in *Proc. 9th USENIX Security Symposium*, 2000.

[6] S. Wiedenbeck, J. Waters, J.-C. Birget, A. Brodskiy, and N. Memon, "PassPoints: Design and longitudinal evaluation of a graphical password system," *International Journal of Human-Computer Studies*, vol. 63, no. 1–2, pp. 102–127, 2005.

[7] S. Wiedenbeck, J. Waters, J.-C. Birget, A. Brodskiy, and N. Memon, "Authentication using graphical passwords: Effects of tolerance and image choice," in *Proc. Symposium on Usable Privacy and Security (SOUPS)*, 2005.

[8] X. Suo, Y. Zhu, and G. S. Owen, "Graphical passwords: A survey," in *Proc. 21st Annual Computer Security Applications Conference (ACSAC)*, 2005.

[9] F. Tari, A. A. Ozok, and S. H. Holden, "A comparison of perceived and real shoulder-surfing risks between alphanumeric and graphical passwords," in *Proc. SOUPS*, 2006.

[10] S. Wiedenbeck, J. Waters, L. Sobrado, and J.-C. Birget, "Design and evaluation of a shoulder-surfing resistant graphical password scheme," in *Proc. Working Conference on Advanced Visual Interfaces (AVI)*, 2006.

[11] J.-C. Birget, D. Hong, and N. Memon, "Graphical passwords based on robust discretization," *IEEE Transactions on Information Forensics and Security*, vol. 1, no. 3, pp. 395–399, 2006.

[12] S. Chiasson, P. C. van Oorschot, and R. Biddle, "Graphical password authentication using cued click points," in *Proc. ESORICS 2007*, LNCS 4734, pp. 359–374, 2007.

[13] J. Thorpe and P. C. van Oorschot, "Human-seeded attacks and exploiting hot-spots in graphical passwords," in *Proc. 16th USENIX Security Symposium*, 2007.

[14] D. Florêncio and C. Herley, "A large-scale study of web password habits," in *Proc. 16th International World Wide Web Conference (WWW)*, 2007.

[15] R. Biddle, S. Chiasson, and P. C. van Oorschot, "Graphical passwords: Learning from the first twelve years," *ACM Computing Surveys*, vol. 44, no. 4, Art. 19, 2012.

[16] S. Chiasson, E. Stobert, A. Forget, R. Biddle, and P. C. van Oorschot, "Persuasive cued click-points: Design, implementation, and evaluation of a knowledge-based authentication mechanism," *IEEE Transactions on Dependable and Secure Computing*, vol. 9, no. 2, pp. 222–235, 2012.

[17] J. Bonneau, "The science of guessing: Analyzing an anonymized corpus of 70 million passwords," in *Proc. IEEE Symposium on Security and Privacy*, 2012.

[18] J. Bonneau, C. Herley, P. C. van Oorschot, and F. Stajano, "The quest to replace passwords: A framework for comparative evaluation of web authentication schemes," in *Proc. IEEE Symposium on Security and Privacy*, 2012.

[19] R. N. Shepard, "Recognition memory for words, sentences, and pictures," *Journal of Verbal Learning and Verbal Behavior*, vol. 6, no. 1, pp. 156–163, 1967.

[20] P. A. Grassi et al., "Digital identity guidelines: Authentication and lifecycle management," NIST Special Publication 800-63B, 2017.

[21] OWASP Foundation, "Authentication Cheat Sheet," OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

[22] Django Software Foundation, "Django documentation (version 5.2)." [Online]. Available: https://docs.djangoproject.com/en/5.2/

[23] Python Cryptographic Authority, "Fernet (symmetric encryption) — cryptography documentation." [Online]. Available: https://cryptography.io/en/latest/fernet/

<!-- pagebreak -->

# Appendix A — Installation Guide

The following steps work on Windows, macOS and Linux with Python 3.11 or later.

1. Open a terminal in the project folder `graphical_password_auth`.
2. Create and activate a virtual environment.
3. Install the dependencies.
4. Generate the secret key and Fernet encryption key.
5. Create the database.
6. Load the demonstration data.
7. Start the development server and open http://127.0.0.1:8000/ in a browser.

```bash
cd graphical_password_auth
python -m venv .venv
# Windows:  .venv\Scripts\activate        macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

python manage.py generate_encryption_key --write   # creates .env with SECRET_KEY + Fernet key
python manage.py migrate                            # creates db.sqlite3 (+ 5 quiz questions)
python manage.py seed_demo --with-activity          # demo images, users, simulated history
python manage.py runserver
```

The `seed_demo` command accepts `--with-activity` (simulate 14 days of login attempts, as described in Section 7.1) and `--reset` (remove demo users and all logs first).

**Configuration.** Settings are read from the `.env` file:

| Variable | Default | Meaning |
|---|---|---|
| `DJANGO_SECRET_KEY` | generated | Django signing key |
| `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` | generated | Fernet key for coordinates |
| `GP_CLICK_POINTS` | 5 | Points per graphical password |
| `GP_TOLERANCE_PERCENT` | 5 | Tolerance radius, % of image diagonal |
| `GP_MAX_FAILED_ATTEMPTS` | 5 | Failures before lockout |
| `GP_LOCKOUT_MINUTES` | 5 | Lockout duration |
| `GP_THROTTLE_MAX_REQUESTS` / `GP_THROTTLE_WINDOW_SECONDS` | 20 / 60 | Verification requests per IP per window |
| `EMAIL_BACKEND` | console | E-mails are printed in the terminal |

The `.env` file must never be committed to version control. To run the tests:

```bash
python manage.py test
```

<!-- pagebreak -->

# Appendix B — User Manual Summary

1. **Register.** Click *Register*, fill in full name, e-mail, username, optional mobile number and a recovery password (twice), accept the academic-demonstration notice and submit.
2. **Choose an image.** Browse the gallery, optionally filter by category, and select a picture you will remember.
3. **Create your graphical password.** Click five distinct points in an order you will remember. Numbered markers and tolerance circles help you. Use *Undo* or *Reset* if needed. Points that are too close together will be rejected.
4. **Confirm.** Click the same five points again in the same order and save. You are signed in and taken to your dashboard.
5. **Sign in later.** Click *Login*, enter your username or e-mail, then click your five points on the image. No markers are shown; the progress dots count your clicks. Click *Sign in*.
6. **If sign-in fails.** A general message is shown. After five consecutive failures the account is locked for five minutes.
7. **Dashboard.** View your image, previous login, success and failure counts and recent security activity.
8. **Security history and evaluation.** Review your own login attempts and personal metrics with date filters.
9. **Change graphical password.** Open *Change graphical password*, enter your recovery password, then choose a new image and points.
10. **Forgot your graphical password?** Use *Account recovery*, enter your e-mail and follow the link (valid for 30 minutes, usable once) to create a new graphical password.
11. **Learn.** Read the security awareness page and take the five-question quiz.
12. **Sign out** using the *Logout* button.

<!-- pagebreak -->

# Appendix C — Administrator Manual Summary

1. **Sign in** at `/admin-dashboard/login/` with the administrator username and password. Five consecutive failures lock the administrator account as well.
2. **Dashboard.** Review the eight statistics and four charts and the most recent attempts and locked accounts.
3. **Users.** View attempt and failure counts; activate or deactivate ordinary users. You cannot change your own account status.
4. **Images.** Add images (JPEG, PNG or WEBP; at least 400 × 300 px; at most 5 MB) with title, category, description, alternative text and attribution. Edit or remove images; an image used by enrolled users is deactivated instead of deleted.
5. **Login activity and failed attempts.** Search all attempts or view failures with their safe reasons.
6. **Locked accounts.** See remaining lock time and click *Unlock* to remove a lock early. The action is recorded in the audit log.
7. **Analytics.** Select a date range to see totals, success rate, completion times, lockout events, failure reasons and daily activity.
8. **Audit logs.** Search and filter security events by type.
9. **Settings.** View the current security configuration (point count, tolerance, lockout, throttle, image rules, session and recovery durations, e-mail backend and whether the encryption key is configured). Values are changed in `.env` and take effect after restarting the server.
10. **Django admin.** The standard Django administration site is available at `/django-admin/` for advanced maintenance.

<!-- pagebreak -->

# Appendix D — Sample Test Data

The command `python manage.py seed_demo` creates the following synthetic data for local development and demonstration only. Passwords and click points are intentionally **not** reproduced in this report; the development credentials are documented in the project `README.md`. During the final demonstration it is recommended to register a fresh account instead of using demo credentials.

| Role | Username | Image | Purpose |
|---|---|---|---|
| Administrator | `admin` | Not applicable (username and password login) | Access to the administrator dashboard |
| User | `asha.demo` | Canal Houses | Ordinary demo user |
| User | `rahul.demo` | Hilltop Castle | Ordinary demo user |
| User | `priya.demo` | Canal Houses | Ordinary demo user |
| User | `lockout.demo` | Hilltop Castle | Demonstrating the five-strike lockout (excluded from simulated activity) |

The twelve authentication images are:

| Category | Images |
|---|---|
| Nature | Forest Waterfall, Valley River |
| Animals | Leopard on the Trail, Walruses on the Beach |
| Landscapes | Fjord Viewpoint, Snowy Mountain Camp |
| Buildings | Canal Houses, Hilltop Castle |
| Flowers | Pink Blossoms, Orange Lilies |
| Abstract patterns | Geometric Mosaic, Wave Rings |

The `migrate` command also inserts five security awareness quiz questions through a data migration. With `--with-activity`, simulated login records are generated as described in Section 7.1; they are demonstration data only.

<!-- pagebreak -->

# Appendix E — Additional Screenshots

![Figure E.1: About page](../screenshots/02_about_page.png)

![Figure E.2: Administrator settings page (read-only security configuration)](../screenshots/31_admin_settings.png)

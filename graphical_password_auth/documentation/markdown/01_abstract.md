# Abstract

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## Project Title

**Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring** (application name: GraphiPass)

## Introduction

Text passwords remain the most common method of user authentication, yet users frequently choose weak passwords, reuse them across services or forget complex combinations. Research on human memory indicates that people generally recall visual information more easily than arbitrary strings of characters. Graphical passwords use this observation by asking the user to authenticate through interaction with an image instead of typing a secret string.

## Problem Statement

Conventional password systems depend on the user remembering strong, unique text strings, which encourages insecure behaviour. In addition, many simple academic login systems do not limit repeated guessing, do not record authentication activity and do not give administrators visibility of suspicious behaviour.

## Proposed System

The proposed system is a web application in which a user selects an image from a gallery during registration and clicks five points on it in a chosen order. The points are recorded as normalised coordinates, so that the password does not depend on screen size, and are stored in encrypted form using Fernet symmetric encryption. During login, the user identifies the account, the enrolled image is displayed, and the user must click the same points in the same order. The server accepts a click if it lies within a tolerance radius of five percent of the image diagonal. After five consecutive failures the account is locked for five minutes. Every authentication attempt is recorded without storing click coordinates, and an administrator dashboard presents statistics, charts, locked accounts and audit logs.

## Objectives

- To implement image-based click-point enrollment and ordered click-point verification.
- To support a configurable click-position tolerance.
- To protect stored graphical credentials through encryption.
- To prevent repeated guessing through temporary account lockout and request throttling.
- To monitor successful and unsuccessful login attempts.
- To provide an administrator dashboard with analytics.
- To evaluate the usability and security limitations of graphical authentication.

## Scope

The system is intended for academic demonstration on a single server with a small number of users. It covers registration, graphical enrollment, graphical login, account recovery by e-mail link, credential change, user and administrator dashboards, login analytics and a security awareness quiz. It is not presented as a certified production authentication product.

## Technology Stack

Python, Django 5, SQLite, Pillow, the Python cryptography library (Fernet), HTML5, CSS3, Bootstrap 5, Bootstrap Icons, JavaScript ES6 with the HTML Canvas API, Chart.js, and Django TestCase with Selenium for automated testing.

## Expected Outcome

The expected outcome is a stable, working application that demonstrates graphical password enrollment and verification, encrypted credential storage, account lockout and login monitoring. The automated test suite of 67 test cases passed completely in the final run. The project also identifies the known limitations of click-based graphical passwords, such as shoulder-surfing and predictable "hot-spot" regions, and suggests directions for future improvement.

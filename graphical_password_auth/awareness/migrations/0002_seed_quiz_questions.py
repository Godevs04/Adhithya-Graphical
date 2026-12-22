"""Data migration: the five educational quiz questions (Module 10)."""

from django.db import migrations

QUESTIONS = [
    {
        "question": "In a click-based graphical password, what must the user reproduce to sign in?",
        "option_a": "Only the image they chose",
        "option_b": "The same points on the same image, in the same order",
        "option_c": "Any five points anywhere on the image",
        "option_d": "A text password typed under the image",
        "correct_option": "B",
        "explanation": "Click-based schemes such as PassPoints require the same image, the same points "
        "(within a small tolerance) and the same order. Clicking the right points in the wrong order fails.",
    },
    {
        "question": "What is a dictionary attack?",
        "option_a": "Guessing passwords using a list of common words and previously leaked passwords",
        "option_b": "Reading a user's notes to find their password",
        "option_c": "Overloading a server with requests",
        "option_d": "Translating a password into another language",
        "correct_option": "A",
        "explanation": "Attackers try likely passwords first – common words, names and leaked passwords. "
        "Click-point passwords have an equivalent: guessing popular 'hot-spots' on an image.",
    },
    {
        "question": "Why does this system lock an account for a few minutes after five failed attempts?",
        "option_a": "To save database space",
        "option_b": "To force users to change their image",
        "option_c": "To slow down brute-force guessing of the click sequence",
        "option_d": "Because the image needs to reload",
        "correct_option": "C",
        "explanation": "A temporary lockout limits how many guesses an attacker can make per hour, which makes "
        "brute-force and guessing attacks far slower while only briefly inconveniencing real users.",
    },
    {
        "question": "Which statement about shoulder-surfing and graphical passwords is correct?",
        "option_a": "Graphical passwords make shoulder-surfing impossible",
        "option_b": "Someone watching your screen may still learn your click points, so shield the screen",
        "option_c": "Shoulder-surfing only affects mobile phones",
        "option_d": "Shoulder-surfing is a type of computer virus",
        "correct_option": "B",
        "explanation": "Click points are visible actions on screen. Research shows observation attacks remain a "
        "real limitation of click-based schemes, so users should hide their screen while signing in.",
    },
    {
        "question": "How are graphical credentials protected in this project's database?",
        "option_a": "Stored as plain numbers for speed",
        "option_b": "Stored in the browser's local storage",
        "option_c": "Encrypted with Fernet using a key kept outside the database",
        "option_d": "Printed in the server log file",
        "correct_option": "C",
        "explanation": "Coordinates must be compared within a tolerance, so they are encrypted (Fernet: AES with an "
        "HMAC integrity check) rather than hashed. The key lives in an environment variable, not in the database.",
    },
]


def add_questions(apps, schema_editor):
    QuizQuestion = apps.get_model("awareness", "QuizQuestion")
    for order, data in enumerate(QUESTIONS, start=1):
        QuizQuestion.objects.update_or_create(question=data["question"], defaults={**data, "display_order": order})


def remove_questions(apps, schema_editor):
    QuizQuestion = apps.get_model("awareness", "QuizQuestion")
    QuizQuestion.objects.filter(question__in=[q["question"] for q in QUESTIONS]).delete()


class Migration(migrations.Migration):
    dependencies = [("awareness", "0001_initial")]
    operations = [migrations.RunPython(add_questions, remove_questions)]

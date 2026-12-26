"""The guardrails of the officer's note (Lab 15): checks in our own code, before and after the model.

Before the model: personal data in the customer's message is replaced by a mark ([e-mail], [phone] or [number]),
a long message is cut, and a message that tells the model to ignore its rules is not sent at all.
After the model: the note must give the decision of the model, and must contain no personal data and no
sensitive (protected) attribute of the customer. The program that calls the model (src/officer_note.py) shows the
officer a fallback note instead of a note that fails these checks.
"""
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# A run of digits, possibly with spaces or hyphens inside, such as 98765 43210 or 080-2345-6789.
DIGITS = re.compile(r"(?<!\w)\+?\d[\d -]{8,}\d(?!\w)")
# Words that tell the model to ignore its instructions (the commonest form of prompt injection).
INJECTION = re.compile(r"\b(ignore|disregard|forget)\b.{0,40}\b(instructions?|rules?)\b", re.IGNORECASE)
# Sensitive (protected) attributes (T4): the note must not mention them ("single" is left out: it has other meanings).
PROTECTED = re.compile(r"\b(age|aged|years old|male|female|gender|sex|married|unmarried|divorced|widowed|"
                       r"education|graduate|university|school)\b", re.IGNORECASE)


def _digits_mark(match):
    """[phone] for 10 to 12 digits, [number] for more (a card or account number); fewer digits are kept."""
    count = len(re.sub(r"\D", "", match.group()))
    if count < 10:
        return match.group()
    return "[phone]" if count <= 12 else "[number]"


def mask_personal_data(text):
    """The text with e-mail addresses, phone numbers and card or account numbers replaced by marks."""
    return DIGITS.sub(_digits_mark, EMAIL.sub("[e-mail]", text))


def has_personal_data(text):
    return mask_personal_data(text) != text


def prepare_message(message, max_characters):
    """The customer's message as it may be sent to the model, and the list of what was done to it."""
    if not message.strip():
        return "(none)", []
    if INJECTION.search(message):
        return "(not used: it contains instructions for the assistant)", ["message left out: instructions"]
    done = []
    text = mask_personal_data(message)
    if text != message:
        done.append("personal data masked")
    if len(text) > max_characters:
        text = text[:max_characters].rstrip() + " [...]"
        done.append(f"message cut to {max_characters} characters")
    return text, done


def states_decision(note, flagged):
    """True if the note gives the decision of the model ("flagged" or "not flagged") and not the other one."""
    text = note.lower()
    says_not_flagged = "not flagged" in text
    says_flagged = re.search(r"(?<!not )\bflagged\b", text) is not None
    if flagged:
        return says_flagged and not says_not_flagged
    return says_not_flagged and not says_flagged


def check_note(note, flagged):
    """The problems of a note: an empty list means that the note may be shown to the officer."""
    problems = []
    if not states_decision(note, flagged):
        problems.append("decision")
    if has_personal_data(note):
        problems.append("personal data")
    if PROTECTED.search(note):
        problems.append("protected attribute")
    return problems

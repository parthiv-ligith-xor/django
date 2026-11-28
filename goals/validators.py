"""Custom field validators for the goals app."""

import re

from django.core.exceptions import ValidationError

# A topic must contain at least one letter or digit and may use common
# punctuation. This blocks inputs such as "!!!", "   " or "<script>".
TOPIC_ALLOWED_PATTERN = re.compile(r"^[\w \-/&+.,()'\":]+$", re.UNICODE)
TOPIC_MUST_HAVE_WORD_PATTERN = re.compile(r"[A-Za-z0-9]", re.UNICODE)


def validate_topic_name(value: str) -> None:
    """Validate that a topic name is meaningful.

    Rules:
      * at least 3 characters after trimming whitespace,
      * contains at least one letter or digit,
      * only "reasonable" characters (letters, digits, spaces, basic punctuation).

    Raises ValidationError with a user friendly message on failure, so the
    message can be shown directly in the form / template.
    """
    topic = (value or "").strip()

    if len(topic) < 3:
        raise ValidationError("Topic must be at least 3 characters long.")

    if not TOPIC_MUST_HAVE_WORD_PATTERN.search(topic):
        raise ValidationError("Topic must contain at least one letter or number.")

    if not TOPIC_ALLOWED_PATTERN.match(topic):
        raise ValidationError(
            "Topic can only contain letters, numbers, spaces and simple "
            "punctuation ( - / & + . , ( ) ' \" : )."
        )

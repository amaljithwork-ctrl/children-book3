import json

from django import template

register = template.Library()


@register.filter
def jsonld(value):
    """
    A JSON field arrives in the template as a Python dict, which prints with single quotes
    (not valid JSON). This turns it into real JSON and stops "</script>" from ending the tag early.
    """
    if not value:
        return ''
    if isinstance(value, str):                  # saved as text instead of as JSON
        try:
            value = json.loads(value)
        except ValueError:
            return ''
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/')
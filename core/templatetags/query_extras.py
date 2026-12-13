"""Template helpers for column-filter GET forms."""
from django import template
from django.utils.html import format_html_join

register = template.Library()


@register.simple_tag(takes_context=True)
def hidden_query(context, exclude_prefix: str = "f_", exclude: str = ""):
    """Render current GET parameters as hidden inputs.

    Filter inputs live in their own row, so every other parameter (period,
    category, sort, chart month, ...) must survive a column-filter submit.
    Parameters starting with ``exclude_prefix`` (and the comma-separated
    ``exclude`` list) are skipped because their visible input owns the name.
    """
    request = context.get("request")
    if request is None:
        return ""
    skip = {item.strip() for item in (exclude or "").split(",") if item.strip()}
    pairs = []
    for key in request.GET:
        if key.startswith(exclude_prefix) or key in skip:
            continue
        for value in request.GET.getlist(key):
            pairs.append((key, value))
    return format_html_join(
        "", '<input type="hidden" name="{}" value="{}">', pairs
    )

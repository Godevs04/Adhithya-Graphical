from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def active_nav(context, *url_names):
    """Return 'active' when the current URL name is one of `url_names`."""
    request = context.get("request")
    match = getattr(request, "resolver_match", None)
    if match and match.view_name in url_names:
        return "active"
    return ""


@register.simple_tag(takes_context=True)
def query_with(context, **kwargs):
    """Rebuild the current query string, replacing the given parameters (pagination links)."""
    request = context["request"]
    params = request.GET.copy()
    for key, value in kwargs.items():
        if value in (None, ""):
            params.pop(key, None)
        else:
            params[key] = value
    return params.urlencode()


@register.filter
def percent(value, total):
    try:
        return round(100 * float(value) / float(total), 1) if float(total) else 0
    except (TypeError, ValueError):
        return 0

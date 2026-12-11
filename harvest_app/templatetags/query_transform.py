from django import template

register = template.Library()


@register.simple_tag
def query_transform(request, **kwargs):
    """
    Return the current GET query string with some params changed.
    Used for pagination links so that the search query is kept
    when switching pages, e.g.:
    {% query_transform request page=2 %}  ->  "search_query=corn&page=2"
    A param with value None is removed from the query string.
    """

    # copy() is needed because request.GET is immutable
    updated = request.GET.copy()
    for key, value in kwargs.items():
        if value is not None:
            updated[key] = value
        else:
            updated.pop(key, None)
    return updated.urlencode()

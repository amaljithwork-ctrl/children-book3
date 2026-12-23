from .models import SEOData

SEO_PAGES = {value for value, _ in SEOData.PAGE_TYPES}


def seo(request):
    """
    The SEO row for the main pages (home, about, blog ...), found by URL name.
    Detail pages (an article, a book, an author) are not in the list, so `seo` is None there
    and base.html uses the article's or book's own SEO fields instead.
    """
    match = getattr(request, 'resolver_match', None)
    name = match.url_name if match else ''
    if name not in SEO_PAGES:
        return {'seo': None}
    return {'seo': SEOData.objects.filter(page=name).first()}
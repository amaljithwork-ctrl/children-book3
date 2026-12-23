from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Author, BlogPost, Book, SEOData


def _indexable(queryset):
    """Leave out anything whose Robots field contains "noindex"."""
    return queryset.exclude(robots__icontains='noindex')


class _Base(Sitemap):
    protocol = getattr(settings, 'SITEMAP_PROTOCOL', None)      # set to "https" in settings if needed


class StaticPagesSitemap(_Base):
    """Home, About, Services ... (the pages listed in SEOData.PAGE_TYPES), except pages set to noindex."""
    changefreq = 'monthly'

    def items(self):
        hidden = set(SEOData.objects.filter(robots__icontains='noindex').values_list('page', flat=True))
        return [value for value, _ in SEOData.PAGE_TYPES if value not in hidden]

    def location(self, item):
        return reverse(f'childapp:{item}')

    def priority(self, item):
        return 1.0 if item == 'home' else 0.8


class BlogSitemap(_Base):
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return _indexable(BlogPost.objects.published())

    def lastmod(self, obj):
        return getattr(obj, 'updated_at', None) or obj.created_at


class BookSitemap(_Base):
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        return _indexable(Book.objects.active())

    def lastmod(self, obj):
        return obj.created_at


class AuthorSitemap(_Base):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        # An author without a slug has no page (its link is just "#")
        return Author.objects.active().exclude(slug__isnull=True).exclude(slug='')

    def lastmod(self, obj):
        return obj.created_at


sitemaps = {
    'static': StaticPagesSitemap,
    'books': BookSitemap,
    'authors': AuthorSitemap,
    'blog': BlogSitemap,
}
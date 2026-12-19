from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Book, Author, BlogPost


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "home",
            "about",
            "services",
            "books",
            "authors",
            "faq",
            "blog",
            "contact",
            "awards",
            "testimonials",
            "comics",
        ]

    def location(self, item):
        return reverse(f"childapp:{item}")


class BookSitemap(Sitemap):
    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return Book.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.created_at


class AuthorSitemap(Sitemap):
    priority = 0.6
    changefreq = "monthly"

    def items(self):
        return Author.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.created_at


class BlogPostSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return BlogPost.objects.published()

    def lastmod(self, obj):
        return obj.created_at


sitemaps = {
    "static": StaticViewSitemap,
    "books": BookSitemap,
    "authors": AuthorSitemap,
    "blog": BlogPostSitemap,
}
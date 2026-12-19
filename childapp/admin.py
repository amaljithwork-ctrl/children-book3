from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from django.utils.text import Truncator
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    AboutShowcase, Author, AuthorAward, AuthorHighlight, Award, Book, BookCategory, Faq, Language, Specialty,
    AwardEmblem, AwardStat, BlogAuthor, BlogCategory, BlogPost, ContactInfo, ContactMessage,
    HeroImage, TeamMember, Testimonial, VideoTestimonial, SEOData
)


def _thumb(image, width=42, height=48):
    if not image:
        return '-'
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:4px;">',
        image.url, width, height,
    )


@admin.register(TeamMember)
class TeamMemberAdmin(ModelAdmin):
    list_display = ('photo_preview', 'name', 'role', 'order', 'is_active')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'role')
    ordering = ('order', 'id')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo)


@admin.register(Award)
class AwardAdmin(ModelAdmin):
    list_display = ('image_preview', 'title', 'order', 'is_active')
    list_display_links = ('image_preview', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)
    ordering = ('order', 'id')

    @admin.display(description='Badge')
    def image_preview(self, obj):
        return _thumb(obj.image, 48, 48)


@admin.register(VideoTestimonial)
class VideoTestimonialAdmin(ModelAdmin):
    list_display = ('thumb_preview', 'name', 'role', 'order', 'is_active')
    list_display_links = ('thumb_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'role')
    ordering = ('order', 'id')

    @admin.display(description='Thumbnail')
    def thumb_preview(self, obj):
        return _thumb(obj.thumbnail, 40, 60)


@admin.register(AboutShowcase)
class AboutShowcaseAdmin(ModelAdmin):
    """Single-row settings: no add button once the row exists, no delete."""

    def has_add_permission(self, request):
        return not AboutShowcase.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = AboutShowcase.objects.first()
        if obj:
            return redirect(reverse(
                f'admin:{self.opts.app_label}_{self.opts.model_name}_change',
                args=[obj.pk],
            ))
        return super().changelist_view(request, extra_context)


@admin.register(Faq)
class FaqAdmin(ModelAdmin):
    list_display = ('question', 'page', 'order', 'is_active')
    list_display_links = ('question',)
    list_editable = ('page', 'order', 'is_active')
    list_filter = ('page', 'is_active')
    search_fields = ('question', 'answer')
    ordering = ('page', 'order', 'id')
    save_as = True


class AuthorHighlightInline(TabularInline):
    model = AuthorHighlight
    extra = 3
    max_num = 6


class AuthorAwardInline(TabularInline):
    model = AuthorAward
    extra = 3


@admin.register(Language)
class LanguageAdmin(ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Specialty)
class SpecialtyAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Author)
class AuthorAdmin(ModelAdmin):
    list_display = ('photo_preview', 'name', 'role', 'is_verified', 'is_active')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'languages', 'specialties')
    search_fields = ('name',)
    filter_horizontal = ('languages', 'specialties')
    inlines = [AuthorHighlightInline, AuthorAwardInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'role', 'photo', 'bio', 'is_verified', 'is_active'),
        }),
        ('Used by the Authors page filters', {
            'fields': ('languages', 'specialties'),
        }),
        ('Author page: header', {
            'fields': ('eyebrow', 'eyebrow_note', 'headline'),
        }),
        ('Author page: quote box', {
            'fields': ('quote', 'quote_source', 'quote_note'),
        }),
        ('Author page: biography', {
            'fields': ('biography', 'synopsis'),
        }),
        ('Author page: notable translations', {
            'fields': ('translations_badge', 'translations_percent', 'translations_note'),
        }),
        ('Author page: honors section', {
            'fields': ('awards_summary',),
        }),
    )

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo, 40, 48)


@admin.register(BookCategory)
class BookCategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Book)
class BookAdmin(ModelAdmin):
    list_display = ('cover_preview', 'title', 'author', 'age_group', 'price', 'rating', 'order', 'is_active', 'featured_home', 'is_comic')
    list_display_links = ('cover_preview', 'title')
    list_editable = ('price', 'order', 'is_active', 'featured_home', 'is_comic')
    list_filter = ('is_active', 'featured_home', 'is_comic', 'age_group', 'categories')
    list_select_related = ('author',)
    search_fields = ('title', 'author__name')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('author',)
    filter_horizontal = ('categories',)

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'author', 'categories', 'age_group', 'cover', 'order', 'is_active', 'featured_home', 'is_comic'),
        }),
        ('Book page: details table', {
            'fields': ('eyebrow', 'eyebrow_note', 'isbn', 'binding', 'published_on',
                       'publisher', 'edition', 'pages', 'language'),
        }),
        ('Rating and price', {
            'fields': ('rating', 'rating_count', 'review_count', 'price'),
        }),
        ('Book page: summary section', {
            'fields': ('summary', 'summary_image', 'buy_url'),
        }),
        ('SEO Settings', {
            'fields': (
                'meta_title',
                'meta_description',
                'primary_keyword',
                'secondary_keywords',
                'canonical_url',
                'robots',
                'og_title',
                'og_description',
                'og_image',
                'schema_json',
            ),
        }),
    )

    @admin.display(description='Cover')
    def cover_preview(self, obj):
        return _thumb(obj.cover, 48, 48)


@admin.register(BlogCategory)
class BlogCategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(BlogAuthor)
class BlogAuthorAdmin(ModelAdmin):
    list_display = ('photo_preview', 'name', 'designation')
    list_display_links = ('photo_preview', 'name')
    search_fields = ('name', 'designation')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo, 40, 40)


@admin.register(BlogPost)
class BlogPostAdmin(ModelAdmin):
    list_display = ('cover_preview', 'title', 'category', 'author', 'published_on', 'is_published')
    list_display_links = ('cover_preview', 'title')
    list_editable = ('is_published',)
    list_filter = ('is_published', 'category', 'author')
    list_select_related = ('category', 'author')
    search_fields = ('title', 'excerpt')
    date_hierarchy = 'published_on'
    prepopulated_fields = {'slug': ('title',)}

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'category', 'author', 'cover', 'published_on', 'is_published'),
        }),
        ('Article', {
            'fields': ('excerpt', 'content'),
        }),
        ('SEO Settings', {
            'fields': (
                'meta_title',
                'meta_description',
                'primary_keyword',
                'secondary_keywords',
                'canonical_url',
                'robots',
                'og_title',
                'og_description',
                'og_image',
                'schema_json',
            ),
        }),
    )

    @admin.display(description='Cover')
    def cover_preview(self, obj):
        return _thumb(obj.cover, 64, 44)


@admin.register(ContactInfo)
class ContactInfoAdmin(ModelAdmin):
    """Single row: no add button once it exists, no delete."""

    def has_add_permission(self, request):
        return not ContactInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = ContactInfo.objects.first()
        if obj:
            return redirect(reverse(
                f'admin:{self.opts.app_label}_{self.opts.model_name}_change',
                args=[obj.pk],
            ))
        return super().changelist_view(request, extra_context)


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ('created_at', 'name', 'email', 'phone', 'short_message', 'is_handled', 'email_sent')
    list_display_links = ('created_at', 'name')
    list_editable = ('is_handled',)
    list_filter = ('is_handled', 'email_sent', 'created_at')
    search_fields = ('name', 'email', 'phone', 'message')
    date_hierarchy = 'created_at'

    fields = ('created_at', 'name', 'email', 'phone', 'message', 'is_handled', 'email_sent', 'email_error')
    readonly_fields = ('created_at', 'name', 'email', 'phone', 'message', 'email_sent', 'email_error')

    def has_add_permission(self, request):
        return False

    @admin.display(description='Message')
    def short_message(self, obj):
        return Truncator(obj.message).chars(60)


@admin.register(AwardStat)
class AwardStatAdmin(ModelAdmin):
    list_display = ('value', 'label', 'color', 'order', 'is_active')
    list_display_links = ('value', 'label')
    list_editable = ('color', 'order', 'is_active')


@admin.register(AwardEmblem)
class AwardEmblemAdmin(ModelAdmin):
    list_display = ('badge_preview', 'title', 'subtitle', 'color', 'order', 'is_active')
    list_display_links = ('badge_preview', 'title')
    list_editable = ('color', 'order', 'is_active')

    @admin.display(description='Badge')
    def badge_preview(self, obj):
        return _thumb(obj.image, 44, 44)


@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ('photo_preview', 'name', 'rating', 'short_text', 'order', 'is_active', 'created_at')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'rating')
    search_fields = ('name', 'text')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo, 40, 40)

    @admin.display(description='Review')
    def short_text(self, obj):
        return Truncator(obj.text).chars(70)


@admin.register(HeroImage)
class HeroImageAdmin(ModelAdmin):
    list_display = ('image_preview', 'title', 'order', 'is_active')
    list_display_links = ('image_preview', 'title')
    list_editable = ('order', 'is_active')

    @admin.display(description='Picture')
    def image_preview(self, obj):
        return _thumb(obj.image, 56, 56)




@admin.register(SEOData)
class SEODataAdmin(ModelAdmin):
    list_display = (
        'page',
        'meta_title',
        'primary_keyword',
    )
    search_fields = (
        'page',
        'meta_title',
        'primary_keyword',
    )
    list_filter = (
        'page',
    )
    fieldsets = (
        ('Page & Indexing', {
            'fields': ('page', 'canonical_url', 'robots'),
        }),
        ('Search Meta Tags', {
            'fields': ('meta_title', 'meta_description', 'primary_keyword', 'secondary_keywords'),
        }),
        ('Open Graph (Social Sharing)', {
            'fields': ('og_title', 'og_description', 'og_image'),
        }),
        ('Structured Data', {
            'classes': ('collapse',),
            'fields': ('schema_json',),
        }),
    )






























# from django.contrib import admin
# from django.shortcuts import redirect
# from django.urls import reverse
# from django.utils.html import format_html
# from django.utils.text import Truncator
#
# from .models import (
#     AboutShowcase, Author, AuthorAward, AuthorHighlight, Award, Book, BookCategory, Faq, Language, Specialty,
#     AwardEmblem, AwardStat, BlogAuthor, BlogCategory, BlogPost, ContactInfo, ContactMessage,
#     HeroImage, TeamMember, Testimonial, VideoTestimonial,
# )
#
#
# def _thumb(image, width=42, height=48):
#     if not image:
#         return '-'
#     return format_html(
#         '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:4px;">',
#         image.url, width, height,
#     )
#
#
# @admin.register(TeamMember)
# class TeamMemberAdmin(admin.ModelAdmin):
#     list_display = ('photo_preview', 'name', 'role', 'order', 'is_active')
#     list_display_links = ('photo_preview', 'name')
#     list_editable = ('order', 'is_active')
#     list_filter = ('is_active',)
#     search_fields = ('name', 'role')
#     ordering = ('order', 'id')
#
#     @admin.display(description='Photo')
#     def photo_preview(self, obj):
#         return _thumb(obj.photo)
#
#
# @admin.register(Award)
# class AwardAdmin(admin.ModelAdmin):
#     list_display = ('image_preview', 'title', 'order', 'is_active')
#     list_display_links = ('image_preview', 'title')
#     list_editable = ('order', 'is_active')
#     list_filter = ('is_active',)
#     search_fields = ('title',)
#     ordering = ('order', 'id')
#
#     @admin.display(description='Badge')
#     def image_preview(self, obj):
#         return _thumb(obj.image, 48, 48)
#
#
# @admin.register(VideoTestimonial)
# class VideoTestimonialAdmin(admin.ModelAdmin):
#     list_display = ('thumb_preview', 'name', 'role', 'order', 'is_active')
#     list_display_links = ('thumb_preview', 'name')
#     list_editable = ('order', 'is_active')
#     list_filter = ('is_active',)
#     search_fields = ('name', 'role')
#     ordering = ('order', 'id')
#
#     @admin.display(description='Thumbnail')
#     def thumb_preview(self, obj):
#         return _thumb(obj.thumbnail, 40, 60)
#
#
# @admin.register(AboutShowcase)
# class AboutShowcaseAdmin(admin.ModelAdmin):
#     """Single-row settings: no add button once the row exists, no delete."""
#
#     def has_add_permission(self, request):
#         return not AboutShowcase.objects.exists()
#
#     def has_delete_permission(self, request, obj=None):
#         return False
#
#     def changelist_view(self, request, extra_context=None):
#         # Jump straight to the one row instead of showing a list of one
#         obj = AboutShowcase.objects.first()
#         if obj:
#             return redirect(reverse(
#                 f'admin:{self.opts.app_label}_{self.opts.model_name}_change',
#                 args=[obj.pk],
#             ))
#         return super().changelist_view(request, extra_context)
#
#
# @admin.register(Faq)
# class FaqAdmin(admin.ModelAdmin):
#     list_display = ('question', 'page', 'order', 'is_active')
#     list_display_links = ('question',)
#     list_editable = ('page', 'order', 'is_active')
#     list_filter = ('page', 'is_active')
#     search_fields = ('question', 'answer')
#     ordering = ('page', 'order', 'id')
#     save_as = True   # "Save as new" button: copy a question to another page by changing the page
#
#
# class AuthorHighlightInline(admin.TabularInline):
#     model = AuthorHighlight
#     extra = 3
#     max_num = 6
#
#
# class AuthorAwardInline(admin.TabularInline):
#     model = AuthorAward
#     extra = 3
#
#
# @admin.register(Language)
# class LanguageAdmin(admin.ModelAdmin):
#     list_display = ('name', 'slug')
#     prepopulated_fields = {'slug': ('name',)}
#     search_fields = ('name',)
#
#
# @admin.register(Specialty)
# class SpecialtyAdmin(admin.ModelAdmin):
#     list_display = ('name', 'slug', 'order')
#     list_editable = ('order',)
#     prepopulated_fields = {'slug': ('name',)}
#     search_fields = ('name',)
#
#
# @admin.register(Author)
# class AuthorAdmin(admin.ModelAdmin):
#     list_display = ('photo_preview', 'name', 'role', 'is_verified', 'is_active')
#     list_display_links = ('photo_preview', 'name')
#     list_editable = ('is_active',)
#     list_filter = ('is_active', 'languages', 'specialties')
#     search_fields = ('name',)          # also needed for the author search box on the Book form
#     filter_horizontal = ('languages', 'specialties')
#     inlines = [AuthorHighlightInline, AuthorAwardInline]
#
#     fieldsets = (
#         (None, {
#             'fields': ('name', 'slug', 'role', 'photo', 'bio', 'is_verified', 'is_active'),
#         }),
#         ('Used by the Authors page filters', {
#             'fields': ('languages', 'specialties'),
#         }),
#         ('Author page: header', {
#             'fields': ('eyebrow', 'eyebrow_note', 'headline'),
#         }),
#         ('Author page: quote box', {
#             'fields': ('quote', 'quote_source', 'quote_note'),
#         }),
#         ('Author page: biography', {
#             'fields': ('biography', 'synopsis'),
#         }),
#         ('Author page: notable translations', {
#             'fields': ('translations_badge', 'translations_percent', 'translations_note'),
#         }),
#         ('Author page: honors section', {
#             'fields': ('awards_summary',),
#         }),
#     )
#
#     @admin.display(description='Photo')
#     def photo_preview(self, obj):
#         return _thumb(obj.photo, 40, 48)
#
#
# @admin.register(BookCategory)
# class BookCategoryAdmin(admin.ModelAdmin):
#     list_display = ('name', 'slug', 'order')
#     list_editable = ('order',)
#     prepopulated_fields = {'slug': ('name',)}
#     search_fields = ('name',)
#
#
# @admin.register(Book)
# class BookAdmin(admin.ModelAdmin):
#     list_display = ('cover_preview', 'title', 'author', 'age_group', 'price', 'rating', 'order', 'is_active', 'featured_home')
#     list_display_links = ('cover_preview', 'title')
#     list_editable = ('price', 'order', 'is_active', 'featured_home')
#     list_filter = ('is_active', 'featured_home', 'age_group', 'categories')
#     list_select_related = ('author',)
#     search_fields = ('title', 'author__name')
#     prepopulated_fields = {'slug': ('title',)}
#     autocomplete_fields = ('author',)
#     filter_horizontal = ('categories',)
#
#     fieldsets = (
#         (None, {
#             'fields': ('title', 'slug', 'author', 'categories', 'age_group', 'cover', 'order', 'is_active', 'featured_home'),
#         }),
#         ('Book page: details table', {
#             'fields': ('eyebrow', 'eyebrow_note', 'isbn', 'binding', 'published_on',
#                        'publisher', 'edition', 'pages', 'language'),
#         }),
#         ('Rating and price', {
#             'fields': ('rating', 'rating_count', 'review_count', 'price'),
#         }),
#         ('Book page: summary section', {
#             'fields': ('summary', 'summary_image', 'buy_url'),
#         }),
#     )
#
#     @admin.display(description='Cover')
#     def cover_preview(self, obj):
#         return _thumb(obj.cover, 48, 48)
#
#
# @admin.register(BlogCategory)
# class BlogCategoryAdmin(admin.ModelAdmin):
#     list_display = ('name', 'slug', 'order')
#     list_editable = ('order',)
#     prepopulated_fields = {'slug': ('name',)}
#     search_fields = ('name',)
#
#
# @admin.register(BlogAuthor)
# class BlogAuthorAdmin(admin.ModelAdmin):
#     list_display = ('photo_preview', 'name', 'designation')
#     list_display_links = ('photo_preview', 'name')
#     search_fields = ('name', 'designation')
#
#     @admin.display(description='Photo')
#     def photo_preview(self, obj):
#         return _thumb(obj.photo, 40, 40)
#
#
# @admin.register(BlogPost)
# class BlogPostAdmin(admin.ModelAdmin):
#     list_display = ('cover_preview', 'title', 'category', 'author', 'published_on', 'is_published')
#     list_display_links = ('cover_preview', 'title')
#     list_editable = ('is_published',)
#     list_filter = ('is_published', 'category', 'author')
#     list_select_related = ('category', 'author')
#     search_fields = ('title', 'excerpt')
#     date_hierarchy = 'published_on'
#     prepopulated_fields = {'slug': ('title',)}
#
#     fieldsets = (
#         (None, {
#             'fields': ('title', 'slug', 'category', 'author', 'cover', 'published_on', 'is_published'),
#         }),
#         ('Article', {
#             'fields': ('excerpt', 'content'),
#         }),
#     )
#
#     @admin.display(description='Cover')
#     def cover_preview(self, obj):
#         return _thumb(obj.cover, 64, 44)
#
#
# @admin.register(ContactInfo)
# class ContactInfoAdmin(admin.ModelAdmin):
#     """Single row: no add button once it exists, no delete."""
#
#     def has_add_permission(self, request):
#         return not ContactInfo.objects.exists()
#
#     def has_delete_permission(self, request, obj=None):
#         return False
#
#     def changelist_view(self, request, extra_context=None):
#         obj = ContactInfo.objects.first()
#         if obj:
#             return redirect(reverse(
#                 f'admin:{self.opts.app_label}_{self.opts.model_name}_change',
#                 args=[obj.pk],
#             ))
#         return super().changelist_view(request, extra_context)
#
#
# @admin.register(ContactMessage)
# class ContactMessageAdmin(admin.ModelAdmin):
#     list_display = ('created_at', 'name', 'email', 'phone', 'short_message', 'is_handled', 'email_sent')
#     list_display_links = ('created_at', 'name')
#     list_editable = ('is_handled',)
#     list_filter = ('is_handled', 'email_sent', 'created_at')
#     search_fields = ('name', 'email', 'phone', 'message')
#     date_hierarchy = 'created_at'
#
#     # Messages are read-only: the only thing you change is the "handled" tick
#     fields = ('created_at', 'name', 'email', 'phone', 'message', 'is_handled', 'email_sent', 'email_error')
#     readonly_fields = ('created_at', 'name', 'email', 'phone', 'message', 'email_sent', 'email_error')
#
#     def has_add_permission(self, request):
#         return False
#
#     @admin.display(description='Message')
#     def short_message(self, obj):
#         return Truncator(obj.message).chars(60)
#
#
# @admin.register(AwardStat)
# class AwardStatAdmin(admin.ModelAdmin):
#     list_display = ('value', 'label', 'color', 'order', 'is_active')
#     list_display_links = ('value', 'label')
#     list_editable = ('color', 'order', 'is_active')
#
#
# @admin.register(AwardEmblem)
# class AwardEmblemAdmin(admin.ModelAdmin):
#     list_display = ('badge_preview', 'title', 'subtitle', 'color', 'order', 'is_active')
#     list_display_links = ('badge_preview', 'title')
#     list_editable = ('color', 'order', 'is_active')
#
#     @admin.display(description='Badge')
#     def badge_preview(self, obj):
#         return _thumb(obj.image, 44, 44)
#
#
# @admin.register(Testimonial)
# class TestimonialAdmin(admin.ModelAdmin):
#     list_display = ('photo_preview', 'name', 'rating', 'short_text', 'order', 'is_active', 'created_at')
#     list_display_links = ('photo_preview', 'name')
#     list_editable = ('order', 'is_active')
#     list_filter = ('is_active', 'rating')
#     search_fields = ('name', 'text')
#
#     @admin.display(description='Photo')
#     def photo_preview(self, obj):
#         return _thumb(obj.photo, 40, 40)
#
#     @admin.display(description='Review')
#     def short_text(self, obj):
#         return Truncator(obj.text).chars(70)
#
#
# @admin.register(HeroImage)
# class HeroImageAdmin(admin.ModelAdmin):
#     list_display = ('image_preview', 'title', 'order', 'is_active')
#     list_display_links = ('image_preview', 'title')
#     list_editable = ('order', 'is_active')
#
#     @admin.display(description='Picture')
#     def image_preview(self, obj):
#         return _thumb(obj.image, 56, 56)
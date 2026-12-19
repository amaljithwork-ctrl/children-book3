import html as html_lib
import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import Truncator, slugify
from tinymce.models import HTMLField      # pip install django-tinymce

YOUTUBE_RE = re.compile(
    r'(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/))([\w-]{11})'
)


def validate_youtube_url(value):
    if not YOUTUBE_RE.search(value):
        raise ValidationError(
            'Enter a valid YouTube link (watch?v=..., youtu.be/..., /embed/... or /shorts/...).'
        )


class TeamMember(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    photo = models.ImageField(
        upload_to='team/',
        width_field='photo_width',
        height_field='photo_height',
        help_text='Recommended: about 400 x 457 px (portrait), WebP or JPG.',
    )
    # Filled automatically, used for width/height attributes (prevents layout shift)
    photo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    photo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        indexes = [models.Index(fields=['is_active', 'order'])]

    def __str__(self):
        return f'{self.name} ({self.role})'


class Award(models.Model):
    title = models.CharField(max_length=150, help_text='Also used as the image alt text.')
    image = models.ImageField(
        upload_to='awards/',
        width_field='image_width',
        height_field='image_height',
    )
    image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        indexes = [models.Index(fields=['is_active', 'order'])]

    def __str__(self):
        return self.title


class AboutShowcase(models.Model):
    """
    Single-row settings for the video card and awards text on the About page.
    Only one row is allowed (pk is always 1).
    """
    video_url = models.URLField(
        validators=[validate_youtube_url],
        help_text='Any YouTube link, e.g. https://www.youtube.com/watch?v=0VFm4-kL0gc',
    )
    video_thumbnail = models.ImageField(
        upload_to='about/',
        width_field='thumb_width',
        height_field='thumb_height',
        help_text='16:9 image, about 1280 x 720 px.',
    )
    thumb_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    thumb_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    awards_text = models.TextField(
        help_text='Paragraph shown above the award badges.',
    )
    awards_background = models.ImageField(
        upload_to='about/',
        blank=True,
        help_text='Optional background image for the awards section.',
    )

    class Meta:
        verbose_name = 'About page: video & awards'
        verbose_name_plural = 'About page: video & awards'

    def __str__(self):
        return 'About page: video & awards'

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce a single row
        super().save(*args, **kwargs)

    @property
    def youtube_id(self):
        match = YOUTUBE_RE.search(self.video_url or '')
        return match.group(1) if match else ''


class VideoTestimonial(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    video_url = models.URLField(
        validators=[validate_youtube_url],
        help_text='Any YouTube link, e.g. https://www.youtube.com/watch?v=0VFm4-kL0gc',
    )
    thumbnail = models.ImageField(
        upload_to='testimonials/',
        width_field='thumb_width',
        height_field='thumb_height',
        help_text='Portrait 2:3 image, about 600 x 900 px (WebP or JPG).',
    )
    thumb_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    thumb_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    avatar = models.ImageField(
        upload_to='testimonials/avatars/',
        blank=True,
        help_text='Optional small square photo, about 80 x 80 px.',
    )

    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        indexes = [models.Index(fields=['is_active', 'order'])]

    def __str__(self):
        return f'{self.name} ({self.role})'


class FaqQuerySet(models.QuerySet):
    def active(self):
        """Every active question, whichever page it belongs to (used by the FAQ page)."""
        return self.filter(is_active=True)

    def for_page(self, page):
        """
        Active FAQs for one page, in display order.
        Pass Faq.Page.HOME etc. An unknown page raises an error straight away
        instead of silently showing nothing.
        """
        if page not in Faq.Page.values:
            raise ValueError(
                f'Unknown FAQ page "{page}". Valid pages: {", ".join(Faq.Page.values)}'
            )
        return self.filter(is_active=True, page=page)


class Faq(models.Model):
    class Page(models.TextChoices):
        # This list is what the "Page" dropdown in the admin shows.
        HOME = 'home', 'Home page'
        SERVICES = 'services', 'Services page'
        FAQ = 'faq', 'FAQ page'
        # To add a page: add a line here, then run makemigrations and migrate.

    page = models.CharField(
        max_length=30,
        choices=Page.choices,
        help_text='The page where this question appears. The FAQ page also lists the questions of every other page.',
    )
    question = models.CharField(max_length=255)
    answer = models.TextField(help_text='Plain text. Line breaks are kept.')
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    objects = FaqQuerySet.as_manager()

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
        indexes = [models.Index(fields=['page', 'is_active', 'order'])]

    def __str__(self):
        return self.question


def make_unique_slug(model, text, pk=None, fallback='item'):
    """A slug from the text that no other row of this model already uses."""
    base = slugify(text) or fallback
    slug, n = base, 2
    while model.objects.filter(slug=slug).exclude(pk=pk).exists():
        slug = f'{base}-{n}'
        n += 1
    return slug


class Language(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True, blank=True, help_text='Filled in automatically when left empty.')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_unique_slug(Language, self.name, self.pk, 'language')
        super().save(*args, **kwargs)


class Specialty(models.Model):
    name = models.CharField(max_length=80, unique=True, help_text='For example "Children\'s Fables".')
    slug = models.SlugField(unique=True, blank=True, help_text='Filled in automatically when left empty.')
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'specialties'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_unique_slug(Specialty, self.name, self.pk, 'specialty')
        super().save(*args, **kwargs)


class AuthorQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def with_book_count(self):
        # distinct=True: the filters below can join other tables and repeat rows
        return self.annotate(
            book_count=models.Count('books', filter=models.Q(books__is_active=True), distinct=True)
        )

    def filtered(self, *, q='', role='', language='', specialty=''):
        qs = self
        if q:
            qs = qs.filter(
                models.Q(name__icontains=q)
                | models.Q(role__icontains=q)
                | models.Q(bio__icontains=q)
                | models.Q(specialties__name__icontains=q)
            ).distinct()
        if role:
            qs = qs.filter(role__iexact=role)      # "illustrator" and "Illustrator" count as the same role
        if language:
            qs = qs.filter(languages__slug=language)
        if specialty:
            qs = qs.filter(specialties__slug=specialty)
        return qs

    def ordered(self, sort):
        """Needs with_book_count() first for the default (most popular) order."""
        if sort == 'newest':
            return self.order_by('-created_at', 'name')
        if sort == 'name':
            return self.order_by('name')
        return self.order_by('-book_count', 'name')


class Author(models.Model):
    class Sort(models.TextChoices):
        POPULAR = 'popular', 'Most Popular'
        NEWEST = 'newest', 'Newest'
        NAME = 'name', 'A to Z'

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(
        max_length=140, unique=True, null=True, blank=True,
        help_text='Used in the author page address. Filled in automatically when left empty.',
    )
    role = models.CharField(
        max_length=80, blank=True,
        help_text='Shown under the name and listed in the Role filter on the Authors page, e.g. "Illustrator".',
    )
    bio = models.TextField(blank=True, help_text='Short introduction (used on the book page). The author page uses Biography below.')
    photo = models.ImageField(
        upload_to='authors/',
        blank=True,
        width_field='photo_width',
        height_field='photo_height',
        help_text='Portrait photo, about 600 x 700 px (WebP or JPG).',
    )
    photo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    photo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    is_verified = models.BooleanField(default=False, help_text='Shows the blue tick next to the name.')

    # ----- Author page -----
    eyebrow = models.CharField(max_length=60, blank=True, help_text='Small blue text above the name, e.g. "Featured Author".')
    eyebrow_note = models.CharField(max_length=60, blank=True, help_text='Grey text beside it, e.g. "Malayalam Literature".')
    headline = models.CharField(max_length=200, blank=True, help_text='One line under the name.')
    quote = models.TextField(blank=True, help_text='Press quote shown in the highlighted box. Leave empty to hide the box.')
    quote_source = models.CharField(max_length=120, blank=True, help_text='e.g. "The South Asian Literary Review".')
    quote_note = models.CharField(max_length=160, blank=True, help_text='Grey text after the source, e.g. "Critical acclaim for Aarachaar".')
    biography = models.TextField(blank=True, help_text='Full biography. Leave a blank line between paragraphs. Falls back to the short bio.')
    synopsis = models.TextField(blank=True, help_text='Short English summary shown in the "Biographical synopsis" box.')
    translations_badge = models.CharField(max_length=60, blank=True, help_text='e.g. "12+ Global Languages".')
    translations_percent = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='How full the orange bar is, 0 to 100. Leave 0 to hide the bar.',
    )
    translations_note = models.TextField(blank=True, help_text='e.g. "Works translated into English, German, French...".')
    awards_summary = models.TextField(blank=True, help_text='Short text beside the "Major Honors" heading.')

    languages = models.ManyToManyField(Language, related_name='authors', blank=True)
    specialties = models.ManyToManyField(Specialty, related_name='authors', blank=True)

    is_active = models.BooleanField(default=True, help_text='Untick to hide this author from the Authors page.')
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    objects = AuthorQuerySet.as_manager()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        # Authors saved before slugs existed have none yet: link nowhere instead of failing
        if not self.slug:
            return '#'
        return reverse('childapp:author_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_unique_slug(Author, self.name, self.pk, 'author')
        super().save(*args, **kwargs)


class AuthorHighlight(models.Model):
    """The small info boxes in the author card, e.g. "Kerala Sahitya Honor - Nominee 2024"."""

    class Icon(models.TextChoices):
        AWARD = 'award', 'Award'
        BOOK = 'book', 'Book'
        EXHIBITION = 'exhibition', 'Exhibition'

    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='highlights')
    title = models.CharField(max_length=80)
    subtitle = models.CharField(max_length=120, blank=True)
    icon = models.CharField(max_length=20, choices=Icon.choices, default=Icon.AWARD)
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.author}: {self.title}'


class AuthorAward(models.Model):
    """One card in the "Major Honors & Literary Distinctions" section of the author page."""

    class Icon(models.TextChoices):
        MEDAL = 'medal', 'Medal'
        TROPHY = 'trophy', 'Trophy'
        STAR = 'star', 'Star'
        BOOK = 'book', 'Book'
        GLOBE = 'globe', 'Globe'

    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='awards')
    title = models.CharField(max_length=120, help_text='e.g. "Kendra Sahitya Akademi".')
    description = models.CharField(max_length=160, blank=True, help_text="e.g. \"National Award for 'Aarachaar'\".")
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    icon = models.CharField(max_length=20, choices=Icon.choices, default=Icon.MEDAL)
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.author}: {self.title}'


class BookCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, help_text='Used in the filter, e.g. "adventures".')
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'book category'
        verbose_name_plural = 'book categories'

    def __str__(self):
        return self.name


class BookQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def search(self, term):
        """Title or author name contains the text."""
        return self.filter(models.Q(title__icontains=term) | models.Q(author__name__icontains=term))

    def filtered(self, *, categories=(), ages=(), price_min=None, price_max=None):
        qs = self
        if categories:
            # A book can be in several categories, so the join can repeat rows
            qs = qs.filter(categories__slug__in=categories).distinct()
        if ages:
            qs = qs.filter(age_group__in=ages)
        if price_min is not None:
            qs = qs.filter(price__gte=price_min)
        if price_max is not None:
            qs = qs.filter(price__lte=price_max)
        return qs


class Book(models.Model):
    class AgeGroup(models.TextChoices):
        # The values match the age chips in the filter panel.
        AGE_0_3 = '0-3', 'Ages 0\u20133'
        AGE_3_5 = '3-5', 'Ages 3\u20135'
        AGE_5_9 = '5-9', 'Ages 5\u20139'
        AGE_9_12 = '9-12', 'Ages 9\u201312'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, help_text='Used in the book page address.')
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name='books')
    categories = models.ManyToManyField(BookCategory, related_name='books', blank=True)
    age_group = models.CharField(max_length=10, choices=AgeGroup.choices)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=Decimal('5.0'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('5'))],
        help_text='0 to 5 with one decimal, for example 4.9.',
    )
    rating_count = models.PositiveIntegerField(default=0, help_text='Number of ratings, for example 348.')
    review_count = models.PositiveIntegerField(default=0, help_text='Number of written reviews, for example 86.')

    cover = models.ImageField(
        upload_to='books/covers/',
        width_field='cover_width',
        height_field='cover_height',
        help_text='Cover image, about 800 px wide (WebP or JPG). The book page shows it in full.',
    )
    cover_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    cover_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    # ----- Book page -----
    eyebrow = models.CharField(
        max_length=60, blank=True,
        help_text='Small blue text above the title, e.g. "Featured Anthology".',
    )
    eyebrow_note = models.CharField(
        max_length=60, blank=True,
        help_text='Grey text beside it, e.g. "Malayalam Literature".',
    )
    isbn = models.CharField(max_length=20, blank=True)
    binding = models.CharField(
        max_length=80, blank=True,
        help_text='e.g. "Normal (Paperback) / Deluxe Hardcover".',
    )
    published_on = models.DateField(null=True, blank=True)
    publisher = models.CharField(max_length=120, blank=True)
    edition = models.CharField(max_length=30, blank=True)
    pages = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=40, blank=True)
    summary = models.TextField(blank=True, help_text='Shown in the "Book Summary & Overview" section.')
    summary_image = models.ImageField(
        upload_to='books/summary/', blank=True,
        help_text='Optional wide background image for the summary section.',
    )
    buy_url = models.URLField(blank=True, help_text='Where the Buy Now buttons go. Leave empty to hide them.')

    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first; newest first when equal.')
    is_active = models.BooleanField(default=True)
    featured_home = models.BooleanField(
        default=False,
        help_text='Show this cover in the "Our Collections" picture on the home page. '
                  'If no book is ticked, the newest books are used.',
    )
    is_comic = models.BooleanField(
        default=False,
        help_text='Tick to also list this book on the Comics page (comics and graphic novels).',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # -------------------------
    # SEO Settings
    # -------------------------

    meta_title = models.CharField(
        max_length=60,
        blank=True,
        help_text="SEO title (50-60 characters)"
    )

    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="SEO description (140-160 characters)"
    )

    primary_keyword = models.CharField(
        max_length=100,
        blank=True,
        help_text="Main SEO keyword"
    )

    secondary_keywords = models.TextField(
        blank=True,
        help_text="Related keywords separated by commas"
    )

    canonical_url = models.URLField(
        blank=True,
        help_text="Leave empty to use the default URL"
    )

    robots = models.CharField(
        max_length=50,
        default="index, follow"
    )

    og_title = models.CharField(
        max_length=100,
        blank=True
    )

    og_description = models.TextField(
        blank=True
    )

    og_image = models.ImageField(
        upload_to="seo/books/",
        blank=True
    )

    schema_json = models.JSONField(
        blank=True,
        null=True,
        help_text="Custom JSON-LD schema"
    )

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ['order', '-created_at']
        indexes = [models.Index(fields=['is_active', 'order'])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('childapp:book_detail', kwargs={'slug': self.slug})

    @property
    def stars(self):
        """Five-star string for the cards, rounded to the nearest whole star."""
        filled = max(0, min(5, int(float(self.rating) + 0.5)))
        return '\u2605' * filled + '\u2606' * (5 - filled)

    @property
    def rating_percent(self):
        """How much of the star row to fill on the book page (4.9 -> 98)."""
        return round(max(0.0, min(5.0, float(self.rating))) / 5 * 100)


class BlogCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, blank=True, help_text='Filled in automatically when left empty.')
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'blog category'
        verbose_name_plural = 'blog categories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_unique_slug(BlogCategory, self.name, self.pk, 'category')
        super().save(*args, **kwargs)


class BlogAuthor(models.Model):
    """Someone who writes blog articles (for example the SEO team). Not a book author."""
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120, blank=True, help_text='e.g. "SEO Specialist".')
    photo = models.ImageField(
        upload_to='blog/authors/',
        blank=True,
        help_text='Optional square photo. Without one, the first letter of the name is shown.',
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.designation})' if self.designation else self.name


class BlogPostQuerySet(models.QuerySet):
    def published(self):
        """Published articles whose date has arrived (a future date schedules an article)."""
        return self.filter(is_published=True, published_on__lte=timezone.localdate())


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=220, unique=True, blank=True,
        help_text='Used in the article address. Filled in automatically when left empty.',
    )
    category = models.ForeignKey(
        BlogCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts',
    )
    author = models.ForeignKey(
        BlogAuthor, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts',
        help_text='Shown with photo (or first letter), name and designation. Use the + to add a new person.',
    )
    cover = models.ImageField(
        upload_to='blog/',
        width_field='cover_width',
        height_field='cover_height',
        help_text='Wide image, about 1200 x 800 px (WebP or JPG).',
    )
    cover_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    cover_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    excerpt = models.TextField(
        blank=True,
        help_text='Short text for the article cards (about 25 words). Leave empty to use the start of the article.',
    )
    content = HTMLField()

    published_on = models.DateField(default=timezone.localdate)
    is_published = models.BooleanField(default=True, help_text='Untick to keep it as a draft.')
    created_at = models.DateTimeField(auto_now_add=True)

    # -------------------------
    # SEO Settings
    # -------------------------

    meta_title = models.CharField(max_length=60, blank=True, help_text="SEO title (50-60 characters)")

    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="SEO description (140-160 characters)"
    )

    primary_keyword = models.CharField(
        max_length=100,
        blank=True,
        help_text="Main SEO keyword"
    )

    secondary_keywords = models.TextField(
        blank=True,
        help_text="Related keywords separated by commas"
    )

    canonical_url = models.URLField(
        blank=True,
        help_text="Leave empty to use the default URL"
    )

    robots = models.CharField(
        max_length=50,
        default="index, follow"
    )

    og_title = models.CharField(
        max_length=100,
        blank=True
    )

    og_description = models.TextField(
        blank=True
    )

    og_image = models.ImageField(
        upload_to="seo/blog/",
        blank=True
    )

    schema_json = models.JSONField(
        blank=True,
        null=True,
        help_text="Custom JSON-LD schema"
    )

    objects = BlogPostQuerySet.as_manager()

    class Meta:
        ordering = ['-published_on', '-id']
        indexes = [models.Index(fields=['is_published', '-published_on'])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_unique_slug(BlogPost, self.title, self.pk, 'article')
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('childapp:blog_detail', kwargs={'slug': self.slug})

    @property
    def card_excerpt(self):
        if self.excerpt:
            return self.excerpt
        text = html_lib.unescape(strip_tags(self.content))
        return Truncator(' '.join(text.split())).words(28, truncate='\u2026')

    @property
    def read_minutes(self):
        words = len(html_lib.unescape(strip_tags(self.content)).split())
        return max(1, round(words / 200))


class ContactInfo(models.Model):
    """Single-row details shown on the Contact page (only one row is allowed)."""
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True, help_text='Line breaks are kept.')
    hours = models.CharField(max_length=120, blank=True, help_text='e.g. "Mon - Fri, 9:00 AM - 6:00 PM".')
    map_embed_url = models.URLField(
        blank=True, max_length=600,
        help_text='Optional map. In Google Maps choose Share, then Embed a map, and paste only the address inside src="...".',
    )

    class Meta:
        verbose_name = 'Contact page details'
        verbose_name_plural = 'Contact page details'

    def __str__(self):
        return 'Contact page details'

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce a single row
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_handled = models.BooleanField(default=False, help_text='Tick when you have replied.')
    email_sent = models.BooleanField(default=False, editable=False)
    email_error = models.CharField(max_length=255, blank=True, editable=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.created_at:%d %b %Y})'


class AwardStat(models.Model):
    """One of the figures under the heading on the Awards page, e.g. "28+ National & Global Medals"."""

    class Color(models.TextChoices):
        BLUE = 'blue', 'Blue'
        ORANGE = 'orange', 'Orange'
        PURPLE = 'purple', 'Purple'
        DARK = 'dark', 'Dark'

    value = models.CharField(max_length=20, help_text='The big text, e.g. "28+", "100%" or "5-Star".')
    label = models.CharField(max_length=80, help_text='The small text under it, e.g. "National & Global Medals".')
    color = models.CharField(max_length=10, choices=Color.choices, default=Color.BLUE)
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'award figure'

    def __str__(self):
        return f'{self.value} {self.label}'


class AwardEmblem(models.Model):
    """One emblem card on the Awards page ("The Emblem Our Books Proudly Wears")."""

    class Color(models.TextChoices):
        GOLD = 'gold', 'Gold (orange text)'
        AMBER = 'amber', 'Amber (gold text)'
        PURPLE = 'purple', 'Purple'
        SLATE = 'slate', 'Slate grey'
        TEAL = 'teal', 'Teal (green text)'

    title = models.CharField(max_length=100, help_text='e.g. "Book Excellence Award".')
    subtitle = models.CharField(max_length=100, blank=True, help_text='The coloured line, e.g. "First Place Winner".')
    description = models.TextField(blank=True, help_text='Short text under the title.')
    image = models.ImageField(
        upload_to='awards/emblems/',
        blank=True,
        width_field='image_width',
        height_field='image_height',
        help_text='The round badge, about 300 x 300 px (PNG or WebP with a transparent background).',
    )
    image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    color = models.CharField(
        max_length=10, choices=Color.choices, default=Color.GOLD,
        help_text='Colour of the top edge and the subtitle.',
    )
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'award emblem'

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    """A written review: shown on the Testimonials page (and later on the home page)."""
    name = models.CharField(max_length=120)
    photo = models.ImageField(
        upload_to='testimonials/people/', blank=True,
        help_text='Optional small square photo. Without one, the first letter of the name is shown.',
    )
    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='1 to 5 stars.',
    )
    text = models.TextField(help_text='The review.')
    book_image = models.ImageField(
        upload_to='testimonials/books/', blank=True,
        width_field='book_image_width', height_field='book_image_height',
        help_text='Optional book picture shown on the left of the card (a mockup works well), about 400 px wide.',
    )
    book_image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    book_image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first; newest first when equal.')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['order', '-created_at']
        indexes = [models.Index(fields=['is_active', 'order'])]

    def __str__(self):
        return f'{self.name} ({self.rating}/5)'

    @property
    def rating_percent(self):
        """Fill for the star row: 5 stars = 100, 4 stars = 80 ..."""
        return max(0, min(5, self.rating)) * 20


class HeroImage(models.Model):
    """A picture in the scrolling columns of the home page hero. Separate from the books."""
    image = models.ImageField(
        upload_to='hero/',
        help_text='Square picture, about 600 x 600 px (WebP or JPG). Other shapes are cropped to a square.',
    )
    title = models.CharField(max_length=120, blank=True, help_text='Optional name, only to recognise it in the list.')
    order = models.PositiveSmallIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'hero image'

    def __str__(self):
        return self.title or f'Hero image {self.pk}'



class SEOData(models.Model):

    PAGE_TYPES = (
        ('home', 'Home'),
        ('about', 'About'),
        ('services', 'Services'),
        ('books', 'Books'),
        ('authors', 'Authors'),
        ('faq', 'FAQ'),
        ('blog', 'Blog'),
        ('contact', 'Contact'),
        ('awards', 'Awards'),
        ('testimonials', 'Testimonials'),
        ('comics', 'Comics'),
    )

    page = models.CharField(
        max_length=50,
        choices=PAGE_TYPES,
        unique=True
    )

    meta_title = models.CharField(
        max_length=60,
        help_text="Recommended 50-60 characters"
    )

    meta_description = models.CharField(
        max_length=160,
        help_text="Recommended 140-160 characters"
    )

    primary_keyword = models.CharField(
        max_length=100,
        blank=True
    )

    secondary_keywords = models.TextField(
        blank=True
    )

    canonical_url = models.URLField(
        blank=True
    )

    robots = models.CharField(
        max_length=50,
        default="index, follow"
    )

    og_title = models.CharField(
        max_length=100,
        blank=True
    )

    og_description = models.TextField(
        blank=True
    )

    og_image = models.ImageField(
        upload_to="seo/",
        blank=True
    )

    schema_json = models.JSONField(
        blank=True,
        null=True,
        help_text="Add custom JSON-LD schema"
    )


    def __str__(self):
        return self.page
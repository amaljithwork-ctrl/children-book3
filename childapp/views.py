from django.shortcuts import render

from .models import SEOData

from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.utils.cache import patch_vary_headers

from .models import Author, AuthorHighlight, Language, Specialty

from .models import Author, AuthorAward, Book, BookCategory, HeroImage

from .models import AboutShowcase, Award, TeamMember, VideoTestimonial, Faq
from .models import AwardStat, AwardEmblem, Testimonial

from .models import BlogPost

import logging

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import ContactForm
from .models import ContactInfo


def get_seo(page):
    return SEOData.objects.filter(page=page).first()


# Create your views here.
def _cycle_to(items, minimum):
    """
    Repeat a short list until it has at least `minimum` items, so a scrolling
    column or row is still full when you only have a few books or reviews.
    """
    items = list(items)
    if not items:
        return []
    result = list(items)
    while len(result) < minimum:
        result.extend(items)
    return result


def home(request):
    # ----- Hero pictures: added under "Hero images" in the admin (separate from the books) -----
    hero_images = list(HeroImage.objects.filter(is_active=True)[:16])
    hero_left = _cycle_to(hero_images[0::2] or hero_images, 6)    # every other picture goes to each column
    hero_right = _cycle_to(hero_images[1::2] or hero_images, 6)
    hero_mobile = _cycle_to(hero_images, 4)

    # ----- "Our Collections" picture: books ticked "Show on home page", or the newest books -----
    covers = Book.objects.active()
    featured = list(covers.filter(featured_home=True)[:12])
    if not featured:
        featured = list(covers.order_by('-created_at', '-id')[:12])
    fan_books = _cycle_to(featured, 3)[:3]                        # exactly three; the first is the centre one

    # ----- Testimonial marquee: two rows, at least four cards each -----
    reviews = list(Testimonial.objects.filter(is_active=True)[:12])
    marquee_top = _cycle_to(reviews[0::2] or reviews, 4)
    marquee_bottom = _cycle_to(reviews[1::2] or reviews, 4)

    # ----- Blog: the newest article is the big card, the next three are small -----
    latest_posts = list(BlogPost.objects.published().select_related('author', 'category')[:4])

    context = {
        'hero_left': hero_left,
        'hero_right': hero_right,
        'hero_mobile': hero_mobile,
        'fan_books': fan_books,
        'marquee_top': marquee_top,
        'marquee_bottom': marquee_bottom,
        'latest_books': Book.objects.active().select_related('author').order_by('-created_at', '-id')[:8],
        'blog_featured': latest_posts[0] if latest_posts else None,
        'blog_posts': latest_posts[1:],
        'faqs': Faq.objects.for_page(Faq.Page.HOME),
        'seo': get_seo('home'),
    }
    return render(request, 'home.html', context)



def about(request):
    context = {
        'team': TeamMember.objects.filter(is_active=True),   # ordered by Meta
        'awards': Award.objects.filter(is_active=True),
        'showcase': AboutShowcase.objects.first(),           # None until set up in admin
        'testimonials': VideoTestimonial.objects.filter(is_active=True),
        'seo': get_seo('about'),
    }
    return render(request, 'about.html', context)


def services(request):
    context = {
        'faqs': Faq.objects.for_page(Faq.Page.SERVICES),
        'seo': get_seo('services'),
    }
    return render(request, 'services.html', context)


def _to_decimal(value):
    """A non-negative Decimal, or None when the value is empty or not a number."""
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return number if number.is_finite() and number >= 0 else None


BOOKS_PER_PAGE = 9      # three rows of three, as in the design

def books(request):
    params = request.GET

    # Read and clean what the filter form sent (?category=...&age=...&author=...&price_min=...)
    selected_categories = [c for c in params.getlist('category') if c and c != 'all']
    selected_ages = [a for a in params.getlist('age') if a in Book.AgeGroup.values]
    q = params.get('q', '').strip()                 # from the search box in the hero
    author = params.get('author', '').strip()
    price_min = params.get('price_min', '').strip()
    price_max = params.get('price_max', '').strip()

    queryset = (
        Book.objects.active()
        .select_related('author')                    # author name for every card in one query
        .filtered(
            categories=selected_categories,
            ages=selected_ages,
            price_min=_to_decimal(price_min),
            price_max=_to_decimal(price_max),
        )
    )
    for term in (q, author):
        if term:
            queryset = queryset.search(term)

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(queryset, BOOKS_PER_PAGE).get_page(params.get('page'))

    # Match the home view's featured collection logic for a featured strip/banner on /books/
    featured_qs = Book.objects.active().select_related('author')
    featured_books = list(featured_qs.filter(featured_home=True)[:12])
    if not featured_books:
        featured_books = list(featured_qs.order_by('-created_at', '-id')[:12])
    fan_books = _cycle_to(featured_books, 3)[:3]

    # The current filters without "page", so the Previous / Next links keep them
    query = params.copy()
    query.pop('page', None)

    context = {
        'page_obj': page_obj,
        'featured_books': featured_books,
        'fan_books': fan_books,
        'categories': BookCategory.objects.all(),
        'authors': Author.objects.values_list('name', flat=True),
        'age_choices': Book.AgeGroup.choices,
        'selected_categories': selected_categories,
        'selected_ages': selected_ages,
        'q': q,
        'author': author,
        'price_min': price_min,
        'price_max': price_max,
        'querystring': query.urlencode(),
        'seo': get_seo('books'),
    }
    # The page script asks for just the results; a normal visit gets the full page
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    response = render(request, 'partials/book_results.html' if is_ajax else 'books.html', context)
    patch_vary_headers(response, ['X-Requested-With'])   # so the browser never mixes up the two versions
    return response


def book_detail(request, slug):
    book = get_object_or_404(
        Book.objects.active()
        .select_related('author')
        .prefetch_related('categories', 'author__highlights'),   # no extra query per row in the template
        slug=slug,
    )
    return render(request, 'book_detail.html', {'book': book})


def authors(request):
    return render(request, 'authors.html')





AUTHORS_PER_PAGE = 16       # three rows of four

def authors(request):
    params = request.GET

    # Options come from the database, so what the page offers can always be matched
    languages = list(Language.objects.filter(authors__is_active=True).distinct())
    specialties = list(Specialty.objects.filter(authors__is_active=True).distinct())

    # Roles are whatever you typed on the authors. "Illustrator" and "illustrator" are listed once.
    roles_found = {}
    for text in Author.objects.active().exclude(role='').order_by('role').values_list('role', flat=True).distinct():
        roles_found.setdefault(text.strip().lower(), text.strip())
    roles = sorted(roles_found.values(), key=str.lower)

    # Read and clean what the filter bar sent (?q=...&role=...&language=...&sort=...&specialty=...)
    q = params.get('q', '').strip()
    role = roles_found.get(params.get('role', '').strip().lower(), '')
    language = params.get('language', '')
    specialty = params.get('specialty', '')
    sort = params.get('sort', Author.Sort.POPULAR.value)

    if sort not in Author.Sort.values:
        sort = Author.Sort.POPULAR.value
    if language not in {item.slug for item in languages}:
        language = ''
    if specialty not in {item.slug for item in specialties}:
        specialty = ''

    queryset = (
        Author.objects.active()
        .with_book_count()                       # used by "Most Popular"
        .filtered(q=q, role=role, language=language, specialty=specialty)
        .ordered(sort)
    )

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(queryset, AUTHORS_PER_PAGE).get_page(params.get('page'))

    # The current filters without "page", so the Previous / Next links keep them
    query = params.copy()
    query.pop('page', None)

    context = {
        'page_obj': page_obj,
        'roles': roles,
        'languages': languages,
        'specialties': specialties,
        'sort_choices': Author.Sort.choices,
        'q': q,
        'role': role,
        'language': language,
        'specialty': specialty,
        'sort': sort,
        'querystring': query.urlencode(),
        'stats': {
            'creators': Author.objects.active().count(),
            'awards': AuthorAward.objects.filter(author__is_active=True).count(),
            'languages': len(languages),
        },
    }

    # The page script asks for just the results; a normal visit gets the full page
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    response = render(request, 'partials/author_results.html' if is_ajax else 'authors.html', context)
    patch_vary_headers(response, ['X-Requested-With'])   # so the browser never mixes up the two versions
    return response


def author_detail(request, slug):
    author = get_object_or_404(
        Author.objects.active().prefetch_related('awards'),     # the award cards in one query
        slug=slug,
    )
    return render(request, 'author_detail.html', {'author': author})


def faq(request):
    # Every active question, from every page, in the order you set in the admin.
    # A question typed on two pages (for example Home and Services) is only listed once.
    seen = set()
    faqs = []
    for item in Faq.objects.active():
        key = item.question.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        faqs.append(item)

    return render(request, 'faq.html', {'faqs': faqs, 'seo': get_seo('faq'),})


BLOG_POSTS_PER_PAGE = 9      # three rows of three under the featured article


def blog(request):
    posts = BlogPost.objects.published().select_related('author', 'category')

    # The newest article is the big one at the top; the rest are paginated below it
    featured = posts.first()
    rest = posts.exclude(pk=featured.pk) if featured else posts.none()

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(rest, BLOG_POSTS_PER_PAGE).get_page(request.GET.get('page'))

    context = {
        'has_posts': featured is not None,
        'featured': featured if page_obj.number == 1 else None,   # only on the first page
        'page_obj': page_obj,
        'seo': get_seo('blog'),
    }
    return render(request, 'blog.html', context)


def blog_detail(request, slug):
    # Staff can open drafts and scheduled articles to preview them; everyone else gets a 404
    visible = BlogPost.objects.all() if request.user.is_staff else BlogPost.objects.published()
    post = get_object_or_404(visible.select_related('author', 'category'), slug=slug)

    latest_posts = (
        BlogPost.objects.published()
        .select_related('author', 'category')
        .exclude(pk=post.pk)[:3]
    )
    return render(request, 'blog_detail.html', {'post': post, 'latest_posts': latest_posts})



logger = logging.getLogger(__name__)

MESSAGES_PER_HOUR = 5       # per visitor, to stop someone flooding the form (and your free email quota)


def _client_key(request):
    return 'contact-throttle:' + request.META.get('REMOTE_ADDR', 'unknown')


def _over_limit(request):
    return cache.get(_client_key(request), 0) >= MESSAGES_PER_HOUR


def _count_message(request):
    key = _client_key(request)
    try:
        cache.incr(key)
    except ValueError:                       # first message in this hour
        cache.set(key, 1, 3600)


def _send_notification(message):
    """Email the new message to you through Resend. The message is already saved, so a failure loses nothing."""
    recipient = getattr(settings, 'CONTACT_NOTIFY_EMAIL', '')
    if not recipient:
        message.email_error = 'CONTACT_NOTIFY_EMAIL is not set in settings.'
        message.save(update_fields=['email_error'])
        return

    body = (
        'New message from the website contact form\n\n'
        f'Name:     {message.name}\n'
        f'Email:    {message.email}\n'
        f'Phone:    {message.phone or "-"}\n'
        f'Received: {message.created_at:%d %b %Y, %H:%M}\n\n'
        f'{message.message}\n'
    )
    email = EmailMessage(
        subject=f'New contact message from {message.name}',
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
        reply_to=[message.email],            # pressing Reply answers the visitor
    )
    try:
        email.send(fail_silently=False)
    except Exception as exc:                 # the form still succeeds; the reason is kept in the admin
        logger.exception('Contact email could not be sent')
        message.email_error = str(exc)[:255]
        message.save(update_fields=['email_error'])
    else:
        message.email_sent = True
        message.save(update_fields=['email_sent'])


def _contact_done(request, is_ajax):
    text = 'Thank you! Your message has been sent. We will get back to you soon.'
    if is_ajax:
        return JsonResponse({'ok': True, 'message': text})
    return redirect(reverse('childapp:contact') + '?sent=1#contact-form')


def contact(request):
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    form = ContactForm()
    limit_error = ''

    if request.method == 'POST':
        # The hidden field is filled in: it is a bot. Say thanks and save nothing.
        if request.POST.get('website'):
            return _contact_done(request, is_ajax)

        if _over_limit(request):
            limit_error = 'You have sent several messages already. Please try again a little later.'
            if is_ajax:
                return JsonResponse({'ok': False, 'error': limit_error}, status=429)
            form = ContactForm(request.POST)
        else:
            form = ContactForm(request.POST)
            if form.is_valid():
                message = form.save()
                _count_message(request)
                _send_notification(message)
                return _contact_done(request, is_ajax)
            if is_ajax:
                return JsonResponse({'ok': False, 'errors': form.errors.get_json_data()}, status=400)

    context = {
        'form': form,
        'info': ContactInfo.objects.first(),         # None until it is filled in the admin
        'sent': request.GET.get('sent') == '1',
        'limit_error': limit_error,
        'seo': get_seo('contact'),
    }
    return render(request, 'contact.html', context)


# views.py (import AwardStat and AwardEmblem from .models)
def awards(request):
    context = {
        'stats': AwardStat.objects.filter(is_active=True),
        'emblems': AwardEmblem.objects.filter(is_active=True),
        'seo': get_seo('awards'),
    }
    return render(request, 'awards.html', context)


# views.py (import Testimonial from .models; Paginator is already imported)
TESTIMONIALS_PER_PAGE = 12

def testimonials(request):
    queryset = Testimonial.objects.filter(is_active=True)
    page_obj = Paginator(queryset, TESTIMONIALS_PER_PAGE).get_page(request.GET.get('page'))
    return render(request, 'testimonials.html', {'page_obj': page_obj, 'seo': get_seo('testimonials'),})



# Add this to views.py (Paginator, render and Book are already imported there)
COMICS_PER_PAGE = 12        # three rows of four


def comics(request):
    q = request.GET.get('q', '').strip()                         # from the search box in the hero

    # Only books ticked "Comic" in the admin
    comics_qs = Book.objects.active().filter(is_comic=True).select_related('author')
    if q:
        comics_qs = comics_qs.search(q)                           # title or author name

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(comics_qs, COMICS_PER_PAGE).get_page(request.GET.get('page'))

    # The current search without "page", so the Previous / Next links keep it
    query = request.GET.copy()
    query.pop('page', None)

    # Three covers for the fanned picture in the hero (the first is the centre one)
    covers = list(Book.objects.active().filter(is_comic=True)[:3])
    fan_books = [covers[i % len(covers)] for i in range(3)] if covers else []

    context = {
        'page_obj': page_obj,
        'q': q,
        'querystring': query.urlencode(),
        'fan_books': fan_books,
        'seo': get_seo('comics'),
    }
    return render(request, 'comics.html', context)



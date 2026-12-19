from django.urls import path
from . import views

app_name = 'childapp'

urlpatterns = [
    path('', views.home, name='home'),
    path('about', views.about, name='about'),
    path('services/', views.services, name='services'),

    path('books/', views.books, name='books'),
    path('books/<slug:slug>/', views.book_detail, name='book_detail'),

    path('authors/', views.authors, name='authors'),
    path('authors/<slug:slug>/', views.author_detail, name='author_detail'),

    path('faq/', views.faq, name='faq'),

    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),

    path('contact/', views.contact, name='contact'),

    path('awards/', views.awards, name='awards'),

    path('testimonials/', views.testimonials, name='testimonials'),
    path('comics/', views.comics, name='comics'),
]
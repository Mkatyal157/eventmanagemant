# users/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # auth
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),

    # info pages
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    
    
]

from django.urls import path

from . import views

app_name = "portfolio"

urlpatterns = [
    path("", views.home, name="home"),
    path("people/", views.directory, name="directory"),
    path("me/", views.my_portfolio, name="mine"),
    path("u/<slug:slug>/", views.profile_page, name="profile"),
    path("u/<slug:slug>/contact/", views.contact, name="contact"),
]

from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("wiki/<str:entry>", views.render_entry, name="title"),
    path("create/", views.create_entry, name="create_entry"),
    path("wiki/", views.random_entry, name="random_entry"),
    path("search/", views.search_entry, name="search_entry"),
    path("edit/<str:entry>", views.edit_entry, name="edit_entry")
]

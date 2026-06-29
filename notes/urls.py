from django.urls import path
from . import views

urlpatterns = [
    path('',             views.dashboard,    name='dashboard'),
    path('create/',      views.create_note,  name='create_note'),
    path('<int:pk>/',    views.view_note,    name='view_note'),
    path('<int:pk>/edit/',   views.edit_note,   name='edit_note'),
    path('<int:pk>/delete/', views.delete_note, name='delete_note'),
    path('generate/',    views.generate_note, name='generate_note'),
]
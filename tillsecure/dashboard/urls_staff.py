from django.urls import path
from . import views_staff

urlpatterns = [
    path('staff/', views_staff.staff_list_view, name='staff_list'),
    path('staff/create/', views_staff.staff_create_view, name='staff_create'),
    path("staff/<int:member_id>/delete/", views_staff.staff_delete_view, name="staff_delete"),

]

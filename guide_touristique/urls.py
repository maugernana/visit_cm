from django.urls import path
from . import views

app_name = 'guide_touristique'

urlpatterns = [
    path('register_guide/', views.register_view, name='register'),
    path('login_guide/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('reservations-a-valider/', views.reservations_a_valider, name='reservations_a_valider'),
    path('reservations/<int:reservation_id>/valider/', views.valider_reservation, name='valider_reservation'),
    path('reservations/<int:reservation_id>/refuser/', views.refuser_reservation, name='refuser_reservation'),
    path('circuit/creer/', views.creer_circuit_view, name='creer_circuit'),
]
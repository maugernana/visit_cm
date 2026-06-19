from django.urls import path
from . import views

# L'app_name indispensable pour valider le namespace="core" du fichier racine
app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('connexion/', views.connexion, name='connexion'), 
    path('inscription/', views.inscription, name='register'),
    path('deconnexion/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('visite-virtuelle/', views.visite_virtuelle, name='visite_virtuelle'),   
    path('reservation/', views.reservation_view, name='reservation'),
    path('paiement/<int:reservation_id>/traiter/', views.traiter_paiement, name='traiter_paiement'),
    path('mes-reservations/', views.mes_reservations_view, name='mes_reservations'),
    path('planification-voyage/', views.planification_voyage, name='planification_voyage'),
    path('paiement/<int:reservation_id>/', views.paiement_view, name='paiement'),
    path('plats/', views.plats_view, name='plats'),
    
    # Dashboard d'administration et de modération
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/valider/<int:circuit_id>/', views.valider_circuit, name='valider_circuit'),
    
    # Gestion CRUD des utilisateurs
    path('administration/user/add/', views.ajouter_utilisateur, name='ajouter_utilisateur'),
    path('administration/user/edit/<int:user_id>/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('administration/user/delete/<int:user_id>/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
]
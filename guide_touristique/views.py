from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import GuideRegistrationForm, GuideLoginForm
from .models import Circuit
from core.models import Reservation, GuideProfile

# --- Authentification ---

def register_view(request):
    if request.method == 'POST':
        form = GuideRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Connecte l'utilisateur immédiatement après inscription
            return redirect('guide_touristique:dashboard')
    else:
        form = GuideRegistrationForm()
    return render(request, 'guide_touristique/register_guide.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = GuideLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)  # Initialise la session utilisateur
            return redirect('guide_touristique:dashboard') # Redirige plutôt vers le dashboard du guide
    else:
        form = GuideLoginForm()
    return render(request, 'guide_touristique/login_guide.html', {'form': form})


def logout_view(request):
    logout(request)  # Supprime les données de session
    return redirect('guide_touristique:login')


# --- Rôles et Autorisations ---

def est_guide(user):
    return user.is_authenticated and getattr(user, 'is_guide', False)


# --- Tableaux de bord (Dashboard) ---

@login_required
def dashboard_view(request):
    context = {}
    
    if getattr(request.user, 'is_guide', False):
        # Le guide voit ses propres circuits (validés ou en attente)
        context['mes_circuits'] = Circuit.objects.filter(cree_par=request.user)
    else:
        # Le touriste voit UNIQUEMENT les circuits validés par l'admin
        context['circuits_valides'] = Circuit.objects.filter(est_valide=True)
        
    # CORRECTION : Chemin du template corrigé pour éviter l'erreur TemplateDoesNotExist
    return render(request, 'guide_touristique/index.html', context)


# --- Gestion des Réservations ---

@login_required
@user_passes_test(est_guide)
def reservations_a_valider(request):
    profil, _ = GuideProfile.objects.get_or_create(user=request.user)
    reservations = Reservation.objects.filter(site_name__in=profil.sites_assignes, paye=True)
    return render(request, 'guide_touristique/reservations_a_valider.html', {
        'reservations': reservations, 
        'sites': profil.sites_assignes,
    })


@login_required
@user_passes_test(est_guide)
@require_POST
def valider_reservation(request, reservation_id):
    profil, _ = GuideProfile.objects.get_or_create(user=request.user)
    resa = get_object_or_404(Reservation, id=reservation_id, site_name__in=profil.sites_assignes)
    resa.statut = 'confirmee'
    resa.guide_validateur = request.user
    resa.date_validation = timezone.now()
    resa.save()
    messages.success(request, "Réservation confirmée.")
    return redirect('guide_touristique:reservations_a_valider')


@login_required
@user_passes_test(est_guide)
@require_POST
def refuser_reservation(request, reservation_id):
    profil, _ = GuideProfile.objects.get_or_create(user=request.user)
    resa = get_object_or_404(Reservation, id=reservation_id, site_name__in=profil.sites_assignes)
    resa.statut = 'refusee'
    resa.guide_validateur = request.user
    resa.date_validation = timezone.now()
    resa.save()
    messages.info(request, "Réservation refusée.")
    return redirect('guide_touristique:reservations_a_valider')


# --- Gestion des Circuits ---

@login_required
def creer_circuit_view(request):
    if request.method == 'POST':
        titre = request.POST.get('titre')
        lieu = request.POST.get('lieu')
        description = request.POST.get('description')
        duree = request.POST.get('duree')
        prix = request.POST.get('prix')
        image = request.FILES.get('image') # Géré correctement par Pillow maintenant !
        
        # Création du circuit
        Circuit.objects.create(
            titre=titre,
            lieu=lieu,
            description=description,
            duree=duree,
            prix=prix,
            image=image,
            cree_par=request.user
        )
        messages.success(request, "Circuit créé avec succès ! En attente de validation.")
        # CORRECTION : Ajout du namespace de l'application pour la redirection
        return redirect('guide_touristique:dashboard') 
        
    return render(request, 'guide_touristique/creer_circuit.html')
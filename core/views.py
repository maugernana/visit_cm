import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

# Importations de vos modèles et formulaires
# (Assurez-vous que l'import de User correspond bien à votre configuration AUTH_USER_MODEL)
from .models import User, Circuit, Reservation
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ReservationForm
from .sites_data import calculer_montant

# =========================================================================
# 1. AUTHENTICATION & CORE PAGES
# =========================================================================

def home(request):
    return render(request, 'home.html')

def connexion(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('core:dashboard')
        else:
            messages.error(request, 'Email ou mot de passe incorrect')
    return render(request, 'auth/login.html')

def inscription(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        full_name = request.POST.get('name')
        
        if password != password_confirm:
            messages.error(request, 'Les mots de passe ne correspondent pas')
            return redirect('core:inscription')
            
        try:
            user = User.objects.create_user(
                email=email,
                username=email,
                password=password,
                full_name=full_name
            )
            login(request, user)
            return redirect('core:dashboard')
        except Exception as e:
            messages.error(request, f"Erreur lors de la création du compte: {str(e)}")
    
    return render(request, 'auth/register.html')

def logout_view(request):
    logout(request)
    return redirect('core:home')

@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html', {'user': request.user})

# =========================================================================
# 2. TOURISM & VISITS
# =========================================================================

@login_required
def visite_virtuelle(request):
    site = request.GET.get('site')
    region = request.GET.get('region')
    
    context = {
        'site': site,
        'region': region,
        'title': 'Visite Virtuelle - VisitCM',
    }
    return render(request, 'visite_virtuelle.html', context)

@login_required
def planification_voyage(request):
    return render(request, 'planification_voyage.html')

@login_required
def plats_view(request):
    plat_selectionne = request.GET.get('plat')
    context = {
        'plat_selectionne': plat_selectionne,
        'title': 'Plats Camerounais - VisitCM'
    }
    return render(request, 'plats.html', context)

# =========================================================================
# 3. RESERVATIONS & PAYMENTS (Unified)
# =========================================================================

@login_required
def reservation_view(request):
    """
    Gère à la fois l'affichage initial et la soumission du formulaire de réservation.
    """
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            montant = calculer_montant(d['site_name'], d['date_arrivee'], d['date_depart'], d['nb_personnes'])
            resa = Reservation.objects.create(
                touriste=request.user, 
                site_name=d['site_name'],
                date_arrivee=d['date_arrivee'], 
                date_depart=d['date_depart'],
                nb_personnes=d['nb_personnes'], 
                hebergement=d['hebergement'], 
                montant=montant,
            )
            return redirect('core:paiement', reservation_id=resa.id)
    else:
        site = request.GET.get('site')
        # On pré-remplit le formulaire si le paramètre 'site' est fourni en GET
        form = ReservationForm(initial={'site_name': site}) if site else ReservationForm()
        
    return render(request, 'reservation.html', {'form': form})

@login_required
def paiement_view(request, reservation_id):
    """
    Affiche la page de paiement basée sur l'identifiant unique de la réservation.
    """
    resa = get_object_or_404(Reservation, id=reservation_id, touriste=request.user)
    return render(request, 'paiement.html', {'reservation': resa})

@login_required
@require_POST
def traiter_paiement(request, reservation_id):
    resa = get_object_or_404(Reservation, id=reservation_id, touriste=request.user)
    if resa.paye:
        return JsonResponse({'error': 'Cette réservation a déjà été payée.'}, status=400)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Requête invalide.'}, status=400)

    methode = body.get('methode')
    telephone = (body.get('telephone') or '').strip()
    if methode not in dict(Reservation.METHODE_PAIEMENT_CHOICES) or len(telephone) < 8:
        return JsonResponse({'error': 'Moyen de paiement ou numéro invalide.'}, status=400)

    # Simulation Mobile Money (Orange Money / MTN MoMo)
    transaction_id = ('OM-' if methode == 'orange' else 'MTN-') + timezone.now().strftime('%H%M%S%f')[:8]

    resa.methode_paiement = methode
    resa.telephone_paiement = telephone
    resa.transaction_id = transaction_id
    resa.paye = True
    resa.date_paiement = timezone.now()
    resa.save()
    return JsonResponse({'transaction_id': transaction_id})

@login_required
def mes_reservations_view(request):
    reservations = Reservation.objects.filter(touriste=request.user)
    return render(request, 'mes_reservations.html', {'reservations': reservations})

# =========================================================================
# 4. BACK OFFICE / ADMIN
# =========================================================================

def est_administrateur(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

@user_passes_test(est_administrateur, login_url='core:connexion')
def admin_dashboard(request):
    utilisateurs = User.objects.all().order_by('-date_joined')
    circuits_en_attente = Circuit.objects.filter(is_validated=False).order_by('-date_creation')
    total_valides = Circuit.objects.filter(is_validated=True).count()

    context = {
        'utilisateurs': utilisateurs,
        'circuits_en_attente': circuits_en_attente,
        'total_valides': total_valides,
    }
    return render(request, 'admin_dashboard.html', context)

@user_passes_test(est_administrateur, login_url='core:connexion')
def valider_circuit(request, circuit_id):
    if request.method == 'POST':
        circuit = get_object_or_404(Circuit, id=circuit_id)
        circuit.is_validated = True
        circuit.save()
    return redirect('core:admin_dashboard')


def ajouter_utilisateur(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        is_staff = request.POST.get('is_staff') == 'on'
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.is_staff = is_staff
            user.save()
            messages.success(request, f"L'utilisateur {username} a été créé.")
            
    return redirect('core:administration')

def modifier_utilisateur(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.is_staff = request.POST.get('is_staff') == 'on'
        
        # Modifier le mot de passe uniquement s'il est renseigné
        password = request.POST.get('password')
        if password and password.strip() != "":
            user.set_password(password)
            
        user.save()
        messages.success(request, f"L'utilisateur {user.username} a été modifié.")
        
    return redirect('core:administration')

def supprimer_utilisateur(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"L'utilisateur {username} a été supprimé.")
    return redirect('core:administration')
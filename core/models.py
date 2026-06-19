from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name='email')
    full_name = models.CharField(
        max_length=150,
        verbose_name='nom complet',
        default="",      # valeur par défaut pour éviter les erreurs de migration
        blank=True
    )
    is_guide = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True, null=True)

    #  Résolution des conflits avec AbstractUser
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='user_groups',
        blank=True,
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='user_permissions_set',
        blank=True,
        verbose_name='user permissions',
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # Django exige toujours un username

    def __str__(self):
        return self.email


class GuideProfile(models.Model):
    """Profil complémentaire pour les comptes guide (is_guide=True)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='guide_profile')
    sites_assignes = models.JSONField(
        default=list, blank=True,
        help_text="Noms des sites (parmi SITES_CAMEROUN) que ce guide peut valider."
    )

    def __str__(self):
        return f"Guide : {self.user.full_name or self.user.username}"


class Reservation(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('refusee', 'Refusée'),
    ]
    METHODE_PAIEMENT_CHOICES = [
        ('orange', 'Orange Money'),
        ('mtn', 'MTN Mobile Money'),
    ]

    touriste = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    site_name = models.CharField(max_length=150)
    date_arrivee = models.DateField()
    date_depart = models.DateField()
    nb_personnes = models.PositiveIntegerField(default=1)
    hebergement = models.CharField(max_length=150, blank=True, default='')
    montant = models.DecimalField(max_digits=10, decimal_places=0)

    methode_paiement = models.CharField(max_length=20, choices=METHODE_PAIEMENT_CHOICES, blank=True, null=True)
    telephone_paiement = models.CharField(max_length=20, blank=True, null=True)
    transaction_id = models.CharField(max_length=50, blank=True, null=True)
    paye = models.BooleanField(default=False)
    date_paiement = models.DateTimeField(blank=True, null=True)

    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    guide_validateur = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reservations_validees'
    )
    date_validation = models.DateTimeField(blank=True, null=True)
    commentaire_guide = models.TextField(blank=True, default='')

    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.site_name} – {self.touriste} – {self.statut}"


# ==================== LE MODÈLE MANQUANT AJOUTÉ ICI ====================
class Circuit(models.Model):
    titre = models.CharField(max_length=200)
    lieu = models.CharField(max_length=200)
    duree = models.CharField(max_length=50)
    prix = models.DecimalField(max_digits=10, decimal_places=0) # Aligné sur le format de Reservation
    description = models.TextField()
    image = models.ImageField(upload_to='circuits/', null=True, blank=True)
    
    # Gestion de la validation et auteur
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='circuits_proposes')
    is_validated = models.BooleanField(default=False) # Faux par défaut, passe à Vrai via le bouton Admin
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre
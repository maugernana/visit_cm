from django.db import models
from django.conf import settings

class Circuit(models.Model):
    titre = models.CharField(max_length=200)
    lieu = models.CharField(max_length=200, help_text="Ex: Kribi, Région du Sud")
    description = models.TextField()
    duree = models.CharField(max_length=50, help_text="Ex: 3 jours / 2 nuits")
    prix = models.DecimalField(max_digits=10, decimal_places=2, help_text="Prix en FCFA")
    image = models.ImageField(upload_to='circuits/', blank=True, null=True)
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cree_le = models.DateTimeField(auto_now_add=True)
    
    # Le champ clé pour la validation Admin
    est_valide = models.BooleanField(default=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return self.titre
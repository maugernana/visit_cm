"""
⚠️ Remplacez cette liste par les vrais noms de sites utilisés dans votre
visite virtuelle (doivent correspondre exactement, casse comprise).
"""

SITES_CAMEROUN = [
    "Chutes de la Lobé",
    "Mont Cameroun",
    "Parc National de Waza",
    "Plage de Kribi",
    "Réserve du Dja",
    "Village Bafut",
]

SITE_CHOICES = [(s, s) for s in SITES_CAMEROUN]

PRIX_PAR_PERSONNE_PAR_NUIT = 15000  # FCFA, valeur par défaut

PRIX_SITES = {
    "Chutes de la Lobé": 12000,
    "Mont Cameroun": 25000,
    "Parc National de Waza": 30000,
    "Plage de Kribi": 15000,
    "Réserve du Dja": 20000,
    "Village Bafut": 10000,
}


def calculer_montant(site_name, date_arrivee, date_depart, nb_personnes):
    nb_nuits = max((date_depart - date_arrivee).days, 1)
    prix_unitaire = PRIX_SITES.get(site_name, PRIX_PAR_PERSONNE_PAR_NUIT)
    return prix_unitaire * nb_personnes * nb_nuits
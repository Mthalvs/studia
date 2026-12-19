from django.contrib.auth.models import User
from django.db import models


class Matiere(models.Model):
    slug = models.CharField(max_length=50, primary_key=True)
    nom = models.CharField(max_length=100)
    couleur = models.CharField(max_length=20)
    initiales = models.CharField(max_length=10)
    description = models.CharField(max_length=255)
    utilisateur = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='matieres_perso', null=True, blank=True
    )

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Conversation(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='conversations')
    cours_nom = models.CharField(max_length=255, blank=True, null=True)
    cours_texte = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            # Une seule conversation par utilisateur et par matière : empêche les doublons
            # en cas de requêtes simultanées (get_or_create devient sûr face à la concurrence).
            models.UniqueConstraint(fields=['utilisateur', 'matiere'], name='conversation_unique_par_utilisateur_matiere'),
        ]

    def __str__(self):
        return f"{self.utilisateur.username} — {self.matiere.nom} ({self.created_at.date()})"


class Message(models.Model):
    ROLES = [('user', 'Élève'), ('assistant', 'Studia')]
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLES)
    contenu = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role} : {self.contenu[:60]}"

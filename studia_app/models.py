from django.db import models
from django.contrib.auth.models import User


class Conversation(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    matiere = models.CharField(max_length=50)
    cours_nom = models.CharField(max_length=255, blank=True, null=True)
    cours_texte = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.utilisateur.username} — {self.matiere} ({self.created_at.date()})"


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

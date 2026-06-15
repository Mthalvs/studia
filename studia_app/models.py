from django.db import models
from django.contrib.auth.models import User


class Matiere(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom


class Conversation(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="conversations")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name="conversations")
    titre = models.CharField(max_length=255, blank=True, null=True)
    model_name = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.titre or f"Conversation {self.id}"


class Message(models.Model):
    ROLE_CHOICES = [
        ("user", "Utilisateur"),
        ("assistant", "Assistant IA"),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    contenu = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role} - {self.contenu[:50]}"
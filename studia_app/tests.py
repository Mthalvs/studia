from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Conversation


class StudiaTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='matheo', password='12345678',
            email='matheo@test.com', first_name='Matheo',
        )

    # Pages publiques
    def test_accueil_accessible(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)

    # Inscription
    def test_inscription_cree_compte(self):
        response = self.client.post(reverse('register'), {
            'prenom': 'Jean', 'nom': 'Dupont', 'username': 'jean',
            'email': 'jean@test.com', 'password': 'mdp12345', 'confirm_password': 'mdp12345',
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='jean').exists())

    # Connexion
    def test_connexion_redirige_dashboard(self):
        response = self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': '12345678'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_connexion_invalide_affiche_erreur(self):
        response = self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': 'faux'})
        self.assertContains(response, 'incorrect')

    # Accès protégé
    def test_dashboard_necessite_connexion(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, '/login/?next=/dashboard/')

    def test_chat_necessite_connexion(self):
        response = self.client.get(reverse('chat', args=['maths']))
        self.assertRedirects(response, '/login/?next=/chat/maths/')

    # Chat
    def test_chat_cree_conversation_en_db(self):
        self.client.login(username='matheo', password='12345678')
        self.client.get(reverse('chat', args=['maths']))
        self.assertTrue(Conversation.objects.filter(utilisateur=self.user, matiere='maths').exists())

    def test_chat_matiere_invalide_redirige(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.get(reverse('chat', args=['musique']))
        self.assertRedirects(response, reverse('dashboard'))

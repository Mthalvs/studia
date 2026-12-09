from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Conversation, Matiere
from .views import COULEURS_PALETTE


class StudiaTests(TestCase):

    def setUp(self):
        cache.clear()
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

    # Profil
    def test_profil_necessite_connexion(self):
        response = self.client.get(reverse('profil'))
        self.assertRedirects(response, '/login/?next=/profil/')

    def test_profil_modifie_infos(self):
        self.client.login(username='matheo', password='12345678')
        self.client.post(reverse('profil'), {
            'prenom': 'Jean', 'nom': 'Dupont', 'email': 'jean@test.com',
        })
        self.user.refresh_from_db()
        self.assertEqual((self.user.first_name, self.user.last_name, self.user.email),
                         ('Jean', 'Dupont', 'jean@test.com'))

    def test_profil_email_deja_utilise(self):
        User.objects.create_user(username='autre', password='12345678', email='autre@test.com')
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('profil'), {
            'prenom': 'Matheo', 'nom': 'A', 'email': 'autre@test.com',
        })
        self.assertContains(response, 'déjà utilisé')

    def test_profil_mots_de_passe_differents(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('profil'), {
            'prenom': 'Matheo', 'nom': 'A', 'email': 'matheo@test.com',
            'nouveau_mot_de_passe': 'abc', 'confirmer_mot_de_passe': 'xyz',
        })
        self.assertContains(response, 'ne correspondent pas')
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('12345678'))

    def test_profil_changement_mdp_garde_session(self):
        self.client.login(username='matheo', password='12345678')
        self.client.post(reverse('profil'), {
            'prenom': 'Matheo', 'nom': 'A', 'email': 'matheo@test.com',
            'nouveau_mot_de_passe': 'nouveau456', 'confirmer_mot_de_passe': 'nouveau456',
        })
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('nouveau456'))
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)

    # Sécurité : validation des mots de passe
    def test_inscription_refuse_mot_de_passe_faible(self):
        response = self.client.post(reverse('register'), {
            'prenom': 'Jean', 'nom': 'Dupont', 'username': 'jean',
            'email': 'jean@test.com', 'password': '123', 'confirm_password': '123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='jean').exists())

    def test_profil_refuse_mot_de_passe_faible(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('profil'), {
            'prenom': 'Matheo', 'nom': 'A', 'email': 'matheo@test.com',
            'nouveau_mot_de_passe': '123', 'confirmer_mot_de_passe': '123',
        })
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('12345678'))

    # Sécurité : déconnexion uniquement en POST
    def test_logout_refuse_get(self):
        self.client.login(username='matheo', password='12345678')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)

    def test_logout_post_deconnecte(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 302)

    # Sécurité : limitation de débit
    def test_login_bloque_apres_echecs_repetes(self):
        for _ in range(5):
            self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': 'faux'})
        # même avec le bon mot de passe, le compte est temporairement bloqué
        response = self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': '12345678'})
        self.assertEqual(response.status_code, 429)
        self.assertContains(response, 'Trop de tentatives', status_code=429)

    def test_login_reussi_reinitialise_compteur(self):
        for _ in range(3):
            self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': 'faux'})
        self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': '12345678'})
        self.client.logout()
        for _ in range(3):
            self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': 'faux'})
        response = self.client.post(reverse('login'), {'identifiant': 'matheo', 'password': '12345678'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_chat_limite_de_debit(self):
        self.client.login(username='matheo', password='12345678')
        statuts = []
        with patch('studia_app.views.Groq') as groq:
            groq.return_value.chat.completions.create.return_value.choices = [
                type('C', (), {'message': type('M', (), {'content': 'ok'})()})()
            ]
            for _ in range(12):
                r = self.client.post(reverse('chat_message', args=['maths']),
                                     data='{"message": "salut"}', content_type='application/json')
                statuts.append(r.status_code)
        self.assertEqual(statuts[:10], [200] * 10)
        self.assertEqual(statuts[10:], [429, 429])

    # Déploiement : IP du client derrière le proxy
    def test_ip_client_lue_derriere_proxy(self):
        from django.test import RequestFactory, override_settings

        from .views import _ip_client
        requete = RequestFactory().get('/', HTTP_X_FORWARDED_FOR='1.2.3.4', REMOTE_ADDR='10.0.0.1')
        with override_settings(BEHIND_PROXY=True):
            self.assertEqual(_ip_client(requete), '1.2.3.4')
        with override_settings(BEHIND_PROXY=False):
            self.assertEqual(_ip_client(requete), '10.0.0.1')

    # Matières personnalisées
    def test_ajout_matiere_perso(self):
        self.client.login(username='matheo', password='12345678')
        self.client.post(reverse('ajouter_matiere'), {'nom': 'Histoire de l\'art', 'couleur': '#0071e3'})
        matiere = Matiere.objects.get(nom="Histoire de l'art")
        self.assertEqual(matiere.utilisateur, self.user)
        self.assertEqual(matiere.slug, 'histoire-de-lart')

    def test_ajout_matiere_couleur_hors_palette_remplacee(self):
        self.client.login(username='matheo', password='12345678')
        self.client.post(reverse('ajouter_matiere'), {'nom': 'Chimie', 'couleur': 'url(javascript:alert(1))'})
        self.assertIn(Matiere.objects.get(nom='Chimie').couleur, COULEURS_PALETTE)

    def test_suppression_matiere_d_un_autre_interdite(self):
        autre = User.objects.create_user(username='autre', password='12345678')
        matiere = Matiere.objects.create(slug='secret', nom='Secret', couleur='#0071e3',
                                         initiales='SE', description='x', utilisateur=autre)
        self.client.login(username='matheo', password='12345678')
        self.client.post(reverse('supprimer_matiere', args=['secret']))
        self.assertTrue(Matiere.objects.filter(pk=matiere.pk).exists())

    def test_chat_d_une_matiere_d_un_autre_redirige(self):
        autre = User.objects.create_user(username='autre', password='12345678')
        Matiere.objects.create(slug='secret', nom='Secret', couleur='#0071e3',
                               initiales='SE', description='x', utilisateur=autre)
        self.client.login(username='matheo', password='12345678')
        self.assertRedirects(self.client.get(reverse('chat', args=['secret'])), reverse('dashboard'))

    # Import de cours
    def _upload(self, nom, contenu):
        self.client.login(username='matheo', password='12345678')
        return self.client.post(reverse('upload_cours', args=['maths']),
                                {'cours': SimpleUploadedFile(nom, contenu)})

    def test_import_cours_txt(self):
        response = self._upload('cours.txt', 'Théorème de Pythagore'.encode())
        self.assertEqual(response.status_code, 200)
        conv = Conversation.objects.get(utilisateur=self.user, matiere_id='maths')
        self.assertEqual(conv.cours_nom, 'cours.txt')
        self.assertIn('Pythagore', conv.cours_texte)

    def test_import_cours_pdf(self):
        import fitz
        doc = fitz.open()
        doc.new_page().insert_text((72, 72), 'Derivees')
        response = self._upload('cours.pdf', doc.tobytes())
        self.assertEqual(response.status_code, 200)
        self.assertIn('Derivees', Conversation.objects.get(utilisateur=self.user, matiere_id='maths').cours_texte)

    def test_import_cours_format_refuse(self):
        self.assertEqual(self._upload('virus.exe', b'MZ').status_code, 400)

    def test_import_cours_trop_gros_refuse(self):
        self.assertEqual(self._upload('gros.txt', b'a' * (10 * 1024 * 1024 + 1)).status_code, 400)

    def test_import_cours_vide_refuse(self):
        self.assertEqual(self._upload('vide.txt', b'   ').status_code, 400)

    def test_retirer_cours(self):
        self._upload('cours.txt', b'contenu')
        self.client.post(reverse('retirer_cours', args=['maths']))
        self.assertIsNone(Conversation.objects.get(utilisateur=self.user, matiere_id='maths').cours_texte)

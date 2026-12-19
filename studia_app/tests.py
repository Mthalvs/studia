import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse

from .models import Conversation, Matiere, Message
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

    # Mentions légales (RGPD)
    def test_mentions_legales_publiques(self):
        from django.test import override_settings
        with override_settings(LEGAL_EDITEUR_NOM='Éditeur Test', LEGAL_CONTACT_EMAIL='contact@test.fr'):
            response = self.client.get(reverse('mentions_legales'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Éditeur Test')
        self.assertContains(response, 'contact@test.fr')
        self.assertContains(response, 'Groq')

    def test_aucune_ressource_externe_sur_les_pages_publiques(self):
        for nom in ('home', 'login', 'register'):
            contenu = self.client.get(reverse(nom)).content.decode()
            self.assertNotIn('unpkg.com', contenu)
            self.assertNotIn('cdn.jsdelivr', contenu)

    # Suppression du compte (droit à l'effacement)
    def test_suppression_compte_mauvais_mot_de_passe(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('supprimer_compte'), {'mot_de_passe': 'faux'})
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.filter(username='matheo').exists())

    def test_suppression_compte_efface_toutes_les_donnees(self):
        self.client.login(username='matheo', password='12345678')
        matiere = Matiere.objects.create(slug='perso', nom='Perso', utilisateur=self.user)
        conv = Conversation.objects.create(utilisateur=self.user, matiere=matiere, cours_texte='cours')
        Message.objects.create(conversation=conv, role='user', contenu='salut')
        autre = User.objects.create_user(username='autre', password='12345678')

        response = self.client.post(reverse('supprimer_compte'), {'mot_de_passe': '12345678'})

        self.assertRedirects(response, reverse('home'))
        self.assertFalse(User.objects.filter(username='matheo').exists())
        self.assertFalse(Matiere.objects.filter(slug='perso').exists())
        self.assertEqual(Conversation.objects.count(), 0)
        self.assertEqual(Message.objects.count(), 0)
        self.assertTrue(User.objects.filter(pk=autre.pk).exists())
        # la session est fermée
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 302)

    def test_suppression_compte_exige_post_et_connexion(self):
        self.assertEqual(self.client.post(reverse('supprimer_compte'), {'mot_de_passe': 'x'}).status_code, 302)
        self.client.login(username='matheo', password='12345678')
        self.assertEqual(self.client.get(reverse('supprimer_compte')).status_code, 405)

    def test_suppression_compte_limite_les_essais(self):
        self.client.login(username='matheo', password='12345678')
        for _ in range(5):
            self.client.post(reverse('supprimer_compte'), {'mot_de_passe': 'faux'})
        # même avec le bon mot de passe, le compte reste protégé après trop d'échecs
        response = self.client.post(reverse('supprimer_compte'), {'mot_de_passe': '12345678'})
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.filter(username='matheo').exists())

    # Intégrité : une seule conversation par utilisateur et par matière
    def test_conversation_unique_par_utilisateur_et_matiere(self):
        from django.db import IntegrityError, transaction
        matiere = Matiere.objects.create(slug='histoire', nom='Histoire')
        Conversation.objects.create(utilisateur=self.user, matiere=matiere)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Conversation.objects.create(utilisateur=self.user, matiere=matiere)
        self.assertEqual(Conversation.objects.filter(utilisateur=self.user, matiere=matiere).count(), 1)

    def test_get_or_create_reutilise_la_conversation_existante(self):
        matiere = Matiere.objects.create(slug='histoire', nom='Histoire')
        premiere, creee = Conversation.objects.get_or_create(utilisateur=self.user, matiere=matiere)
        seconde, creee_bis = Conversation.objects.get_or_create(utilisateur=self.user, matiere=matiere)
        self.assertTrue(creee)
        self.assertFalse(creee_bis)
        self.assertEqual(premiere.pk, seconde.pk)

    def test_deux_utilisateurs_peuvent_discuter_de_la_meme_matiere(self):
        autre = User.objects.create_user(username='autre2', password='12345678')
        matiere = Matiere.objects.create(slug='histoire', nom='Histoire')
        Conversation.objects.create(utilisateur=self.user, matiere=matiere)
        Conversation.objects.create(utilisateur=autre, matiere=matiere)
        self.assertEqual(Conversation.objects.filter(matiere=matiere).count(), 2)

    # Jeu d'essai
    def test_jeu_d_essai_charge_les_donnees_et_est_rejouable(self):
        from io import StringIO
        call_command('charger_jeu_essai', stdout=StringIO())
        comptes = (User.objects.count(), Conversation.objects.count(), Message.objects.count())
        call_command('charger_jeu_essai', stdout=StringIO())  # rejouable sans créer de doublons
        self.assertEqual((User.objects.count(), Conversation.objects.count(), Message.objects.count()), comptes)
        self.assertEqual(User.objects.filter(username__in=['lea.martin', 'hugo.bernard', 'sara.benali', 'nouveau.venu']).count(), 4)
        self.assertTrue(self.client.login(username='lea.martin', password='EssaiStudia2026'))
        self.assertEqual(Conversation.objects.get(utilisateur__username='lea.martin', matiere_id='maths').messages.count(), 6)

    def test_jeu_d_essai_refuse_une_base_qui_n_est_pas_de_test(self):
        from django.conf import settings
        with patch.dict(settings.DATABASES['default'], {'NAME': 'studia_db'}):
            with self.assertRaises(CommandError):
                call_command('charger_jeu_essai')
        self.assertFalse(User.objects.filter(username='lea.martin').exists())

    # Tests aléatoires (fuzzing) : aucune entrée ne doit provoquer d'erreur serveur (5xx)
    def _entrees_hostiles(self):
        import random
        alea = random.Random(42)  # graine fixe : le test est reproductible
        fixes = [
            '', ' ', 'a' * 10000, "' OR '1'='1", "'; DROP TABLE auth_user; --", '<script>alert(1)</script>',
            '../../etc/passwd', '%00', '\x00', '{{7*7}}', '${7*7}', 'é😀日本語', '\n\r\n', '-1', '9' * 400,
        ]
        hasard = [''.join(chr(alea.choice([alea.randint(32, 126), alea.randint(0x80, 0x2FFF)]))
                          for _ in range(alea.randint(1, 60))) for _ in range(25)]
        return fixes + hasard

    def test_fuzzing_formulaires_et_api_sans_erreur_serveur(self):
        entrees = self._entrees_hostiles()
        erreurs = []

        def verifier(reponse, contexte, valeur):
            if reponse.status_code >= 500:
                erreurs.append((contexte, repr(valeur)[:40], reponse.status_code))

        for valeur in entrees:
            cache.clear()
            self.client.logout()
            verifier(self.client.post(reverse('register'), {
                'prenom': valeur, 'nom': valeur, 'username': valeur, 'email': valeur,
                'password': valeur, 'confirm_password': valeur}), 'register', valeur)
            verifier(self.client.post(reverse('login'), {'identifiant': valeur, 'password': valeur}), 'login', valeur)

            self.client.login(username='matheo', password='12345678')
            verifier(self.client.post(reverse('profil'), {
                'prenom': valeur, 'nom': valeur, 'email': valeur,
                'nouveau_mot_de_passe': valeur, 'confirmer_mot_de_passe': valeur}), 'profil', valeur)
            verifier(self.client.post(reverse('ajouter_matiere'), {
                'nom': valeur, 'couleur': valeur, 'initiales': valeur}), 'ajouter_matiere', valeur)
            with patch('studia_app.views.Groq') as groq:
                groq.return_value.chat.completions.create.return_value.choices = [
                    type('C', (), {'message': type('M', (), {'content': 'ok'})()})()
                ]
                cache.clear()
                verifier(self.client.post(reverse('chat_message', args=['maths']),
                                          data=json.dumps({'message': valeur}), content_type='application/json'),
                         'chat_message', valeur)
            for chemin in ('chat', 'chat_message', 'upload_cours'):
                verifier(self.client.get(reverse(chemin, args=[valeur or 'x'])) if '/' not in valeur and valeur.strip() else
                         self.client.get(reverse(chemin, args=['x'])), chemin, valeur)

        # corps JSON invalide ou de mauvais type sur le chat
        self.client.login(username='matheo', password='12345678')
        for corps in ('', 'pas du json', '[]', '"texte"', '{"message": null}', '{"message": 123}', '{"message": ["a"]}'):
            cache.clear()
            reponse = self.client.post(reverse('chat_message', args=['maths']), data=corps, content_type='application/json')
            verifier(reponse, 'chat_message corps', corps)

        self.assertEqual(erreurs, [])

    def test_fuzzing_import_de_cours_fichiers_corrompus(self):
        self.client.login(username='matheo', password='12345678')
        faux_fichiers = [
            ('faux.pdf', b'ceci n est pas un pdf'), ('vide.pdf', b''), ('tronque.pdf', b'%PDF-1.4\n1 0 obj'),
            ('binaire.txt', bytes(range(256)) * 10), ('latin1.txt', 'été'.encode('latin-1')),
            ('..\\..\\evil.txt', b'contenu'), ('sans_extension', b'x'), ('double.pdf.exe', b'x'),
            ('MAJUSCULES.PDF', b'pas un pdf'),
        ]
        erreurs = []
        for nom, contenu in faux_fichiers:
            reponse = self.client.post(reverse('upload_cours', args=['maths']),
                                       {'cours': SimpleUploadedFile(nom, contenu)})
            if reponse.status_code >= 500:
                erreurs.append((nom, reponse.status_code))
        self.assertEqual(erreurs, [])

    # Régressions trouvées par le fuzzing
    def test_inscription_sans_champs_ne_plante_pas(self):
        response = self.client.post(reverse('register'), {})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tous les champs sont obligatoires')

    def test_inscription_refuse_email_invalide_et_valeurs_trop_longues(self):
        base = {'prenom': 'Jean', 'nom': 'Dupont', 'username': 'jean',
                'email': 'jean@test.com', 'password': 'mdp12345Xy', 'confirm_password': 'mdp12345Xy'}
        for champ, valeur in [('email', 'pas-un-email'), ('prenom', 'a' * 151),
                              ('username', 'a' * 151), ('username', 'nom avec espaces')]:
            response = self.client.post(reverse('register'), {**base, champ: valeur})
            self.assertEqual(response.status_code, 200, (champ, valeur[:10]))
        self.assertFalse(User.objects.filter(email__in=['pas-un-email', 'jean@test.com']).exists())

    def test_profil_prenom_trop_long_refuse_sans_erreur_serveur(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('profil'), {'prenom': 'a' * 151, 'nom': 'A', 'email': 'matheo@test.com'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '150 caractères')
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Matheo')

    def test_ajout_matiere_nom_tres_long_ne_plante_pas(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('ajouter_matiere'), {'nom': 'Très long nom ' * 50})
        self.assertEqual(response.status_code, 302)
        matiere = Matiere.objects.get(utilisateur=self.user)
        self.assertLessEqual(len(matiere.slug), 50)
        self.assertLessEqual(len(matiere.nom), 100)

    def test_import_pdf_corrompu_refuse_proprement(self):
        self.client.login(username='matheo', password='12345678')
        response = self.client.post(reverse('upload_cours', args=['maths']),
                                    {'cours': SimpleUploadedFile('faux.pdf', b'ceci n est pas un pdf')})
        self.assertEqual(response.status_code, 400)
        self.assertIn('illisible', response.json()['error'])

    # Transactions : l'échange est enregistré en entier ou pas du tout
    def test_chat_transaction_annule_tout_en_cas_d_erreur(self):
        self.client.login(username='matheo', password='12345678')
        creer = Message.objects.create
        appels = {'n': 0}

        def create_qui_echoue_au_second_appel(*args, **kwargs):
            appels['n'] += 1
            if appels['n'] == 2:
                raise RuntimeError('panne base de données')
            return creer(*args, **kwargs)

        with patch('studia_app.views.Groq') as groq, \
                patch.object(Message.objects, 'create', side_effect=create_qui_echoue_au_second_appel):
            groq.return_value.chat.completions.create.return_value.choices = [
                type('C', (), {'message': type('M', (), {'content': 'ok'})()})()
            ]
            with self.assertRaises(RuntimeError):
                self.client.post(reverse('chat_message', args=['maths']),
                                 data='{"message": "salut"}', content_type='application/json')

        self.assertEqual(Message.objects.count(), 0)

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

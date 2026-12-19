"""Charge un jeu d'essai complet dans une base de TEST (jamais dans la base de production).

Usage : python manage.py charger_jeu_essai
La commande refuse de s'exécuter si le nom de la base ne contient pas « essai » ou « test »."""
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from studia_app.models import Conversation, Matiere, Message

MOT_DE_PASSE_ESSAI = 'EssaiStudia2026'

UTILISATEURS = [
    # (identifiant, prénom, nom)
    ('lea.martin', 'Léa', 'Martin'),
    ('hugo.bernard', 'Hugo', 'Bernard'),
    ('sara.benali', 'Sara', 'Benali'),
    ('nouveau.venu', 'Nina', 'Nouvelle'),  # cas limite : aucune matière ni conversation
]

MATIERES_PERSO = [
    # (slug, nom, couleur, initiales, description, propriétaire)
    ('espagnol-lea', 'Espagnol', '#34c759', 'Es', 'Matière personnalisée', 'lea.martin'),
    ('guitare-hugo', 'Guitare', '#ff9500', 'Gu', 'Matière personnalisée', 'hugo.bernard'),
]

COURS_DERIVEES = (
    "Cours : dérivées\n"
    "Le nombre dérivé de f en a est la limite de (f(a+h) - f(a)) / h quand h tend vers 0.\n"
    "Dérivées usuelles : (x^n)' = n x^(n-1) ; (e^x)' = e^x ; (ln x)' = 1/x.\n"
    "Tangente en a : y = f'(a)(x - a) + f(a)."
)

COURS_PYTHON = (
    "Introduction à Python\n"
    "Une variable se crée par affectation : age = 17.\n"
    "Une boucle for parcourt une séquence : for i in range(3): print(i).\n"
    "Une fonction se définit avec def."
)

MESSAGE_LONG = ("Je ne comprends pas comment relier cette notion à l'exemple du cours. " * 30).strip()

# (identifiant, slug de la matière, nom du cours, texte du cours, [(rôle, contenu), ...])
CONVERSATIONS = [
    ('lea.martin', 'maths', 'cours_derivees.txt', COURS_DERIVEES, [
        ('user', "Je ne comprends pas ce qu'est un nombre dérivé."),
        ('assistant', "Bonne question ! Imagine une voiture : que mesure son compteur de vitesse à un instant précis ?"),
        ('user', "La vitesse à cet instant."),
        ('assistant', "Exactement. Le nombre dérivé joue le même rôle pour une fonction. Qu'obtient-on quand h devient très petit ?"),
        ('user', "Un taux de variation très proche de la pente ?"),
        ('assistant', "Oui, la pente de la tangente. Peux-tu l'écrire avec la formule du cours ?"),
    ]),
    ('lea.martin', 'espagnol-lea', None, None, [
        ('user', "¿Cómo se dice « j'ai faim » ?"),
        ('assistant', "Essaie avec le verbe « tener » : « Yo ... hambre ». Que mettrais-tu à la place des points ?"),
    ]),
    ('hugo.bernard', 'maths', None, None, [
        ('user', "Comment factoriser x² - 9 ?"),
        ('assistant', "Reconnais-tu une identité remarquable ? Pense à a² - b²."),
        ('user', "(x - 3)(x + 3) ?"),
        ('assistant', "Bravo, c'est correct. Peux-tu vérifier en développant ?"),
    ]),
    ('hugo.bernard', 'informatique', 'intro_python.txt', COURS_PYTHON, [
        ('user', "Pourquoi ma boucle affiche 0, 1, 2 et pas 3 ?"),
        ('assistant', "`range(3)` s'arrête **avant** 3. Que donnerait `range(1, 4)` ?"),
        # cas limite de sécurité : du HTML dans un message doit être affiché comme du texte
        ('user', "<script>alert('xss')</script> est-ce que ça marche dans print ?"),
        ('assistant', "Dans `print`, c'est juste du texte. Voyons ce que ton programme affiche."),
    ]),
    ('sara.benali', 'philosophie', None, None, [
        ('user', MESSAGE_LONG),  # cas limite : long message
        ('assistant', "Reformulons ensemble : quelle est la thèse que tu cherches à défendre ? 🤔"),
    ]),
]


class Command(BaseCommand):
    help = "Charge un jeu d'essai complet (utilisateurs, matières, conversations, messages) dans une base de test."

    def handle(self, *args, **options):
        nom_base = settings.DATABASES['default']['NAME']
        if 'essai' not in nom_base and 'test' not in nom_base:
            raise CommandError(
                f"Refusé : la base « {nom_base} » n'est pas une base de test "
                "(son nom doit contenir « essai » ou « test »)."
            )

        with transaction.atomic():
            utilisateurs = {}
            for identifiant, prenom, nom in UTILISATEURS:
                utilisateur, _ = User.objects.update_or_create(
                    username=identifiant,
                    defaults={'first_name': prenom, 'last_name': nom, 'email': f'{identifiant}@example.test'},
                )
                utilisateur.set_password(MOT_DE_PASSE_ESSAI)
                utilisateur.save()
                utilisateurs[identifiant] = utilisateur

            for slug, nom, couleur, initiales, description, proprietaire in MATIERES_PERSO:
                Matiere.objects.update_or_create(slug=slug, defaults={
                    'nom': nom, 'couleur': couleur, 'initiales': initiales,
                    'description': description, 'utilisateur': utilisateurs[proprietaire],
                })

            for identifiant, slug, cours_nom, cours_texte, messages in CONVERSATIONS:
                conversation, _ = Conversation.objects.get_or_create(
                    utilisateur=utilisateurs[identifiant], matiere=Matiere.objects.get(slug=slug),
                )
                conversation.cours_nom = cours_nom
                conversation.cours_texte = cours_texte
                conversation.save()
                conversation.messages.all().delete()
                for role, contenu in messages:
                    Message.objects.create(conversation=conversation, role=role, contenu=contenu)

        self.stdout.write(self.style.SUCCESS(
            f"Jeu d'essai chargé dans « {nom_base} » : {User.objects.count()} utilisateurs, "
            f"{Matiere.objects.count()} matières, {Conversation.objects.count()} conversations, "
            f"{Message.objects.count()} messages. Mot de passe de test : {MOT_DE_PASSE_ESSAI}"
        ))

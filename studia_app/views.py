"""Vues de Studia : authentification, matières, import de cours et chat avec l'assistant IA."""
import json
import logging

from django.conf import settings
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST
from groq import Groq

from . import ratelimit
from .models import Conversation, Matiere, Message

logger = logging.getLogger(__name__)

LOGIN_MAX_ECHECS = 5
LOGIN_FENETRE = 15 * 60
CHAT_MAX_PAR_MINUTE = 10
CHAT_MAX_PAR_JOUR = 200
SUPPRESSION_MAX_ECHECS = 5

COULEURS_PALETTE = [
    '#0071e3', '#5856d6', '#ff9500', '#34c759', '#ff3b30',
    '#5ac8fa', '#af52de', '#ff2d55', '#30d158', '#64d2ff',
]


def _matiere_visible(request, slug):
    """Renvoie la matière `slug` si elle est commune ou appartient à l'utilisateur, sinon None.

    Garantit qu'un utilisateur n'accède jamais aux matières d'un autre (contrôle d'accès)."""
    return Matiere.objects.filter(
        Q(utilisateur__isnull=True) | Q(utilisateur=request.user),
        slug=slug,
    ).first()


def _generer_slug(nom):
    """Construit un identifiant unique (slug, 50 caractères max) à partir du nom, en suffixant -2, -3... si besoin."""
    base = (slugify(nom) or 'matiere')[:40]  # marge pour le suffixe
    slug = base
    i = 2
    while Matiere.objects.filter(slug=slug).exists():
        slug = f'{base}-{i}'
        i += 1
    return slug


def _generer_initiales(nom):
    """Déduit les initiales affichées sur la pastille de la matière (2 lettres)."""
    mots = nom.split()
    if len(mots) >= 2:
        return (mots[0][0] + mots[1][0]).upper()
    return nom[:2].capitalize()


def _ip_client(request):
    """IP du client. Derrière notre proxy de confiance (Caddy), il écrase X-Forwarded-For."""
    if settings.BEHIND_PROXY:
        forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
        if forwarded:
            return forwarded.split(',')[-1].strip()
    return request.META.get('REMOTE_ADDR', '')


def _erreur_mot_de_passe(password, user=None):
    """Renvoie le message d'erreur des validateurs Django, ou None si le mot de passe est valide."""
    try:
        validate_password(password, user)
    except ValidationError as e:
        return ' '.join(e.messages)
    return None


def _erreur_identite(prenom, nom, email, username=None):
    """Valide longueurs et formats avant écriture en base (évite une erreur 500 sur des valeurs trop longues).

    Renvoie un message d'erreur, ou None si tout est valide."""
    if len(prenom) > 150 or len(nom) > 150:
        return "Le prénom et le nom doivent faire 150 caractères au maximum."
    if len(email) > 254:
        return "Adresse e-mail trop longue."
    try:
        validate_email(email)
    except ValidationError:
        return "Adresse e-mail invalide."
    if username is not None:
        try:
            User._meta.get_field('username').run_validators(username)
        except ValidationError:
            return "Nom d'utilisateur invalide (150 caractères maximum : lettres, chiffres et @ . + - _)."
    return None


def home(request):
    """Page d'accueil publique."""
    return render(request, 'studia_app/home.html')


def discover(request):
    """Page de présentation publique de Studia."""
    return render(request, 'studia_app/discover.html')


def login_view(request):
    """Connexion par nom d'utilisateur ou email.

    Sécurité : message d'erreur unique, blocage après LOGIN_MAX_ECHECS échecs
    (par identifiant et par IP) et journalisation des échecs."""
    erreur = None

    if request.method == 'POST':
        identifiant = (request.POST.get('identifiant') or '').strip()
        password = request.POST.get('password')
        ip = _ip_client(request)
        cle_compte = f'login:compte:{identifiant.lower()}'
        cle_ip = f'login:ip:{ip}'

        if ratelimit.est_bloque(cle_compte, LOGIN_MAX_ECHECS) or ratelimit.est_bloque(cle_ip, LOGIN_MAX_ECHECS * 4):
            logger.warning('Connexion bloquée (trop d\'échecs) ip=%s', ip)
            erreur = "Trop de tentatives. Réessaie dans quelques minutes."
            return render(request, 'studia_app/login.html', {'erreur': erreur}, status=429)

        username = identifiant
        if '@' in identifiant:
            user_obj = User.objects.filter(email=identifiant).first()
            if user_obj:
                username = user_obj.username

        user = authenticate(request, username=username, password=password)
        if user is not None:
            ratelimit.reinitialiser(cle_compte)
            login(request, user)
            return redirect('dashboard')

        ratelimit.echec(cle_compte, LOGIN_FENETRE)
        ratelimit.echec(cle_ip, LOGIN_FENETRE)
        logger.warning('Échec de connexion identifiant=%s ip=%s', identifiant, ip)
        erreur = "Identifiant ou mot de passe incorrect."

    return render(request, 'studia_app/login.html', {'erreur': erreur})


def register_view(request):
    """Inscription : champs obligatoires, unicité du nom et de l'email, mot de passe validé."""
    erreur = None

    if request.method == 'POST':
        prenom = request.POST.get('prenom', '').strip()
        nom = request.POST.get('nom', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not prenom or not nom or not username or not email or not password:
            erreur = "Tous les champs sont obligatoires."
        elif _erreur_identite(prenom, nom, email, username):
            erreur = _erreur_identite(prenom, nom, email, username)
        elif password != confirm_password:
            erreur = "Les mots de passe ne correspondent pas."
        elif User.objects.filter(username=username).exists():
            erreur = "Nom d'utilisateur déjà utilisé."
        elif User.objects.filter(email=email).exists():
            erreur = "Email déjà utilisé."
        else:
            nouvel_user = User(username=username, email=email, first_name=prenom, last_name=nom)
            erreur = _erreur_mot_de_passe(password, nouvel_user)

        if erreur is None:
            User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=prenom,
                last_name=nom,
            )
            return redirect('login')

    return render(request, 'studia_app/register.html', {'erreur': erreur})


def mentions_legales(request):
    """Mentions légales et politique de confidentialité (RGPD).

    L'éditeur et le contact viennent de la configuration, pas du code (dépôt public)."""
    return render(request, 'studia_app/mentions_legales.html', {
        'editeur': settings.LEGAL_EDITEUR_NOM,
        'contact': settings.LEGAL_CONTACT_EMAIL,
    })


@require_POST
def logout_view(request):
    """Déconnexion. POST uniquement, pour éviter une déconnexion forcée depuis un autre site."""
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def profil_view(request):
    """Modification des informations personnelles et du mot de passe.

    La session reste ouverte après un changement de mot de passe."""
    erreur = None
    succes = None
    user = request.user

    if request.method == 'POST':
        prenom = request.POST.get('prenom', '').strip()
        nom = request.POST.get('nom', '').strip()
        email = request.POST.get('email', '').strip()
        nouveau_mdp = request.POST.get('nouveau_mot_de_passe', '')
        confirm_mdp = request.POST.get('confirmer_mot_de_passe', '')

        if not prenom or not nom or not email:
            erreur = "Prénom, nom et email sont obligatoires."
        elif _erreur_identite(prenom, nom, email):
            erreur = _erreur_identite(prenom, nom, email)
        elif User.objects.filter(email=email).exclude(pk=user.pk).exists():
            erreur = "Cet email est déjà utilisé par un autre compte."
        elif nouveau_mdp and nouveau_mdp != confirm_mdp:
            erreur = "Les mots de passe ne correspondent pas."
        elif nouveau_mdp and _erreur_mot_de_passe(nouveau_mdp, user):
            erreur = _erreur_mot_de_passe(nouveau_mdp, user)
        else:
            user.first_name = prenom
            user.last_name = nom
            user.email = email
            if nouveau_mdp:
                user.set_password(nouveau_mdp)
            user.save()
            if nouveau_mdp:
                update_session_auth_hash(request, user)
            succes = "Tes informations ont été mises à jour."

    return render(request, 'studia_app/profil.html', {'erreur': erreur, 'succes': succes})


@login_required(login_url='login')
@require_POST
def supprimer_compte_view(request):
    """Supprime définitivement le compte (droit à l'effacement, RGPD) après confirmation du mot de passe.

    La suppression en cascade efface aussi matières personnelles, conversations, cours et messages.
    Les tentatives de mot de passe erroné sont limitées."""
    cle = f'suppression:{request.user.pk}'
    erreur = None
    if ratelimit.est_bloque(cle, SUPPRESSION_MAX_ECHECS):
        erreur = "Trop de tentatives. Réessaie dans quelques minutes."
    elif not request.user.check_password(request.POST.get('mot_de_passe', '')):
        ratelimit.echec(cle, LOGIN_FENETRE)
        erreur = "Mot de passe incorrect : ton compte n'a pas été supprimé."

    if erreur:
        return render(request, 'studia_app/profil.html', {'erreur_suppression': erreur}, status=400)

    utilisateur = request.user
    logout(request)
    utilisateur.delete()
    return redirect('home')


@login_required(login_url='login')
def dashboard_view(request):
    """Tableau de bord : matières de l'utilisateur, dernière activité et matière la plus récente."""
    matieres = list(Matiere.objects.filter(Q(utilisateur__isnull=True) | Q(utilisateur=request.user)))
    conversations = {
        c.matiere_id: c
        for c in Conversation.objects.filter(utilisateur=request.user, matiere__in=matieres)
    }
    for matiere_obj in matieres:
        conv = conversations.get(matiere_obj.slug)
        matiere_obj.derniere_activite = conv.updated_at if conv else None
        matiere_obj.a_un_cours = bool(conv and conv.cours_nom)

    matieres_avec_activite = [m for m in matieres if m.derniere_activite]
    matiere_recente = max(matieres_avec_activite, key=lambda m: m.derniere_activite, default=None)

    return render(request, 'studia_app/dashboard.html', {
        'matieres': matieres,
        'matiere_recente': matiere_recente,
        'couleurs_palette': COULEURS_PALETTE,
    })


@login_required(login_url='login')
@require_POST
def ajouter_matiere_view(request):
    """Crée une matière personnalisée (couleur limitée à la palette, initiales saisies ou déduites)."""
    nom = request.POST.get('nom', '').strip()[:100]  # longueur maximale de la colonne
    if nom:
        slug = _generer_slug(nom)

        couleur = request.POST.get('couleur')
        if couleur not in COULEURS_PALETTE:
            couleur = COULEURS_PALETTE[sum(ord(c) for c in slug) % len(COULEURS_PALETTE)]

        initiales = request.POST.get('initiales', '').strip()[:3].upper() or _generer_initiales(nom)

        Matiere.objects.create(
            slug=slug,
            nom=nom,
            couleur=couleur,
            initiales=initiales,
            description='Matière personnalisée',
            utilisateur=request.user,
        )
    return redirect('dashboard')


@login_required(login_url='login')
@require_POST
def supprimer_matiere_view(request, matiere):
    """Supprime une matière personnalisée. Les matières communes et celles des autres sont intouchables."""
    Matiere.objects.filter(slug=matiere, utilisateur=request.user).delete()
    return redirect('dashboard')


@login_required(login_url='login')
def chat_view(request, matiere):
    """Affiche le chat d'une matière avec l'historique de la conversation (créée si absente)."""
    matiere_obj = _matiere_visible(request, matiere)
    if not matiere_obj:
        return redirect('dashboard')

    conversation, _ = Conversation.objects.get_or_create(
        utilisateur=request.user,
        matiere=matiere_obj,
    )
    messages_db = conversation.messages.all()
    historique = [{'role': m.role, 'content': m.contenu} for m in messages_db]

    return render(request, 'studia_app/chat.html', {
        'matiere': matiere,
        'matiere_info': matiere_obj,
        'historique': historique,
        'cours_nom': conversation.cours_nom,
    })


@login_required(login_url='login')
@require_POST
def upload_cours_view(request, matiere):
    """Importe un cours (PDF ou .txt, 10 Mo max) et stocke son texte (30 000 caractères max).

    Le texte sert de contexte à l'assistant dans le chat."""
    matiere_obj = _matiere_visible(request, matiere)
    if not matiere_obj:
        return JsonResponse({'error': 'Matière inconnue'}, status=404)

    fichier = request.FILES.get('cours')
    if not fichier:
        return JsonResponse({'error': 'Aucun fichier reçu'}, status=400)

    if fichier.size > 10 * 1024 * 1024:
        return JsonResponse({'error': 'Fichier trop volumineux (max 10 Mo)'}, status=400)

    nom = fichier.name.lower()
    texte = ''

    if nom.endswith('.pdf'):
        import fitz
        try:
            doc = fitz.open(stream=fichier.read(), filetype='pdf')
            for page in doc:
                texte += page.get_text()
            doc.close()
        except Exception:
            logger.warning("PDF illisible importé par l'utilisateur %s", request.user.pk)
            return JsonResponse({'error': 'Ce PDF est illisible ou corrompu'}, status=400)
    elif nom.endswith('.txt'):
        texte = fichier.read().decode('utf-8', errors='ignore')
    else:
        return JsonResponse({'error': 'Format non supporté. Utilise un PDF ou un fichier .txt'}, status=400)

    texte = texte.strip()
    if not texte:
        return JsonResponse({'error': 'Le fichier semble vide ou illisible'}, status=400)

    with transaction.atomic():
        conversation, _ = Conversation.objects.get_or_create(
            utilisateur=request.user,
            matiere=matiere_obj,
        )
        conversation.cours_nom = fichier.name
        conversation.cours_texte = texte[:30000]
        conversation.save()

    return JsonResponse({'ok': True, 'nom': fichier.name})


@login_required(login_url='login')
@require_POST
def retirer_cours_view(request, matiere):
    """Retire le cours importé de la conversation de l'utilisateur."""
    Conversation.objects.filter(utilisateur=request.user, matiere_id=matiere).update(
        cours_nom=None,
        cours_texte=None,
    )
    return JsonResponse({'ok': True})


@login_required(login_url='login')
@require_POST
def chat_message_view(request, matiere):
    """Envoie un message à l'assistant (API Groq) et enregistre l'échange.

    Limité à CHAT_MAX_PAR_MINUTE messages par minute et CHAT_MAX_PAR_JOUR par jour.
    En cas d'échec de l'API, renvoie un message générique (le détail va dans les logs)."""
    matiere_obj = _matiere_visible(request, matiere)
    if not matiere_obj:
        return JsonResponse({'error': 'Matière inconnue'}, status=404)

    if (ratelimit.depasse(f'chat:min:{request.user.pk}', CHAT_MAX_PAR_MINUTE, 60)
            or ratelimit.depasse(f'chat:jour:{request.user.pk}', CHAT_MAX_PAR_JOUR, 24 * 3600)):
        return JsonResponse({'error': 'Tu envoies trop de messages. Patiente un instant avant de réessayer.'}, status=429)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Requête invalide'}, status=400)

    if not user_message:
        return JsonResponse({'error': 'Message vide'}, status=400)

    conversation, _ = Conversation.objects.get_or_create(
        utilisateur=request.user,
        matiere=matiere_obj,
    )

    system_prompt = f"""Tu es Studia, un assistant pédagogique bienveillant spécialisé en {matiere_obj.nom}.
Tu aides {request.user.first_name} à comprendre ses cours et devoirs, SANS faire le travail à sa place.

RÈGLES IMPORTANTES :
- Ne donne JAMAIS la réponse finale directement. Guide étape par étape.
- Pose des questions pour comprendre où l'élève est bloqué avant de répondre.
- Explique les concepts, donne des pistes, décompose le problème en sous-étapes.
- Si on te demande de faire le devoir à la place de l'élève, refuse poliment et propose de le guider.
- Reste UNIQUEMENT dans le domaine de la {matiere_obj.nom}. Si la question est hors sujet scolaire, recentre doucement.
- Parle toujours en français, avec un ton encourageant et pédagogique.
- Sois concis. Évite les longues réponses, préfère le dialogue progressif."""

    if conversation.cours_texte:
        system_prompt += f"""

L'élève a partagé son cours "{conversation.cours_nom}". Base tes réponses sur ce cours en priorité :
---
{conversation.cours_texte}
---
Si la question porte sur quelque chose absent du cours, dis-le clairement."""

    messages_db = list(conversation.messages.order_by('-created_at')[:20])
    messages_db.reverse()
    messages = [{'role': 'system', 'content': system_prompt}]
    for m in messages_db:
        messages.append({'role': m.role, 'content': m.contenu})
    messages.append({'role': 'user', 'content': user_message})

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)
        completion = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
        )
        ai_response = completion.choices[0].message.content

    except Exception:
        logger.exception('Erreur appel Groq')
        return JsonResponse({'error': "L'assistant est momentanément indisponible. Réessaie dans un instant."}, status=500)

    # Question et réponse sont enregistrées ensemble ou pas du tout (l'appel à l'API reste hors transaction).
    with transaction.atomic():
        Message.objects.create(conversation=conversation, role='user', contenu=user_message)
        Message.objects.create(conversation=conversation, role='assistant', contenu=ai_response)
        conversation.save()

    return JsonResponse({'response': ai_response})

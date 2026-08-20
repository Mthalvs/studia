import json
from groq import Groq
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings

from .models import Conversation, Message


MATIERES = {
    'maths':           {'nom': 'Maths',            'initiales': 'M',    'couleur': '#0071e3', 'desc': 'Algèbre, géométrie, analyse'},
    'francais':        {'nom': 'Français',          'initiales': 'Fr',   'couleur': '#5856d6', 'desc': 'Grammaire, littérature, rédaction'},
    'histoire-geo':    {'nom': 'Histoire-Géo',      'initiales': 'HG',   'couleur': '#ff9500', 'desc': 'Histoire et géographie'},
    'physique-chimie': {'nom': 'Physique-Chimie',   'initiales': 'PC',   'couleur': '#34c759', 'desc': 'Physique et chimie'},
    'anglais':         {'nom': 'Anglais',           'initiales': 'An',   'couleur': '#ff3b30', 'desc': 'Langue anglaise'},
    'svt':             {'nom': 'SVT',               'initiales': 'SVT',  'couleur': '#5ac8fa', 'desc': 'Sciences de la vie et de la Terre'},
    'philosophie':     {'nom': 'Philosophie',       'initiales': 'Ph',   'couleur': '#af52de', 'desc': 'Philosophie et argumentation'},
    'informatique':    {'nom': 'Informatique',      'initiales': 'Info', 'couleur': '#1d1d1f', 'desc': 'Programmation et algorithmique'},
}


def home(request):
    return render(request, 'studia_app/home.html')


def discover(request):
    return render(request, 'studia_app/discover.html')


def login_view(request):
    erreur = None

    if request.method == 'POST':
        identifiant = request.POST.get('identifiant')
        password = request.POST.get('password')
        username = identifiant

        if '@' in identifiant:
            try:
                user_obj = User.objects.get(email=identifiant)
                username = user_obj.username
            except User.DoesNotExist:
                erreur = "Identifiant ou mot de passe incorrect."

        if erreur is None:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                erreur = "Identifiant ou mot de passe incorrect."

    return render(request, 'studia_app/login.html', {'erreur': erreur})


def register_view(request):
    erreur = None

    if request.method == 'POST':
        prenom = request.POST.get('prenom', '').strip()
        nom = request.POST.get('nom', '').strip()
        username = request.POST.get('username').strip()
        email = request.POST.get('email').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not prenom or not nom or not username or not email or not password:
            erreur = "Tous les champs sont obligatoires."
        elif password != confirm_password:
            erreur = "Les mots de passe ne correspondent pas."
        elif User.objects.filter(username=username).exists():
            erreur = "Nom d'utilisateur déjà utilisé."
        elif User.objects.filter(email=email).exists():
            erreur = "Email déjà utilisé."
        else:
            User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=prenom,
                last_name=nom,
            )
            return redirect('login')

    return render(request, 'studia_app/register.html', {'erreur': erreur})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def dashboard_view(request):
    return render(request, 'studia_app/dashboard.html', {'matieres': MATIERES})


@login_required(login_url='login')
def chat_view(request, matiere):
    matiere_info = MATIERES.get(matiere)
    if not matiere_info:
        return redirect('dashboard')

    conversation, _ = Conversation.objects.get_or_create(
        utilisateur=request.user,
        matiere=matiere,
    )
    messages_db = conversation.messages.all()
    historique = [{'role': m.role, 'content': m.contenu} for m in messages_db]

    return render(request, 'studia_app/chat.html', {
        'matiere': matiere,
        'matiere_info': matiere_info,
        'historique': historique,
        'cours_nom': conversation.cours_nom,
    })


@login_required(login_url='login')
@require_POST
def upload_cours_view(request, matiere):
    matiere_info = MATIERES.get(matiere)
    if not matiere_info:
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
        doc = fitz.open(stream=fichier.read(), filetype='pdf')
        for page in doc:
            texte += page.get_text()
        doc.close()
    elif nom.endswith('.txt'):
        texte = fichier.read().decode('utf-8', errors='ignore')
    else:
        return JsonResponse({'error': 'Format non supporté. Utilise un PDF ou un fichier .txt'}, status=400)

    texte = texte.strip()
    if not texte:
        return JsonResponse({'error': 'Le fichier semble vide ou illisible'}, status=400)

    conversation, _ = Conversation.objects.get_or_create(
        utilisateur=request.user,
        matiere=matiere,
    )
    conversation.cours_nom = fichier.name
    conversation.cours_texte = texte[:30000]
    conversation.save()

    return JsonResponse({'ok': True, 'nom': fichier.name})


@login_required(login_url='login')
@require_POST
def retirer_cours_view(request, matiere):
    Conversation.objects.filter(utilisateur=request.user, matiere=matiere).update(
        cours_nom=None,
        cours_texte=None,
    )
    return JsonResponse({'ok': True})


@login_required(login_url='login')
@require_POST
def chat_message_view(request, matiere):
    matiere_info = MATIERES.get(matiere)
    if not matiere_info:
        return JsonResponse({'error': 'Matière inconnue'}, status=404)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Requête invalide'}, status=400)

    if not user_message:
        return JsonResponse({'error': 'Message vide'}, status=400)

    conversation, _ = Conversation.objects.get_or_create(
        utilisateur=request.user,
        matiere=matiere,
    )

    system_prompt = f"""Tu es Studia, un assistant pédagogique bienveillant spécialisé en {matiere_info['nom']}.
Tu aides {request.user.first_name} à comprendre ses cours et devoirs, SANS faire le travail à sa place.

RÈGLES IMPORTANTES :
- Ne donne JAMAIS la réponse finale directement. Guide étape par étape.
- Pose des questions pour comprendre où l'élève est bloqué avant de répondre.
- Explique les concepts, donne des pistes, décompose le problème en sous-étapes.
- Si on te demande de faire le devoir à la place de l'élève, refuse poliment et propose de le guider.
- Reste UNIQUEMENT dans le domaine de la {matiere_info['nom']}. Si la question est hors sujet scolaire, recentre doucement.
- Parle toujours en français, avec un ton encourageant et pédagogique.
- Sois concis. Évite les longues réponses, préfère le dialogue progressif."""

    if conversation.cours_texte:
        system_prompt += f"""

L'élève a partagé son cours "{conversation.cours_nom}". Base tes réponses sur ce cours en priorité :
---
{conversation.cours_texte}
---
Si la question porte sur quelque chose absent du cours, dis-le clairement."""

    messages_db = list(conversation.messages.order_by('created_at')[-20:])
    messages = [{'role': 'system', 'content': system_prompt}]
    for m in messages_db:
        messages.append({'role': m.role, 'content': m.contenu})
    messages.append({'role': 'user', 'content': user_message})

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)
        completion = client.chat.completions.create(
            model='llama-3.3-70b-versatile',
            messages=messages,
        )
        ai_response = completion.choices[0].message.content

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'error': f'Erreur IA : {str(e)}'}, status=500)

    Message.objects.create(conversation=conversation, role='user', contenu=user_message)
    Message.objects.create(conversation=conversation, role='assistant', contenu=ai_response)
    conversation.save()

    return JsonResponse({'response': ai_response})

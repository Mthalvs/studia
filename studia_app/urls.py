from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('decouvrir/', views.discover, name='discover'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('profil/', views.profil_view, name='profil'),
    path('profil/supprimer/', views.supprimer_compte_view, name='supprimer_compte'),
    path('mentions-legales/', views.mentions_legales, name='mentions_legales'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('matiere/ajouter/', views.ajouter_matiere_view, name='ajouter_matiere'),
    path('matiere/<str:matiere>/supprimer/', views.supprimer_matiere_view, name='supprimer_matiere'),
    path('chat/<str:matiere>/', views.chat_view, name='chat'),
    path('chat/<str:matiere>/message/', views.chat_message_view, name='chat_message'),
    path('chat/<str:matiere>/cours/', views.upload_cours_view, name='upload_cours'),
    path('chat/<str:matiere>/cours/retirer/', views.retirer_cours_view, name='retirer_cours'),
]

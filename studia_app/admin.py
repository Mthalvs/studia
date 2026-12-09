from django.contrib import admin

from .models import Conversation, Matiere, Message


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ('slug', 'nom', 'utilisateur')
    list_filter = ('utilisateur',)


admin.site.register(Conversation)
admin.site.register(Message)

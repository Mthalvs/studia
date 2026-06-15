from django.contrib import admin
from .models import Matiere, Conversation, Message

# Register your models here.

admin.site.register(Matiere)
admin.site.register(Conversation)
admin.site.register(Message)


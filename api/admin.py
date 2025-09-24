from django.contrib import admin

from .models import Token


class TokenAdmin(admin.ModelAdmin):
    list_display = ("user", "token")
    list_filter = ("user",)
    search_fields = ("user",)


admin.site.register(Token, TokenAdmin)

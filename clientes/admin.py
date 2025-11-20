from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'telefone', 'cpf_cnpj', 'data_cadastro')
    search_fields = ('nome', 'email', 'cpf_cnpj')
    list_filter = ('data_cadastro',)
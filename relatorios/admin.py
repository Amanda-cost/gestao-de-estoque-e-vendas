# relatorios/admin.py
from django.contrib import admin
from .models import Conta

class ContaAdmin(admin.ModelAdmin):
    """
    Configuração do painel de administração para o modelo Conta (Contas a Pagar/Receber).
    """
    
    # Campos que serão exibidos na listagem (tabela)
    list_display = (
        'id', 
        'tipo', 
        'descricao', 
        'valor', 
        'data_vencimento', 
        'status', 
        'data_registro',
        'funcionario_responsavel'
    )
    
    # Campos pelos quais será possível pesquisar
    search_fields = ('descricao', 'id')
    
    # Filtros laterais para facilitar a navegação e o controle
    list_filter = ('tipo', 'status', 'data_vencimento', 'funcionario')
    
    # Campos que podem ser editados diretamente na lista
    list_editable = ('status', 'data_vencimento')
    
    # Ordem padrão da listagem
    ordering = ('status', 'data_vencimento')
    
    # Configurações do formulário de edição/criação
    fieldsets = (
        (None, {
            'fields': ('tipo', 'descricao', 'valor'),
        }),
        ('Datas e Status', {
            'fields': ('data_vencimento', 'status'),
        }),
        ('Informações do Sistema', {
            # O campo 'funcionario' é preenchido automaticamente pela view,
            # mas podemos exibi-lo aqui como somente leitura.
            'fields': ('funcionario', 'data_registro'),
            'classes': ('collapse',), # Opcional: esconde por padrão
        }),
    )
    
    # Define quais campos são somente leitura no formulário
    readonly_fields = ('data_registro', 'funcionario')
    
    # Adiciona a coluna do nome de usuário do funcionário
    def funcionario_responsavel(self, obj):
        if obj.funcionario:
            return obj.funcionario.username
        return "N/A"
    funcionario_responsavel.short_description = "Responsável"

# Registra o modelo Conta com a configuração personalizada
admin.site.register(Conta, ContaAdmin)
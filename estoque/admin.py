# estoque/admin.py

from django.contrib import admin
from .models import Produto, MovimentoEstoque

# --- Registro de Produtos ---

class ProdutoAdmin(admin.ModelAdmin):
    # Campos que serão exibidos na lista (tabela) de Produtos
    list_display = (
        'nome', 
        'sku', 
        'quantidade', 
        'estoque_minimo', 
        'preco_venda', 
        'alerta_estoque'
    )
    
    # Campos pelos quais será possível pesquisar
    search_fields = ('nome', 'sku', 'categoria')
    
    # Filtros laterais para facilitar a navegação
    list_filter = ('categoria', 'estoque_minimo')

    # Campo de alerta para indicar se o produto está abaixo do estoque mínimo
    list_editable = ('quantidade', 'estoque_minimo', 'preco_venda') 
    
    # Personaliza a cor da linha na listagem se houver alerta
    def alerta_estoque(self, obj):
        return obj.alerta_estoque
    alerta_estoque.boolean = True # Transforma o valor booleano em um ícone
    alerta_estoque.short_description = "Alerta Mínimo"

# --- Registro de Movimento de Estoque ---

class MovimentoEstoqueAdmin(admin.ModelAdmin):
    list_display = (
        'produto', 
        'tipo', 
        'quantidade', 
        'data_movimento', 
        'funcionario'
    )
    list_filter = ('tipo', 'data_movimento', 'funcionario')
    search_fields = ('produto__nome', 'produto__sku')

# --- Registro dos Modelos ---

admin.site.register(Produto, ProdutoAdmin)
admin.site.register(MovimentoEstoque, MovimentoEstoqueAdmin)
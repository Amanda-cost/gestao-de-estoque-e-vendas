# vendas/admin.py
from django.contrib import admin
from .models import Venda, ItemVenda

class ItemVendaInline(admin.TabularInline):
    """
    Permite adicionar/editar ItensVenda diretamente 
    dentro do formulário da Venda (no admin).
    """
    model = ItemVenda
    extra = 1 # Começa com 1 formulário de item vazio
    autocomplete_fields = ['produto'] # Usa busca para produtos

class VendaAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'vendedor', 'data_venda', 'valor_total')
    list_filter = ('data_venda', 'vendedor')
    search_fields = ('cliente', 'id')
    inlines = [ItemVendaInline] # Adiciona os itens dentro da Venda

admin.site.register(Venda, VendaAdmin)
admin.site.register(ItemVenda) # Opcional, para debug
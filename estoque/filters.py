# estoque/filters.py
import django_filters
from django import forms
from django.db import models # NOVO IMPORT: Necessário para a consulta Q
from .models import Produto, MovimentoEstoque

# --- Filtro para a Lista Principal de Produtos (Pesquisa Rápida) ---
class ProdutoFilter(django_filters.FilterSet):
    # Filtro de pesquisa de texto por Nome OU SKU
    search = django_filters.CharFilter(
        method='filter_by_name_or_sku',
        label='Buscar por Nome ou SKU',
        widget=forms.TextInput(attrs={'placeholder': 'Digite o nome ou SKU...'})
    )

    class Meta:
        model = Produto
        fields = ['search']

    # Lógica customizada para buscar em dois campos (Nome OU SKU)
    def filter_by_name_or_sku(self, queryset, name, value):
        if value:
            # Consulta Q: Retorna produtos onde o nome OU SKU contém o valor
            return queryset.filter(
                models.Q(nome__icontains=value) | 
                models.Q(sku__icontains=value)
            )
        return queryset


# --- Filtro para a Lista de Movimentos (Auditoria) ---
class MovimentoEstoqueFilter(django_filters.FilterSet):
    # Filtro por Produto (Permite buscar pelo nome ou ID do produto)
    produto = django_filters.ModelChoiceFilter(
        field_name='produto__nome', 
        queryset=MovimentoEstoque.objects.values_list('produto__nome', flat=True).distinct(),
        label='Produto',
        empty_label='Todos os Produtos'
    )
    
    # Filtro por Tipo de Movimento (ENTRADA ou SAÍDA)
    tipo = django_filters.ChoiceFilter(
        field_name='tipo',
        choices=MovimentoEstoque.TIPO_MOVIMENTO_CHOICES,
        empty_label='Todos os Tipos'
    )

    # Filtro por Data Inicial
    data_movimento_min = django_filters.DateFilter(
        field_name='data_movimento', 
        lookup_expr='date__gte', 
        label='Data Inicial',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    # Filtro por Data Final
    data_movimento_max = django_filters.DateFilter(
        field_name='data_movimento', 
        lookup_expr='date__lte', 
        label='Data Final',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = MovimentoEstoque
        fields = ['produto', 'tipo', 'data_movimento_min', 'data_movimento_max']
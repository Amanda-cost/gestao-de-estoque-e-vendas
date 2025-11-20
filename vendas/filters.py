# vendas/filters.py
import django_filters
from django import forms 
from .models import Venda
from clientes.models import Cliente # Importa o modelo Cliente
from django.contrib.auth import get_user_model # Importa o modelo User (Vendedor)

User = get_user_model()

class VendaFilter(django_filters.FilterSet):
    
    # 1. Filtro por Cliente: Lista apenas os clientes que têm vendas registradas (Corrigindo a duplicação)
    cliente = django_filters.ModelChoiceFilter(
        # Filtra na tabela Cliente, pegando apenas aqueles que têm pelo menos uma venda (venda__isnull=False)
        queryset=Cliente.objects.filter(venda__isnull=False).distinct(),
        label='Cliente',
        empty_label='Todos os Clientes'
    )
    
    # 2. Filtro por Vendedor: Lista apenas os usuários que registraram vendas
    vendedor = django_filters.ModelChoiceFilter(
        # Filtra na tabela User, pegando apenas os usuários que fizeram alguma venda
        queryset=User.objects.filter(venda__isnull=False).distinct(),
        label='Vendedor',
        empty_label='Todos os Vendedores'
    )

    # 3. Filtro por Data Inicial 
    data_venda_min = django_filters.DateFilter(
        field_name='data_venda', 
        lookup_expr='date__gte', 
        label='Data Inicial',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    # 4. Filtro por Data Final
    data_venda_max = django_filters.DateFilter(
        field_name='data_venda', 
        lookup_expr='date__lte', 
        label='Data Final',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    
    class Meta:
        model = Venda
        # Definimos os campos de filtro aqui
        fields = ['cliente', 'vendedor', 'data_venda_min', 'data_venda_max']
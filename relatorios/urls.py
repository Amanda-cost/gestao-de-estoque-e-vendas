# relatorios/urls.py
from django.urls import path
from .views import (
    FluxoCaixaView, 
    ContaListView, 
    ContaCreateView, 
    ContaUpdateView, 
    ContaDeleteView, 
) 

app_name = 'relatorios'

urlpatterns = [
    # Rota para o Fluxo de Caixa (Financeiro)
    path('financeiro/', FluxoCaixaView.as_view(), name='fluxo_caixa'),
    
    # --- ROTAS DE GERENCIAMENTO DE CONTAS ---
    path('financeiro/contas/', ContaListView.as_view(), name='lista_contas'),
    path('financeiro/contas/adicionar/', ContaCreateView.as_view(), name='adicionar_conta'),
    path('financeiro/contas/<int:pk>/editar/', ContaUpdateView.as_view(), name='editar_conta'),
    path('financeiro/contas/<int:pk>/deletar/', ContaDeleteView.as_view(), name='deletar_conta'),
]
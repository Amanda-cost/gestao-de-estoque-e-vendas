# vendas/urls.py
from django.urls import path
from . import views
# Importar as novas views
from .views import VendaListView, VendaCreateView, VendaUpdateView

app_name = 'vendas'

urlpatterns = [
    # Rota para a lista de vendas (ex: /vendas/)
    path('', views.VendaListView.as_view(), name='lista_vendas'),
    
    # Rota para Adicionar Nova Venda (Passo 1)
    path('adicionar/', VendaCreateView.as_view(), name='adicionar_venda'),
    
    # Rota para Editar Venda (Adicionar Itens)
    path('<int:pk>/editar/', VendaUpdateView.as_view(), name='editar_venda'),
    
    # A rota de deleção será feita via Admin por ser uma ação sensível
    # path('<int:pk>/deletar/', VendaDeleteView.as_view(), name='deletar_venda'),
]
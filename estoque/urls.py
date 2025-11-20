# estoque/urls.py
from django.urls import path
from . import views

app_name = 'estoque'

urlpatterns = [
    # URLs de PRODUTOS
    path('', views.ProdutoListView.as_view(), name='lista_produtos'),
    path('adicionar/', views.ProdutoCreateView.as_view(), name='adicionar_produto'),
    path('editar/<int:pk>/', views.ProdutoUpdateView.as_view(), name='editar_produto'),
    
    # NOVAS URLs de MOVIMENTAÇÃO DE ESTOQUE (AUDITORIA)
    path('movimentos/', views.MovimentoEstoqueListView.as_view(), name='lista_movimentos'),
    path('movimentos/ajustar/', views.MovimentoEstoqueCreateView.as_view(), name='ajustar_estoque'),
]
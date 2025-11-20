# clientes/urls.py
from django.urls import path
from .views import (
    ClienteListView,
    ClienteCreateView,
    ClienteUpdateView,
    ClienteDeleteView,
)

app_name = 'clientes'

urlpatterns = [
    path('', ClienteListView.as_view(), name='lista_clientes'),
    path('adicionar/', ClienteCreateView.as_view(), name='adicionar_cliente'),
    path('<int:pk>/editar/', ClienteUpdateView.as_view(), name='editar_cliente'),
    path('<int:pk>/deletar/', ClienteDeleteView.as_view(), name='deletar_cliente'),
]
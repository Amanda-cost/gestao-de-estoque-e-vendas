# funcionarios/urls.py
from django.urls import path
from .views import FuncionariosListView

app_name = 'funcionarios'

urlpatterns = [
    # Rota para listar os funcionários (ex: /funcionarios/)
    path('', FuncionariosListView.as_view(), name='lista_funcionarios'),
]
"""
URL configuration for project_manager project.
"""
from django.contrib import admin
from django.urls import path, include

from relatorios.views import dashboard_view
# O cache_page e CACHE_TIME foram removidos dos imports

urlpatterns = [
    path('admin/', admin.site.urls),
    path('contas/', include('django.contrib.auth.urls')),
    
    # 1. Carrega TODAS as URLs de relatorios (fluxo_caixa, etc.)
    path('', include('relatorios.urls')),
    
    # 2. SOBRESCREVE a rota raiz com o DASHBOARD (SEM CACHE)
    path('', dashboard_view, name='dashboard_home'), 
    
    # --- 3. MÓDULOS RESTANTES ---
    path('clientes/', include('clientes.urls')),
    path('estoque/', include('estoque.urls')),
    path('vendas/', include('vendas.urls')),
    path('funcionarios/', include('funcionarios.urls')), 
]
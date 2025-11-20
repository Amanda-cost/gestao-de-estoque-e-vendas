# estoque/views.py
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.db import transaction
from .models import Produto, MovimentoEstoque
from .forms import ProdutoForm, MovimentoEstoqueForm 
from .filters import MovimentoEstoqueFilter, ProdutoFilter # IMPORTADO PARA FILTRAGEM DE PRODUTOS

# =======================================================================
# VIEWS DE PRODUTO 
# =======================================================================

class ProdutoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Produto
    template_name = 'estoque/produto_list.html'
    context_object_name = 'produtos'
    ordering = ['nome']
    paginate_by = 10 
    permission_required = 'estoque.view_produto'

    # NOVO: Adiciona a lógica de filtro de pesquisa rápida (Nome/SKU)
    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = ProdutoFilter(self.request.GET, queryset=queryset) # <-- USA ProdutoFilter
        return self.filterset.qs
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Passa o objeto de filtro para o template
        context['filter'] = self.filterset
        return context

class ProdutoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Produto
    form_class = ProdutoForm # Usa o formulário completo (incluindo quantidade)
    template_name = 'estoque/produto_form.html'
    success_url = reverse_lazy('estoque:lista_produtos')
    permission_required = 'estoque.add_produto'

class ProdutoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Produto
    # Removido form_class para evitar o erro ImproperlyConfigured
    template_name = 'estoque/produto_form.html'
    success_url = reverse_lazy('estoque:lista_produtos')
    permission_required = 'estoque.change_produto'
    
    # Lista 'fields' para excluir a 'quantidade' da edição (Qtd. só pode ser alterada via Auditoria)
    fields = [
        'nome', 'sku', 'categoria', 
        'estoque_minimo', 'preco_custo', 'preco_venda'
    ]
    
    # Adiciona a Qtd. Atual para ser exibida como leitura no template de edição
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['quantidade_atual'] = self.object.quantidade
        return context

# =======================================================================
# VIEWS DE MOVIMENTAÇÃO DE ESTOQUE (AUDITORIA COM FILTRO)
# =======================================================================

class MovimentoEstoqueListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = MovimentoEstoque
    template_name = 'estoque/movimento_list.html'
    context_object_name = 'movimentos'
    ordering = ['-data_movimento']
    paginate_by = 15 
    
    def test_func(self):
        return self.request.user.is_superuser
    
    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = MovimentoEstoqueFilter(self.request.GET, queryset=queryset)
        return self.filterset.qs
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class MovimentoEstoqueCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = MovimentoEstoque
    form_class = MovimentoEstoqueForm
    template_name = 'estoque/movimento_form.html'
    success_url = reverse_lazy('estoque:lista_movimentos')
    
    def test_func(self):
        return self.request.user.is_superuser
        
    def form_valid(self, form):
        form.instance.funcionario = self.request.user
        
        with transaction.atomic():
            movimento = form.save(commit=False)
            produto = movimento.produto
            
            if movimento.tipo == 'ENTRADA':
                produto.quantidade += movimento.quantidade
            elif movimento.tipo == 'SAIDA':
                if produto.quantidade < movimento.quantidade:
                    form.add_error('quantidade', f"Estoque insuficiente para a saída. Disponível: {produto.quantidade}")
                    return self.form_invalid(form)
                produto.quantidade -= movimento.quantidade
            
            produto.save()
            movimento.save()
            
        return redirect(self.success_url)
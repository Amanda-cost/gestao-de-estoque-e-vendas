# vendas/views.py
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin 
from .models import Venda, ItemVenda
from .forms import VendaForm, ItemVendaFormSet
from .filters import VendaFilter # IMPORTANTE: NOVO IMPORT PARA FILTROS

# --- 1. View de Listagem (R - Read) - AGORA COM FILTRO ---
class VendaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Venda
    template_name = 'vendas/venda_list.html' 
    context_object_name = 'vendas'
    ordering = ['-data_venda'] 
    paginate_by = 10
    permission_required = 'vendas.view_venda'
    
    # NOVO: Adiciona a lógica de filtro
    def get_queryset(self):
        queryset = super().get_queryset()
        # Inicializa o filtro com os parâmetros da requisição (self.request.GET)
        self.filterset = VendaFilter(self.request.GET, queryset=queryset)
        return self.filterset.qs
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Passa o objeto de filtro (VendaFilter) para o template
        context['filter'] = self.filterset
        return context

# --- 2. View de Criação (C - Create) ---
class VendaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Venda
    form_class = VendaForm 
    template_name = 'vendas/venda_form.html'
    permission_required = 'vendas.add_venda'
    
    def form_valid(self, form):
        form.instance.vendedor = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('vendas:editar_venda', kwargs={'pk': self.object.pk})

# --- 3. View de Edição (U - Update) - RESTRITA AO CRIADOR OU SUPERUSER ---
class VendaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Venda
    form_class = VendaForm
    template_name = 'vendas/venda_form_update.html' 
    success_url = reverse_lazy('vendas:lista_vendas')
    permission_required = 'vendas.change_venda'

    def test_func(self):
        # Permite a edição se o usuário for o vendedor OU for superusuário
        self.object = self.get_object() 
        return self.object.vendedor == self.request.user or self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        """Adiciona o formset (formulário de itens) ao contexto."""
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['item_formset'] = ItemVendaFormSet(self.request.POST, instance=self.object)
        else:
            data['item_formset'] = ItemVendaFormSet(instance=self.object)
        return data

    def form_valid(self, form):
        """Salva o formulário principal (Venda) E o formset (Itens)."""
        context = self.get_context_data()
        item_formset = context['item_formset']
        
        self.object = form.save()
        
        if item_formset.is_valid():
            item_formset.instance = self.object 
            item_formset.save()
            
            self.object.recalcular_valor_total() 
            
            return super().form_valid(form)
        else:
            return self.render_to_response(self.get_context_data(form=form))
# clientes/views.py - CÓDIGO FINAL COM O FORMULÁRIO INSERIDO

from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django import forms # Importa o módulo forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout 
from .models import Cliente # Importa o modelo Cliente

# ======================================================================
# 1. DEFINIÇÃO DO FORMULÁRIO (Movido para aqui para resolver a importação)
# ======================================================================

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'email', 'telefone', 'cpf_cnpj']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'nome',
            'email',
            'telefone',
            'cpf_cnpj',
        )

# ======================================================================
# 2. VIEWS (que agora usam o ClienteForm interno)
# ======================================================================

# O CRUD de clientes é considerado uma função administrativa
class ClienteListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Cliente
    template_name = 'clientes/cliente_list.html'
    context_object_name = 'clientes'
    ordering = ['nome']
    paginate_by = 15
    
    def test_func(self):
        return self.request.user.is_superuser

class ClienteCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Cliente
    # Usa o formulário definido acima
    form_class = ClienteForm 
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes:lista_clientes')
    
    def test_func(self):
        return self.request.user.is_superuser

class ClienteUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes:lista_clientes')

    def test_func(self):
        return self.request.user.is_superuser

class ClienteDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Cliente
    template_name = 'clientes/cliente_confirm_delete.html'
    success_url = reverse_lazy('clientes:lista_clientes')

    def test_func(self):
        return self.request.user.is_superuser
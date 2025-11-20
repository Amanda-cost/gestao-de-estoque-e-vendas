# funcionarios/views.py
from django.views.generic import ListView
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

User = get_user_model()

class FuncionariosListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """
    Lista todos os usuários/funcionários do sistema.
    Acesso restrito apenas a Superusuários.
    """
    model = User
    template_name = 'funcionarios/funcionario_list.html'
    context_object_name = 'funcionarios'
    ordering = ['username']
    paginate_by = 10
    
    # Restringe o acesso apenas a Superusuários
    def test_func(self):
        return self.request.user.is_superuser
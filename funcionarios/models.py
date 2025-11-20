# funcionarios/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

# Este modelo pode ser usado futuramente para armazenar informações
# adicionais sobre o funcionário, como salário ou cargo.
class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cargo = models.CharField(max_length=100, default='Vendedor')
    
    def __str__(self):
        return self.user.username
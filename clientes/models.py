# clientes/models.py
from django.db import models

class Cliente(models.Model):
    nome = models.CharField(max_length=150, verbose_name="Nome Completo")
    email = models.EmailField(max_length=100, unique=True, blank=True, null=True, verbose_name="E-mail")
    telefone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefone/WhatsApp")
    cpf_cnpj = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name="CPF/CNPJ")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['nome']

    def __str__(self):
        return self.nome
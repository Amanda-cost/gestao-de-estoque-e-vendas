# relatorios/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Conta(models.Model):
    """
    Representa uma transação financeira de Contas a Pagar (Saída) ou Contas a Receber (Entrada)
    que não estão diretamente ligadas às Vendas/Estoque.
    """
    TIPO_CHOICES = (
        ('ENTRADA', 'Entrada (Conta a Receber)'),
        ('SAIDA', 'Saída (Conta a Pagar)'),
    )
    STATUS_CHOICES = (
        ('PENDENTE', 'Pendente'),
        ('PAGO', 'Pago/Recebido'),
    )
    # NOVO: Categorias de despesas
    CATEGORIA_CHOICES = (
        ('ALUG', 'Aluguel'),
        ('SALA', 'Salários'),
        ('IMPO', 'Impostos/Taxas'),
        ('ADVE', 'Marketing/Publicidade'),
        ('UTI', 'Utilidades (Água, Luz, Internet)'),
        ('OUT', 'Outros Gastos'),
    )

    tipo = models.CharField(max_length=7, choices=TIPO_CHOICES, verbose_name="Tipo de Transação")
    descricao = models.CharField(max_length=255, verbose_name="Descrição")
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor")
    data_vencimento = models.DateField(verbose_name="Data de Vencimento")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    data_registro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Registro")
    funcionario = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Registrado por")
    
    # NOVO CAMPO:
    categoria = models.CharField(max_length=4, choices=CATEGORIA_CHOICES, default='OUT', verbose_name="Categoria Financeira")


    class Meta:
        verbose_name = "Conta Financeira"
        verbose_name_plural = "Contas Financeiras"
        ordering = ['data_vencimento', 'status']

    def __str__(self):
        return f"{self.descricao} ({self.tipo}) - R$ {self.valor}"
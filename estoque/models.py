# estoque/models.py
from django.db import models
from django.contrib.auth import get_user_model
# Usaremos o modelo de usuário padrão do Django para referenciar o funcionário
User = get_user_model() 


# --- Models do App ESTOQUE ---

class Produto(models.Model):
    """
    Define a estrutura de um Produto no sistema.
    Inclui campos essenciais para controle de estoque e precificação.
    """
    
    # Constantes para as opções de categoria
    CATEGORIA_CHOICES = (
        ('ELE', 'Eletrônicos'),
        ('VES', 'Vestuário'),
        ('ALI', 'Alimentos'),
        ('SER', 'Serviços'), # Embora serviços não tenham estoque físico, útil para vendas
        ('OUT', 'Outros'),
    )

    nome = models.CharField(
        max_length=150, 
        verbose_name="Nome do Produto"
    )
    sku = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="SKU (Código de Barras/Referência)"
    )
    categoria = models.CharField(
        max_length=3, 
        choices=CATEGORIA_CHOICES, 
        default='OUT',
        verbose_name="Categoria"
    )
    
    # Controle de Estoque
    quantidade = models.IntegerField(
        default=0, 
        verbose_name="Quantidade Atual"
    )
    estoque_minimo = models.IntegerField(
        default=5, 
        verbose_name="Estoque Mínimo para Alerta"
    )
    
    # Precificação
    preco_custo = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Preço de Custo (Compra)"
    )
    preco_venda = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name="Preço de Venda"
    )

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        
    def __str__(self):
        return self.nome

    @property
    def alerta_estoque(self):
        """Propriedade para verificar se o estoque está abaixo do nível mínimo."""
        return self.quantidade <= self.estoque_minimo

    def calcular_lucro_unitario(self):
        """Calcula o lucro que a venda de uma unidade gera."""
        if self.preco_custo is not None:
            return self.preco_venda - self.preco_custo
        return self.preco_venda # Retorna o preço de venda se o custo for desconhecido

# Modelo para registrar Entradas e Saídas (Movimentações)
class MovimentoEstoque(models.Model):
    """
    Registra entradas (compras/ajustes) e saídas (baixas/ajustes) no estoque.
    """
    
    TIPO_MOVIMENTO_CHOICES = (
        ('ENTRADA', 'Entrada (Compra/Ajuste Positivo)'),
        ('SAIDA', 'Saída (Baixa/Perda/Ajuste Negativo)'),
    )
    
    produto = models.ForeignKey(
        Produto, 
        on_delete=models.CASCADE, 
        related_name='movimentos'
    )
    tipo = models.CharField(
        max_length=7, 
        choices=TIPO_MOVIMENTO_CHOICES,
        verbose_name="Tipo de Movimento"
    )
    quantidade = models.IntegerField(
        verbose_name="Quantidade Movimentada"
    )
    data_movimento = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Data/Hora do Movimento"
    )
    descricao = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Observações (Motivo)"
    )
    funcionario = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        verbose_name="Funcionário Responsável"
    )

    class Meta:
        verbose_name = "Movimento de Estoque"
        verbose_name_plural = "Movimentos de Estoque"
        ordering = ['-data_movimento']

    def __str__(self):
        return f"{self.tipo} de {self.quantidade} unidades de {self.produto.nome}"
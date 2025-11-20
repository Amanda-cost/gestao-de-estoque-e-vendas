# vendas/models.py
from django.db import models
from django.contrib.auth import get_user_model
from estoque.models import Produto 
from django.db import transaction 
from clientes.models import Cliente 

User = get_user_model()

class Venda(models.Model):
    data_venda = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Data da Venda"
    )
    cliente = models.ForeignKey(
        Cliente, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name="Cliente"
    )
    vendedor = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        verbose_name="Vendedor (Funcionário)"
    )
    valor_total = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00,
        verbose_name="Valor Total da Venda"
    )
    
    class Meta:
        verbose_name = "Venda"
        verbose_name_plural = "Vendas"
        ordering = ['-data_venda']

    def __str__(self):
        cliente_str = str(self.cliente) if self.cliente else "Anônimo"
        return f"Venda #{self.pk} - Cliente: {cliente_str} - Total: R$ {self.valor_total}"

    def recalcular_valor_total(self):
        with transaction.atomic():
            total = self.itens.aggregate(
                total_venda=models.Sum(models.F('quantidade') * models.F('preco_unitario'))
            )['total_venda']
            
            self.valor_total = total if total is not None else 0.00
            self.save(update_fields=['valor_total'])


class ItemVenda(models.Model):
    venda = models.ForeignKey(
        Venda, on_delete=models.CASCADE, related_name='itens', verbose_name="Venda"
    )
    produto = models.ForeignKey(
        Produto, on_delete=models.PROTECT, verbose_name="Produto"
    )
    quantidade = models.IntegerField(
        verbose_name="Quantidade Vendida"
    )
    preco_unitario = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, verbose_name="Preço Unitário (no momento da venda)"
    )
    
    # CRUCIAL: Atributo para armazenar a quantidade original carregada do DB
    _loaded_quantidade = 0 

    class Meta:
        verbose_name = "Item da Venda"
        verbose_name_plural = "Itens da Venda"
        unique_together = ('venda', 'produto') 

    def __str__(self):
        return f"{self.quantidade}x {self.produto.nome} na Venda #{self.venda.pk}"

    def get_subtotal(self):
        return self.quantidade * self.preco_unitario
    
    # NOVO MÉTODO: Captura o valor da quantidade quando o objeto é lido do banco
    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values)
        if 'quantidade' in field_names:
            instance._loaded_quantidade = values[field_names.index('quantidade')]
        return instance

    def save(self, *args, **kwargs):
        """
        Ao salvar um ItemVenda:
        1. Define o preço unitário automaticamente.
        2. Atualiza (dá baixa) no estoque do Produto.
        """
        # 1. Define o preço unitário
        if not self.pk or not self.preco_unitario:
            self.preco_unitario = self.produto.preco_venda 
        
        # 2. LÓGICA DE BAIXA DE ESTOQUE E VALIDAÇÃO
        with transaction.atomic():
            produto = self.produto
            produto.refresh_from_db() # Garante a quantidade mais atualizada
            
            # Se o item é novo, a quantidade original é 0. Se é existente, usa o valor do DB.
            quantidade_original = self._loaded_quantidade if self.pk else 0
            
            # Calcula a diferença (o quanto o estoque mudou: novo - original)
            diferenca_quantidade = self.quantidade - quantidade_original
            
            # Validação: Só verifica estoque se for uma VENDA (diferenca_quantidade > 0)
            if diferenca_quantidade > 0:
                if produto.quantidade < diferenca_quantidade:
                    # Falha no teste test_previne_estoque_negativo
                    raise ValueError(
                        f"Estoque insuficiente para '{produto.nome}'. "
                        f"Restam apenas {produto.quantidade} unidades."
                    )
            
            # Deduz ou adiciona a diferença ao estoque
            produto.quantidade -= diferenca_quantidade
            
            # Salva o Produto (atualiza o estoque)
            produto.save(update_fields=['quantidade'])
            
            # Salva o ItemVenda
            super().save(*args, **kwargs)

            # Atualiza o valor original para o novo valor, para futuras edições
            self._loaded_quantidade = self.quantidade

        # Após salvar o item, recalcula o total da Venda
        self.venda.recalcular_valor_total()

    def delete(self, *args, **kwargs):
        """
        Ao deletar um ItemVenda (cancelar item):
        1. Devolve o estoque ao Produto. (test_devolucao_estoque_apos_delete)
        2. Recalcula o total da Venda.
        """
        venda = self.venda
        produto = self.produto
        quantidade_a_devolver = self.quantidade

        with transaction.atomic():
            # Devolve o estoque
            produto.refresh_from_db() 
            produto.quantidade += quantidade_a_devolver
            produto.save(update_fields=['quantidade'])
            
            # Deleta o item
            super().delete(*args, **kwargs)
        
        # Recalcula o total da Venda
        venda.recalcular_valor_total()
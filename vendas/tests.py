# vendas/tests.py

from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from estoque.models import Produto
from vendas.models import Venda, ItemVenda

User = get_user_model()

# =======================================================================
# 1. SETUP INICIAL DE DADOS
# =======================================================================
class VendaLogicTestCase(TestCase):
    
    # Executado antes de cada método de teste
    def setUp(self):
        # Cria um usuário para ser o vendedor
        self.vendedor = User.objects.create_user(
            username='test_vendedor', 
            password='123'
        )
        
        # Cria um produto com estoque limitado
        self.produto_limitado = Produto.objects.create(
            nome="Laptop Teste",
            sku="LPT-101",
            quantidade=10, # ESTOQUE ATUAL: 10
            preco_custo=Decimal('500.00'),
            preco_venda=Decimal('1000.00')
        )

        # Cria uma venda base
        self.venda = Venda.objects.create(
            vendedor=self.vendedor,
            valor_total=Decimal('0.00')
        )

# =======================================================================
# 2. TESTES DE BAIXA DE ESTOQUE E INTEGRIDADE
# =======================================================================

    def test_baixa_estoque_sucesso(self):
        """Verifica se o estoque é reduzido corretamente após a venda."""
        
        ItemVenda.objects.create(
            venda=self.venda,
            produto=self.produto_limitado,
            quantidade=3, # Venda 3 unidades
        )
        
        # FORÇA A RECARGA DO OBJETO DO BANCO
        self.produto_limitado.refresh_from_db()
        
        # Estoque esperado: 10 - 3 = 7
        self.assertEqual(self.produto_limitado.quantidade, 7)
        self.venda.recalcular_valor_total()
        
        # Verifica se o valor total foi atualizado (3 * 1000.00 = 3000.00)
        self.assertEqual(self.venda.valor_total, Decimal('3000.00'))


    def test_previne_estoque_negativo(self):
        """
        Verifica se a venda falha (lanca ValueError) ao tentar vender
        mais do que a quantidade disponivel (10 unidades).
        """
        
        # Tentativa de venda maior que o estoque (12 > 10)
        with self.assertRaises(ValueError) as context:
            ItemVenda.objects.create(
                venda=self.venda,
                produto=self.produto_limitado,
                quantidade=12,
            )

        # Garante que o erro gerado menciona "Estoque insuficiente"
        self.assertIn("Estoque insuficiente", str(context.exception))
        
        # Garante que o estoque não foi alterado após a falha
        self.produto_limitado.refresh_from_db()
        self.assertEqual(self.produto_limitado.quantidade, 10)


    def test_devolucao_estoque_apos_delete(self):
        """Verifica se o estoque retorna ao ser deletado um ItemVenda."""
        
        # 1. Simula a venda inicial
        item = ItemVenda.objects.create(
            venda=self.venda,
            produto=self.produto_limitado,
            quantidade=5, # Estoque fica em 5
        )
        
        # FORÇA A RECARGA DO PRODUTO APÓS A VENDA
        self.produto_limitado.refresh_from_db()
        self.assertEqual(self.produto_limitado.quantidade, 5) # Verifica se a venda reduziu

        # 2. Deleta o item (deve devolver 5 unidades)
        item.delete()
        
        # 3. Verifica o estoque
        self.produto_limitado.refresh_from_db()
        # Estoque esperado: 10 (original) - 5 (venda) + 5 (devolucao) = 10
        self.assertEqual(self.produto_limitado.quantidade, 10)
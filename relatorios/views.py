# relatorios/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth
from django.urls import reverse_lazy
from django.views.generic import View, ListView, CreateView, UpdateView, DeleteView
from estoque.models import Produto
from vendas.models import ItemVenda, Venda
from .models import Conta
from .forms import ContaForm 
from datetime import timedelta
from django.utils import timezone
import json
from decimal import Decimal

# =======================================================================
# LÓGICA DO DASHBOARD (PÁGINA INICIAL) - CÁLCULOS FINAIS
# =======================================================================
@login_required
def dashboard_view(request):
    """
    Renderiza o Dashboard com dados reais e cálculos de performance.
    """
    
    # 1. PERÍODOS DE CÁLCULO
    hoje = timezone.now().date()
    trinta_dias_atras = hoje - timedelta(days=30)
    seis_meses_atras = hoje - timedelta(days=180)
    
    # 2. EXPRESSÃO DO CUSTO E LUCRO
    CMV_EXPRESSION = ExpressionWrapper(
        F('quantidade') * F('produto__preco_custo'), 
        output_field=DecimalField()
    )
    LUCRO_EXPRESSION = ExpressionWrapper(
        (F('quantidade') * F('preco_unitario')) - CMV_EXPRESSION,
        output_field=DecimalField()
    )

    # 3. CÁLCULOS DE PERFORMANCE (Últimos 30 dias)
    # Filtra ItemVenda cuja Venda (venda) tem data maior ou igual à 30 dias atrás
    vendas_30_dias = ItemVenda.objects.filter(
        venda__data_venda__date__gte=trinta_dias_atras
    ).aggregate(
        lucro=Sum(LUCRO_EXPRESSION),
    )
    
    lucro_data = vendas_30_dias['lucro'] or Decimal(0)
    
    # 4. RECEITA (Últimos 6 meses)
    # Filtra Venda cuja data é maior ou igual à 6 meses atrás
    receita_data = Venda.objects.filter(
        data_venda__date__gte=seis_meses_atras
    ).aggregate(
        receita=Sum('valor_total', output_field=DecimalField())
    )['receita'] or Decimal(0)
    
    # 5. Alertas de Estoque Mínimo
    alertas_estoque = Produto.objects.filter(
        quantidade__lte=F('estoque_minimo')
    ).count()

    # 6. DADOS PARA GRÁFICOS (6 meses)
    
    periodo = [hoje - timedelta(days=30 * i) for i in range(5, -1, -1)]
    meses_str = [m.strftime("%b/%y") for m in periodo]
    
    recebimentos_reais = [0.0] * 6
    gastos_reais = [0.0] * 6
    
    # 6.1 Recebimentos Reais (Vendas) e Gasto Reais (CMV)
    vendas_por_mes = ItemVenda.objects.filter(
        venda__data_venda__date__gte=seis_meses_atras
    ).annotate(
        mes=TruncMonth('venda__data_venda')
    ).values('mes').annotate(
        recebimento=Sum(F('quantidade') * F('preco_unitario')),
        gasto=Sum(CMV_EXPRESSION) 
    ).order_by('mes')

    vendas_map = {item['mes'].date(): item for item in vendas_por_mes}

    for i, data_referencia in enumerate(periodo):
        data_inicio_mes = data_referencia.replace(day=1)
        if data_inicio_mes in vendas_map:
            dados = vendas_map[data_inicio_mes]
            recebimentos_reais[i] = float(dados['recebimento'] or 0)
            gastos_reais[i] = float(dados['gasto'] or 0)
            
    # --- GRÁFICO 2: Distribuição por Categoria ---
    vendas_por_categoria = ItemVenda.objects.filter(
        venda__data_venda__date__gte=seis_meses_atras
    ).values(
        'produto__categoria'
    ).annotate(
        total_vendido=Sum('quantidade')
    ).order_by('-total_vendido')
    
    categorias = [dict(Produto.CATEGORIA_CHOICES)[v['produto__categoria']] for v in vendas_por_categoria]
    quantidades = [float(v['total_vendido']) for v in vendas_por_categoria]

    # --- GRÁFICO 3: Evolução do Valor Total do Estoque (Simulado) ---
    valor_estoque_mensal = [50000, 51000, 49000, 54000, 59000, 57000] 

    # 7. CONTEXTO FINAL
    contexto = {
        'lucro_30_dias': lucro_data,
        'alertas_estoque': alertas_estoque,
        'receita_seis_meses': receita_data,
        
        'meses': json.dumps(meses_str),
        'recebimentos': json.dumps(recebimentos_reais),
        'gastos': json.dumps(gastos_reais),
        'categorias': json.dumps(categorias),
        'quantidades': json.dumps(quantidades),
        'valor_estoque_mensal': json.dumps(valor_estoque_mensal),
    }

    return render(request, 'relatorios/dashboard.html', contexto)


# =======================================================================
# LÓGICA DO FLUXO DE CAIXA
# =======================================================================

class FluxoCaixaView(LoginRequiredMixin, UserPassesTestMixin, View):
    template_name = 'relatorios/fluxo_caixa.html'
    
    def test_func(self):
        return self.request.user.is_superuser
        
    def get(self, request, *args, **kwargs):
        
        # 1. Total de Entradas (Recebidas)
        entradas_vendas = Venda.objects.filter(data_venda__date__lte=timezone.now().date()).aggregate(
            total=Sum('valor_total')
        )['total'] or Decimal(0)
        
        entradas_contas = Conta.objects.filter(
            tipo='ENTRADA', status='PAGO'
        ).aggregate(
            total=Sum('valor')
        )['total'] or Decimal(0)

        total_entradas = entradas_vendas + entradas_contas

        # 2. Total de Saídas (Pagos - Contas Operacionais)
        saidas_contas = Conta.objects.filter(
            tipo='SAIDA', status='PAGO'
        ).aggregate(
            total=Sum('valor')
        )['total'] or Decimal(0)
        
        # 3. Dados para Gráfico de Despesas (Apenas Contas a Pagar Pagas)
        gastos_por_categoria = Conta.objects.filter(
            tipo='SAIDA', status='PAGO'
        ).values('categoria').annotate(
            total_gasto=Sum('valor')
        ).order_by('-total_gasto')
        
        categorias = [dict(Conta.CATEGORIA_CHOICES)[g['categoria']] for g in gastos_por_categoria]
        valores = [float(g['total_gasto']) for g in gastos_por_categoria]
        
        # 4. Contas Pendentes
        contas_pendentes = Conta.objects.filter(status='PENDENTE').order_by('data_vencimento')[:10]
        
        contexto = {
            'total_entradas': total_entradas,
            'total_saidas': saidas_contas * -1, 
            'contas_pendentes': contas_pendentes,
            
            # Dados do Gráfico
            'categorias_gastos': json.dumps(categorias),
            'valores_gastos': json.dumps(valores),
        }
        return render(request, self.template_name, contexto)


# =======================================================================
# LÓGICA DO CRUD DE CONTAS
# =======================================================================

class ContaListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Conta
    template_name = 'relatorios/conta_list.html'
    context_object_name = 'contas'
    paginate_by = 20
    
    def test_func(self):
        return self.request.user.is_superuser

class ContaCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Conta
    form_class = ContaForm
    template_name = 'relatorios/conta_form.html'
    success_url = reverse_lazy('relatorios:lista_contas')
    
    def test_func(self):
        return self.request.user.is_superuser
        
    def form_valid(self, form):
        form.instance.funcionario = self.request.user
        return super().form_valid(form)

class ContaUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Conta
    form_class = ContaForm
    template_name = 'relatorios/conta_form.html'
    success_url = reverse_lazy('relatorios:lista_contas')
    
    def test_func(self):
        return self.request.user.is_superuser

class ContaDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Conta
    template_name = 'relatorios/conta_confirm_delete.html'
    success_url = reverse_lazy('relatorios:lista_contas')
    
    def test_func(self):
        return self.request.user.is_superuser
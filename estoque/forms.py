# estoque/forms.py
from django import forms
from crispy_forms.helper import FormHelper # NOVO
from crispy_forms.layout import Layout # NOVO
from .models import Produto, MovimentoEstoque

# --- Formulário para CRIAR ou EDITAR PRODUTO ---
class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            'nome', 'sku', 'categoria', 'quantidade', 
            'estoque_minimo', 'preco_custo', 'preco_venda'
        ]

    # ADICIONADO: Crispy Forms Helper
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        # Define o layout para melhor espaçamento
        self.helper.layout = Layout(
            'nome',
            'sku',
            'categoria',
            'quantidade',
            'estoque_minimo',
            'preco_custo',
            'preco_venda',
        )


# --- Formulário para Movimentação de Estoque (Auditoria) ---
class MovimentoEstoqueForm(forms.ModelForm):
    class Meta:
        model = MovimentoEstoque
        fields = ['produto', 'tipo', 'quantidade', 'descricao']
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 3})
        }
    
    # ADICIONADO: Crispy Forms Helper
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        
    def clean_quantidade(self):
        quantidade = self.cleaned_data.get('quantidade')
        if quantidade <= 0:
            raise forms.ValidationError("A quantidade deve ser um número positivo.")
        return quantidade
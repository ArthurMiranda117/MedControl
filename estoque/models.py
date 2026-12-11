from datetime import date, timedelta
from django.db import models, transaction
from django.core.exceptions import ValidationError


class Medicamento(models.Model):
    nome = models.CharField(max_length=120, unique=True)
    principio_ativo = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.nome} ({self.principio_ativo})"

    @property
    def estoque_total(self) -> int:
        return sum(lote.quantidade for lote in self.lotes.all())

    def dar_baixa_fefo(self, quantidade_saida: int):
        """
        Algoritmo FEFO: Consome primeiro os lotes com data de validade mais próxima.
        """
        if quantidade_saida <= 0:
            raise ValueError("A quantidade de saída deve ser maior que zero.")

        if quantidade_saida > self.estoque_total:
            raise ValueError(
                f"Estoque insuficiente. Disponível: {self.estoque_total} un."
            )

        lotes_ordenados = self.lotes.filter(quantidade__gt=0).order_by('validade')
        restante = quantidade_saida

        with transaction.atomic():
            for lote in lotes_ordenados:
                if restante == 0:
                    break

                if lote.quantidade <= restante:
                    restante -= lote.quantidade
                    lote.quantidade = 0
                    lote.save()
                else:
                    lote.quantidade -= restante
                    restante = 0
                    lote.save()


class Lote(models.Model):
    medicamento = models.ForeignKey(
        Medicamento, on_delete=models.CASCADE, related_name='lotes'
    )
    codigo_lote = models.CharField(max_length=50)
    quantidade = models.PositiveIntegerField()
    validade = models.DateField()

    class Meta:
        ordering = ['validade']

    def clean(self):
        if self.quantidade is None or self.quantidade < 0:
            raise ValidationError("A quantidade não pode ser negativa.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def esta_vencido(self) -> bool:
        return self.validade < date.today()

    def vence_em_breve(self, dias: int = 30) -> bool:
        limite = date.today() + timedelta(days=dias)
        return date.today() <= self.validade <= limite

    def __str__(self):
        return f"Lote {self.codigo_lote} - {self.medicamento.nome} (Val: {self.validade})"

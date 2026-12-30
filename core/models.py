from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator

MES_REGEX = r"^[0-9]{4}-(0[1-9]|1[0-2])$"

# Create your models here.
class Alunos(models.Model):
    nome_completo = models.CharField(max_length=150)
    email = models.EmailField(max_length=150, unique=True)
    whatsapp = models.CharField(max_length=20)
    cpf = models.CharField(max_length=14, unique=True, null=True, blank=True)
    ativo = models.BooleanField(default=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "alunos"

    def __str__(self):
        return self.nome_completo

class Curso(models.Model):
    titulo = models.CharField(max_length=100)
    descricao = models.TextField(null=True, blank=True)
    valor_mensalidade = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    dia_vencimento_padrao = models.IntegerField(
        default=10, validators=[MinValueValidator(1), MaxValueValidator(31)]
    )
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "cursos"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(dia_vencimento_padrao__gte=1, dia_vencimento_padrao__lte=31),
                name="ck_curso_dia")
        ]

    def __str__(self):
        return self.titulo

class Matricula(models.Model):
    class Status(models.TextChoices):
        ATIVA = 'Ativa'
        TRANCADA = 'Trancada'
        CANCELADA = 'Cancelada'
        CONCLUIDA = 'Concluída'

    aluno = models.ForeignKey(Alunos, on_delete=models.PROTECT, related_name='matriculas')
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT, related_name='matriculas')
    data_matricula = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ATIVA)

    class Meta:
        db_table = "matriculas"
        constraints = [
            models.UniqueConstraint(fields=['aluno', 'curso'], name="uq_matricula"),
        ]

    def __str__(self):
        return f"{self.aluno} - {self.curso}"

class Pagamento(models.Model):
    class Forma(models.TextChoices):
        PIX = 'PIX'
        CARTAO_CREDITO = 'Cartão de Crédito'
        CARTAO_DEBITO = 'Cartão de Débito'
        DINHEIRO = 'Dinheiro'

    class Status(models.TextChoices):
        PENDENTE = 'Pendente'
        PAGO = 'Pago'
        ATRASADO = 'Atrasado'
        ISENTO = 'Isento'

    matricula = models.ForeignKey(Matricula, on_delete=models.PROTECT, related_name='pagamentos')
    mes_referencia = models.CharField(max_length=7, validators=[RegexValidator(regex=MES_REGEX, message="Use o formato AAAA-MM")])
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    data_vencimento = models.DateField()
    data_pagamento = models.DateField(null=True, blank=True)
    forma_pagamento = models.CharField(max_length=20, choices=Forma.choices, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDENTE)
    comprovante = models.FileField(upload_to='comprovantes/', max_length=255, null=True, blank=True)

    class Meta:
        db_table = "pagamentos"
        constraints = [
            models.UniqueConstraint(fields=['matricula', 'mes_referencia'], name="uq_pagamento_mes"),
        ]

    def __str__(self):
        return f"{self.matricula} - {self.mes_referencia}"

class Aula(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT, related_name='aulas')
    titulo = models.CharField(max_length=150)
    data_aula = models.DateField()
    hora_inicio = models.TimeField()
    link_aula = models.URLField(max_length=255, null=True, blank=True)
    liberar_sem_pagamento = models.BooleanField(default=False)

    class Meta:
        db_table = "aulas"

    def __str__(self):
        return self.titulo

class Presenca(models.Model):
    aula = models.ForeignKey(Aula, on_delete=models.PROTECT, related_name='presencas')
    matricula = models.ForeignKey(Matricula, on_delete=models.PROTECT, related_name='presencas')
    horario_presenca = models.DateTimeField(auto_now_add=True)
    presente = models.BooleanField(default=True)

    class Meta:
        db_table = "presencas"
        constraints = [
            models.UniqueConstraint(fields=['aula', 'matricula'], name="uq_presenca"),
        ]

    def clean(self):
        if self.aula_id and self.matricula_id and self.aula.curso_id != self.matricula.curso_id:
            raise ValidationError("A matrícula não é do mesmo curso que a aula.")


    def __str__(self):
        return f"{self.aula} - {self.matricula}"            
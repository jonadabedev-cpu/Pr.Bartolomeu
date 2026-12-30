from django.contrib import admin
from .models import Alunos, Curso, Matricula, Pagamento, Aula, Presenca

admin.site.site_header = "Painel Administrativo - Pr. Bartolomeu"
admin.site.site_title = "Gestão de Cursos"
admin.site.index_title = "Controle de Alunos, Pagamentos e Aulas"

@admin.register(Alunos)
class AlunosAdmin(admin.ModelAdmin):
    list_display = ('nome_completo', 'whatsapp', 'email', 'ativo', 'data_cadastro')
    search_fields = ('nome_completo', 'email', 'cpf', 'whatsapp')
    list_filter = ('ativo', 'data_cadastro')
    list_editable = ('ativo',)

class PagamentoInline(admin.TabularInline):
    model = Pagamento
    extra = 1

@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ('aluno', 'curso', 'data_matricula', 'status')
    list_filter = ('status', 'curso', 'data_matricula')
    search_fields = ('aluno__nome_completo', 'aluno__email')
    inlines = [PagamentoInline]

@admin.register(Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'mes_referencia', 'valor', 'data_vencimento', 'status', 'forma_pagamento', 'data_pagamento')
    list_filter = ('status', 'mes_referencia', 'forma_pagamento', 'matricula__curso')
    search_fields = ('matricula__aluno__nome_completo', 'mes_referencia')
    list_editable = ('status', 'forma_pagamento', 'data_pagamento')

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'valor_mensalidade', 'dia_vencimento_padrao', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('titulo',)

@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'curso', 'data_aula', 'hora_inicio', 'liberar_sem_pagamento')
    list_filter = ('curso', 'data_aula', 'liberar_sem_pagamento')
    search_fields = ('titulo',)

@admin.register(Presenca)
class PresencaAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'aula', 'horario_presenca', 'presente')
    list_filter = ('aula__curso', 'aula', 'presente')
    search_fields = ('matricula__aluno__nome_completo', 'aula__titulo')

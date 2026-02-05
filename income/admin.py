from django.contrib import admin
from .models import Income


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('credited_from', 'purpose', 'amount', 'date', 'user')
    list_filter = ('date', 'user')
    search_fields = ('credited_from', 'purpose')

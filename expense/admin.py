from django.contrib import admin
from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('spent_to', 'purpose', 'amount', 'date', 'user')
    list_filter = ('date', 'user')
    search_fields = ('spent_to', 'purpose')

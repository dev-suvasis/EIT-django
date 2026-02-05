from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Expense
from datetime import date


@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date and to_date:
        expenses = expenses.filter(date__range=[from_date, to_date])

    total_expense = expenses.aggregate(total=Sum('amount'))['total'] or 0

    return render(request, 'expense/list.html', {
        'expenses': expenses,
        'total_expense': total_expense,
        'from_date': from_date,
        'to_date': to_date,
    })


@login_required
def expense_create(request):
    if request.method == 'POST':
        Expense.objects.create(
            user=request.user,
            spent_to=request.POST['spent_to'],
            purpose=request.POST['purpose'],
            amount=request.POST['amount'],
            date=request.POST.get('date') or date.today()
        )
        return redirect('expense_list')

    return render(request, 'expense/form.html')


@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        expense.spent_to = request.POST['spent_to']
        expense.purpose = request.POST['purpose']
        expense.amount = request.POST['amount']
        expense.date = request.POST['date']
        expense.save()
        return redirect('expense_list')

    return render(request, 'expense/form.html', {'expense': expense})


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list')

    return render(request, 'expense/delete.html', {'expense': expense})

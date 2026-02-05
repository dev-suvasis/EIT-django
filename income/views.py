from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Income
from datetime import date


@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date and to_date:
        incomes = incomes.filter(date__range=[from_date, to_date])

    total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0

    context = {
        'incomes': incomes,
        'total_income': total_income,
        'from_date': from_date,
        'to_date': to_date,
    }
    return render(request, 'income/list.html', context)


@login_required
def income_create(request):
    if request.method == 'POST':
        Income.objects.create(
            user=request.user,
            credited_from=request.POST['credited_from'],
            purpose=request.POST['purpose'],
            amount=request.POST['amount'],
            date=request.POST.get('date') or date.today()
        )
        return redirect('income_list')

    return render(request, 'income/form.html')


@login_required
def income_update(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        income.credited_from = request.POST['credited_from']
        income.purpose = request.POST['purpose']
        income.amount = request.POST['amount']
        income.date = request.POST['date']
        income.save()
        return redirect('income_list')

    return render(request, 'income/form.html', {'income': income})


@login_required
def income_delete(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        income.delete()
        return redirect('income_list')

    return render(request, 'income/delete.html', {'income': income})

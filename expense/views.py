from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from .models import Expense
from datetime import date

PAGE_SIZE = 10


@login_required
def expense_list(request):
    base_qs = Expense.objects.filter(user=request.user)

    # 🔍 Search
    search = request.GET.get('search')
    if search:
        base_qs = base_qs.filter(
            Q(spent_to__icontains=search) |
            Q(purpose__icontains=search)
        )

    # 📅 Date filter
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    if from_date and to_date:
        base_qs = base_qs.filter(date__range=[from_date, to_date])

    # ✅ Total (before slicing)
    total_expense = base_qs.aggregate(total=Sum('amount'))['total'] or 0

    # 🔁 Cursor params
    next_cursor = request.GET.get('next')
    prev_cursor = request.GET.get('prev')

    qs = base_qs
    
    # Logic for bidirectional paging
    if prev_cursor:
        qs = qs.filter(id__gt=prev_cursor).order_by('id')
    else:
        qs = qs.order_by('-id')
        if next_cursor:
            qs = qs.filter(id__lt=next_cursor)

    items = list(qs[:PAGE_SIZE + 1])

    if prev_cursor:
        items.reverse()

    has_more = len(items) > PAGE_SIZE
    
    if prev_cursor:
        if has_more:
            expenses = items[1:]
        else:
            expenses = items
    else:
        expenses = items[:PAGE_SIZE]

    # Calculate new cursors
    if expenses:
        new_next_cursor = expenses[-1].id
        new_prev_cursor = expenses[0].id
    else:
        new_next_cursor = None
        new_prev_cursor = None
        
    show_next = False
    show_prev = False
    
    if prev_cursor:
        show_next = True 
        if has_more:
            show_prev = True
    elif next_cursor:
        show_prev = True
        if has_more:
            show_next = True
    else:
        if has_more:
            show_next = True

    context = {
        'expenses': expenses,
        'total_expense': total_expense,
        'next_cursor': new_next_cursor if show_next else None,
        'prev_cursor': new_prev_cursor if show_prev else None,
        'search': search,
        'from_date': from_date,
        'to_date': to_date,
    }

    return render(request, 'expense/list.html', context)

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

    return render(request, 'expense/form.html', {
        'today': date.today()
    })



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

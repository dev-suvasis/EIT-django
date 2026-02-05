from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from .models import Income
from datetime import date


PAGE_SIZE = 10


@login_required
def income_list(request):
    base_qs = Income.objects.filter(user=request.user)

    # 🔍 Search (credited_from + purpose)
    search = request.GET.get('search')
    if search:
        base_qs = base_qs.filter(
            Q(credited_from__icontains=search) |
            Q(purpose__icontains=search)
        )

    # 📅 Date filter (sanitize)
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date == 'None':
        from_date = None
    if to_date == 'None':
        to_date = None

    if from_date and to_date:
        base_qs = base_qs.filter(date__range=[from_date, to_date])

    # ✅ Total (before pagination)
    total_income = base_qs.aggregate(total=Sum('amount'))['total'] or 0

    # 🔁 Cursor params
    next_cursor = request.GET.get('next')
    prev_cursor = request.GET.get('prev')

    qs = base_qs
    
    # Logic for bidirectional paging
    if prev_cursor:
        # If going back (newer items), fetch in ASC order relative to cursor
        qs = qs.filter(id__gt=prev_cursor).order_by('id')
    else:
        # Default or Next (older items), fetch in DESC order
        qs = qs.order_by('-id')
        if next_cursor:
            qs = qs.filter(id__lt=next_cursor)

    # Fetch PAGE_SIZE + 1
    items = list(qs[:PAGE_SIZE + 1])

    # If we used prev logic (ASC), we need to reverse list to show DESC
    if prev_cursor:
        items.reverse()

    # Determine pagination availability
    has_more = len(items) > PAGE_SIZE
    
    if prev_cursor:
        # If we fetched via PREV, 'items' contains [target_page + 1_overlap].
        # The 'overlap' is the item that would be on the *newer* page (if exists).
        # We want the bottom PAGE_SIZE items (which are the main ones).
        if has_more:
            # Drop the first item (which is actually the 'next' item in reversed list, i.e., newer than current page)
            # Wait, if we fetched [91..101] (ASC). Reversed: [101, 100... 91]. 
            # 101 is the one *after* the cut.
            # We want [100...91].
            incomes = items[1:]
        else:
            incomes = items
    else:
        # Standard Next logic
        incomes = items[:PAGE_SIZE]

    # Calculate new cursors based on the *displayed* list
    if incomes:
        new_next_cursor = incomes[-1].id
        new_prev_cursor = incomes[0].id
    else:
        new_next_cursor = None
        new_prev_cursor = None
        
    # Boundary checks for UI
    # If we have 'has_more' in next mode, we have a next page.
    # If we have 'has_more' in prev mode, we have a prev page (newer data).
    
    # Actually, simpler UI logic: always provide cursor if list is not empty?
    # No.
    
    show_next = False
    show_prev = False
    
    if prev_cursor:
        # We went back. 
        # Is there a NEXT page? (Older data). Yes, the page we came from (unless we are at bottom?)
        # Actually, if we are at Page 1 (Prev mode), items=[100...91]. prev_cursor was 90.
        # Next cursor should be 91.
        show_next = True 
        # Is there a PREV page? (Newer data). Only if has_more (we found overlap).
        if has_more:
            show_prev = True
    elif next_cursor:
        # We went next.
        # Is there a PREV page? (Newer data). Yes, page we came from.
        show_prev = True
        # Is there a NEXT page? (Older data). Only if has_more.
        if has_more:
            show_next = True
    else:
        # First page load
        if has_more:
            show_next = True
            
    context = {
        'incomes': incomes,
        'total_income': total_income,
        'next_cursor': new_next_cursor if show_next else None,
        'prev_cursor': new_prev_cursor if show_prev else None,
        'search': search,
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

    # 👇 important part
    return render(request, 'income/form.html', {
        'today': date.today()
    })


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

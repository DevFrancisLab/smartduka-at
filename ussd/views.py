from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

# Temporary in-memory "DB" for demo
sales_db = []
expenses_db = []
cash_float = 0
stock_db = {"Rice": 50, "Sugar": 30, "Bread": 20}
debts_db = []

@csrf_exempt
@require_http_methods(["POST"])
def ussd_entry(request):
    """
    SmartDuka USSD Entry Point for Africa's Talking
    POST parameters: sessionId, serviceCode, phoneNumber, text
    """
    session_id = request.POST.get('sessionId')
    phone_number = request.POST.get('phoneNumber')
    text = request.POST.get('text', '')  # e.g., "1*Rice*2*500"

    user_input = text.split('*') if text else []

    # --- Main Menu ---
    if len(user_input) == 0:
        response = "CON Welcome to SmartDuka\n"
        response += "1. Record Sale\n"
        response += "2. Record Expense\n"
        response += "3. Update Cash Float\n"
        response += "4. Check Stock\n"
        response += "5. View Summary\n"
        response += "6. Track Debts\n"
        response += "7. Upload Receipt (placeholder)"
        return HttpResponse(response, content_type='text/plain')

    # --- Record Sale ---
    if user_input[0] == '1':
        if len(user_input) == 1:
            return HttpResponse("CON Enter Item Name:", content_type='text/plain')
        elif len(user_input) == 2:
            return HttpResponse("CON Enter Quantity:", content_type='text/plain')
        elif len(user_input) == 3:
            return HttpResponse("CON Enter Price (Ksh):", content_type='text/plain')
        elif len(user_input) == 4:
            item = user_input[1]
            qty = int(user_input[2])
            price = int(user_input[3])
            sales_db.append({"item": item, "qty": qty, "price": price})
            # Update stock
            if item in stock_db:
                stock_db[item] -= qty
            else:
                stock_db[item] = 0
            return HttpResponse(f"END Sale recorded: {qty} x {item} @ Ksh {price}", content_type='text/plain')

    # --- Record Expense ---
    if user_input[0] == '2':
        if len(user_input) == 1:
            return HttpResponse("CON Enter Expense Description:", content_type='text/plain')
        elif len(user_input) == 2:
            return HttpResponse("CON Enter Amount (Ksh):", content_type='text/plain')
        elif len(user_input) == 3:
            desc = user_input[1]
            amount = int(user_input[2])
            expenses_db.append({"desc": desc, "amount": amount})
            return HttpResponse(f"END Expense recorded: {desc} @ Ksh {amount}", content_type='text/plain')

    # --- Update Cash Float ---
    if user_input[0] == '3':
        if len(user_input) == 1:
            return HttpResponse("CON Enter Amount to Add (+) or Deduct (-):", content_type='text/plain')
        elif len(user_input) == 2:
            global cash_float
            amount = int(user_input[1])
            cash_float += amount
            return HttpResponse(f"END Cash float updated. Current float: Ksh {cash_float}", content_type='text/plain')

    # --- Check Stock ---
    if user_input[0] == '4':
        stock_list = "\n".join([f"{item}: {qty}" for item, qty in stock_db.items()])
        return HttpResponse(f"END Current Stock:\n{stock_list}", content_type='text/plain')

    # --- View Summary ---
    if user_input[0] == '5':
        total_sales = sum(s['qty']*s['price'] for s in sales_db)
        total_expenses = sum(e['amount'] for e in expenses_db)
        profit = total_sales - total_expenses
        return HttpResponse(
            f"END Summary:\nTotal Sales: Ksh {total_sales}\nTotal Expenses: Ksh {total_expenses}\nProfit: Ksh {profit}\nCash Float: Ksh {cash_float}",
            content_type='text/plain'
        )

    # --- Debt Tracker ---
    if user_input[0] == '6':
        if len(user_input) == 1:
            return HttpResponse("CON 1. Add Debt\n2. View Debts", content_type='text/plain')
        elif user_input[1] == '1':
            if len(user_input) == 2:
                return HttpResponse("CON Enter Customer Name:", content_type='text/plain')
            elif len(user_input) == 3:
                return HttpResponse("CON Enter Amount Owed (Ksh):", content_type='text/plain')
            elif len(user_input) == 4:
                customer = user_input[2]
                amount = int(user_input[3])
                debts_db.append({"customer": customer, "amount": amount})
                return HttpResponse(f"END Debt recorded for {customer}: Ksh {amount}", content_type='text/plain')
        elif user_input[1] == '2':
            if not debts_db:
                return HttpResponse("END No debts recorded.", content_type='text/plain')
            debt_list = "\n".join([f"{d['customer']}: Ksh {d['amount']}" for d in debts_db])
            return HttpResponse(f"END Debts:\n{debt_list}", content_type='text/plain')

    # --- Receipts Upload Placeholder ---
    if user_input[0] == '7':
        return HttpResponse("END Receipts upload feature coming soon", content_type='text/plain')

    # --- Invalid Option ---
    return HttpResponse("END Invalid Option", content_type='text/plain')

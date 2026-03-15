from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import EkartItem
from django.shortcuts import get_object_or_404
from django.http import HttpResponseForbidden

# ===============================
# eKart Home (with pagination)
# ===============================
def ekart_home(request):
    items = EkartItem.objects.select_related("user").order_by("-created_at")
    paginator = Paginator(items, 8)  # 8 items per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "items": page_obj
    }
    return render(request, "ekart/ekart_page.html", context)


# ===============================
# Add eKart Item (login required)
# ===============================
@login_required
def add_ekart_item(request):
    # Fetch profile data to prefill the form
    profile = getattr(request.user, 'farmerprofile', None)

    if request.method == "POST":
        EkartItem.objects.create(
            user=request.user,
            crop_name=request.POST.get("crop_name"),
            price=request.POST.get("price"),
            quantity=request.POST.get("quantity"),
            unit=request.POST.get("unit"),
            phone=request.POST.get("phone"),
            location=request.POST.get("location"),
            description=request.POST.get("description"),
            image=request.FILES.get("image"),
        )
        return redirect("ekart:ekart-home")

    return render(request, "ekart/add_ekart_page.html", {
        "profile": profile
    })


@login_required
def delete_ekart_item(request, item_id):
    item = get_object_or_404(EkartItem, id=item_id)

    # 🔒 Permission check
    if item.user != request.user:
        return HttpResponseForbidden("You are not allowed to delete this item")

    if request.method == "POST":
        item.delete()
        return redirect("ekart:ekart-home")

    # Optional confirm page (or skip if using confirm popup)
    return redirect("ekart:ekart-home")

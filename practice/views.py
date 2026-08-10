
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BookingForm, ContactRequestForm, HouseSubmissionForm, RoommatePostForm, RoommatePreferenceForm
from .models import Booking, ContactRequest, House, Notification, Practice, RoommatePost, RoommatePreference


def index(request):
    featured_houses = House.objects.filter(status=House.STATUS_APPROVED)[:6]
    return render(request, "index.html", {"featured_houses": featured_houses})


def product_list_view(request):
    query = request.GET.get("q", "").strip()
    property_type = request.GET.get("type", "").strip()
    houses = House.objects.filter(status=House.STATUS_APPROVED)
    if query:
        houses = houses.filter(Q(name__icontains=query) | Q(location__icontains=query) | Q(description__icontains=query))
    if property_type:
        houses = houses.filter(property_type=property_type)
    return render(request, "houses.html", {"houses": houses, "query": query, "property_type": property_type})


def house_detail(request, pk):
    house = get_object_or_404(House, pk=pk, status=House.STATUS_APPROVED)
    if not request.user.is_authenticated:
        return redirect(f"/accounts/login/?next=/houses/{pk}/")
    return render(request, "house_detail.html", {"house": house, "booking_form": BookingForm()})


@login_required
def book_house(request, pk):
    house = get_object_or_404(House, pk=pk, status=House.STATUS_APPROVED)
    if request.method != "POST":
        return redirect("house_detail", pk=pk)
    form = BookingForm(request.POST)
    if form.is_valid():
        booking = form.save(commit=False)
        booking.house = house
        booking.user = request.user
        booking.save()
        for admin_user in __import__("django.contrib.auth", fromlist=["get_user_model"]).get_user_model().objects.filter(is_staff=True):
            Notification.objects.create(
                user=admin_user,
                title="New rental booking",
                message=f"{request.user.get_username()} requested {house.name}.",
                link="/admin-dashboard/bookings/",
            )
        messages.success(request, "Your rental request was sent to the admin.")
    return redirect("house_detail", pk=pk)


@login_required
def dashboard(request):
    houses = request.user.house_submissions.all()
    bookings = request.user.bookings.select_related("house")
    notifications = request.user.notifications.all()[:10]
    return render(request, "dashboard.html", {
        "houses": houses, "bookings": bookings, "notifications": notifications,
        "unread_count": request.user.notifications.filter(is_read=False).count(),
    })


@login_required
def submit_house(request):
    if request.method == "POST":
        form = HouseSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            house = form.save(commit=False)
            house.created_by = request.user
            house.status = House.STATUS_PENDING
            house.save()
            for admin_user in __import__("django.contrib.auth", fromlist=["get_user_model"]).get_user_model().objects.filter(is_staff=True):
                Notification.objects.create(
                    user=admin_user,
                    title="House awaiting approval",
                    message=f"{request.user.get_username()} submitted {house.name}.",
                    link="/admin-dashboard/houses/",
                )
            messages.success(request, "House submitted. It will appear publicly after admin approval.")
            return redirect("dashboard")
    else:
        form = HouseSubmissionForm()
    return render(request, "submit_house.html", {"form": form})


@login_required
def roommate_hub(request):
    posts = RoommatePost.objects.filter(is_active=True).select_related("user")
    preferences, _ = RoommatePreference.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = RoommatePreferenceForm(request.POST, instance=preferences)
        if form.is_valid():
            form.save()
            messages.success(request, "Your roommate preferences were updated.")
            return redirect("roommate_hub")
    else:
        form = RoommatePreferenceForm(instance=preferences)
    return render(request, "roommates.html", {"posts": posts, "preference_form": form})


@login_required
def create_roommate_post(request):
    if request.method == "POST":
        form = RoommatePostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            messages.success(request, "Your roommate post is now visible to other signed-in users.")
            return redirect("roommate_hub")
    else:
        form = RoommatePostForm()
    return render(request, "roommate_post_form.html", {"form": form})


@login_required
def connect_roommate(request, pk):
    post = get_object_or_404(RoommatePost, pk=pk, is_active=True)
    if post.user == request.user:
        messages.info(request, "This is your own post.")
        return redirect("roommate_hub")
    if request.method == "POST":
        form = ContactRequestForm(request.POST)
        if form.is_valid():
            ContactRequest.objects.get_or_create(
                sender=request.user, receiver=post.user, post=post,
                defaults={"message": form.cleaned_data["message"]},
            )
            Notification.objects.create(
                user=post.user,
                title="New roommate connection request",
                message=f"{request.user.get_username()} wants to connect with you.",
                link="/dashboard/",
            )
            messages.success(request, "Connection request sent.")
            return redirect("roommate_hub")
    else:
        form = ContactRequestForm()
    return render(request, "connect.html", {"post": post, "form": form})


@login_required
def notifications(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "notifications.html", {"notifications": request.user.notifications.all()})


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    context = {
        "pending_houses": House.objects.filter(status=House.STATUS_PENDING).select_related("created_by"),
        "pending_bookings": Booking.objects.filter(status=Booking.PENDING).select_related("house", "user"),
        "unread_notifications": Notification.objects.filter(user=request.user, is_read=False),
    }
    return render(request, "admin_dashboard.html", context)


@user_passes_test(lambda u: u.is_staff)
def admin_house_action(request, pk, action):
    house = get_object_or_404(House, pk=pk)
    if request.method == "POST" and action in ("approve", "reject"):
        house.status = House.STATUS_APPROVED if action == "approve" else House.STATUS_REJECTED
        house.reviewed_by = request.user
        house.reviewed_at = timezone.now()
        house.admin_note = request.POST.get("note", "")
        house.save()
        Notification.objects.create(
            user=house.created_by,
            title=f"House {action}d",
            message=f"Your submission '{house.name}' was {action}d by the admin.",
            link="/dashboard/",
        )
        if action == "approve":
            # Notify users whose saved preferences reasonably match the new listing.
            prefs = RoommatePreference.objects.select_related("user").filter(
                max_budget__isnull=False, max_budget__gte=house.price
            )
            for pref in prefs:
                location_match = not pref.preferred_location or pref.preferred_location.lower() in house.location.lower()
                type_match = not pref.property_type or pref.property_type == house.property_type
                if location_match and type_match:
                    Notification.objects.create(
                        user=pref.user,
                        title="A new house matches your preferences",
                        message=f"{house.name} in {house.location} is now available.",
                        link=f"/houses/{house.pk}/",
                    )
        messages.success(request, f"House {action}d.")
    return redirect("admin_houses")


@user_passes_test(lambda u: u.is_staff)
def admin_houses(request):
    return render(request, "admin_houses.html", {"houses": House.objects.select_related("created_by").all()})


@user_passes_test(lambda u: u.is_staff)
def admin_bookings(request):
    if request.method == "POST":
        booking = get_object_or_404(Booking, pk=request.POST.get("booking_id"))
        booking.status = request.POST.get("status", Booking.PENDING)
        booking.admin_note = request.POST.get("note", "")
        booking.save()
        Notification.objects.create(
            user=booking.user,
            title=f"Booking {booking.status}",
            message=f"Your request for {booking.house.name} is now {booking.status}.",
            link="/dashboard/",
        )
        messages.success(request, "Booking updated.")
    return render(request, "admin_bookings.html", {"bookings": Booking.objects.select_related("house", "user").all()})


def legacy_practice_list(request):
    return render(request, "houses.html", {"houses": Practice.objects.all()})

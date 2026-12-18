from datetime import date



from django.contrib import messages

from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Sum

from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.decorators import login_required

from django.http import JsonResponse

from django.shortcuts import get_object_or_404, redirect, render

from django.utils import timezone



from django.templatetags.static import static



from .decorators import role_required
from .models import (
    User,
    DriverProfile,
    DriverJob,
    DriverApplication,
    Order,
    OrderItem,
    Vehicle,
    VehicleRental,
    Material,
    MaterialListing,
)




# ============================================================

# HOME

# ============================================================



def home(request):

    return render(request, "home.html")





# ============================================================

# LOGIN

# ============================================================



def login_view(request):



    if request.method == "POST":



        phone_number = request.POST.get("phone_number", "").strip()

        password = request.POST.get("password", "")

        selected_role = request.POST.get("role", "").strip()



        role_mapping = {

            "Customer": User.Role.CUSTOMER,

            "Seller": User.Role.SELLER,

            "Driver": User.Role.DRIVER,

            "Vehicle Owner": User.Role.VEHICLE_OWNER,

            "CUSTOMER": User.Role.CUSTOMER,

            "SELLER": User.Role.SELLER,

            "DRIVER": User.Role.DRIVER,

            "VEHICLE_OWNER": User.Role.VEHICLE_OWNER,

        }



        selected_role = role_mapping.get(

            selected_role,

            selected_role

        )



        try:

            user = User.objects.get(

                phone_number=phone_number

            )

        except User.DoesNotExist:

            user = None



        if user is not None:



            authenticated_user = authenticate(

                request,

                username=user.username,

                password=password

            )



            if authenticated_user is not None:



                if authenticated_user.role != selected_role:



                    messages.error(

                        request,

                        "The selected role does not match your account."

                    )



                    return redirect("login")



                remember_me = (

                    request.POST.get("remember_me") == "on"

                )



                login(

                    request,

                    authenticated_user

                )



                if remember_me:



                    request.session.set_expiry(

                        60 * 60 * 24 * 30

                    )



                else:



                    request.session.set_expiry(0)



                if authenticated_user.role == User.Role.CUSTOMER:



                    return redirect("customer_dashboard")



                elif authenticated_user.role == User.Role.SELLER:



                    return redirect("seller_dashboard")



                elif authenticated_user.role == User.Role.DRIVER:



                    return redirect("driver_dashboard")



                elif authenticated_user.role == User.Role.VEHICLE_OWNER:



                    return redirect("owner_dashboard")



        messages.error(

            request,

            "Invalid phone number, password, or role."

        )



    return render(request, "login.html")





# ============================================================

# SIGN UP

# ============================================================



def signup_view(request):



    if request.method == "POST":



        first_name = request.POST.get(

            "first_name",

            ""

        ).strip()



        last_name = request.POST.get(

            "last_name",

            ""

        ).strip()



        phone_number = request.POST.get(

            "phone_number",

            ""

        ).strip()



        whatsapp_number = request.POST.get(

            "whatsapp_number",

            ""

        ).strip()



        email = request.POST.get(

            "email",

            ""

        ).strip()



        password = request.POST.get(

            "password",

            ""

        )



        role = request.POST.get(

            "role",

            ""

        ).strip()



        if not all([

            first_name,

            last_name,

            phone_number,

            whatsapp_number,

            email,

            password,

            role

        ]):



            return JsonResponse({

                "success": False,

                "message": "Please fill all required fields."

            })



        if User.objects.filter(

            phone_number=phone_number

        ).exists():



            return JsonResponse({

                "success": False,

                "message": (

                    "An account with this phone number "

                    "already exists."

                )

            })



        role_mapping = {

            "Customer": User.Role.CUSTOMER,

            "Seller": User.Role.SELLER,

            "Driver": User.Role.DRIVER,

            "Vehicle Owner": User.Role.VEHICLE_OWNER,

        }



        selected_role = role_mapping.get(role)



        if not selected_role:



            return JsonResponse({

                "success": False,

                "message": "Invalid role selected."

            })



        User.objects.create_user(

            username=phone_number,

            password=password,

            first_name=first_name,

            last_name=last_name,

            email=email,

            phone_number=phone_number,

            whatsapp_number=whatsapp_number,

            role=selected_role,

        )



        return JsonResponse({

            "success": True,

            "message": (

                "Your BuildConnect account has been "

                "created successfully."

            )

        })



    return JsonResponse({

        "success": False,

        "message": "Invalid request."

    })





# ============================================================

# LOGOUT

# ============================================================



def logout_view(request):



    logout(request)



    return redirect("home")





# ============================================================

# CUSTOMER

# ============================================================



@login_required

def customer_dashboard(request):



    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    total_orders = Order.objects.filter(

        customer=request.user

    ).count()



    active_orders = Order.objects.filter(

        customer=request.user,

        status__in=[

            Order.Status.PENDING,

            Order.Status.CONFIRMED

        ]

    ).count()



    vehicle_rentals = VehicleRental.objects.filter(

        customer=request.user

    ).count()



    pending_requests = VehicleRental.objects.filter(

        customer=request.user,

        status=VehicleRental.Status.PENDING

    ).count()



    recent_orders = Order.objects.filter(

        customer=request.user

    ).order_by("-created_at")[:5]



    available_materials = MaterialListing.objects.filter(

        is_available=True

    ).select_related(

        "material",

        "seller"

    ).order_by("-created_at")[:5]



    return render(

        request,

        "customer/dashboard.html",

        {

            "user": request.user,

            "total_orders": total_orders,

            "active_orders": active_orders,

            "vehicle_rentals": vehicle_rentals,

            "pending_requests": pending_requests,

            "recent_orders": recent_orders,

            "available_materials": available_materials,

        }

    )





@login_required

def materials(request):



    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    listings = MaterialListing.objects.filter(

        is_available=True,

        quantity_available__gt=0

    ).select_related(

        "material",

        "seller"

    ).order_by("-created_at")



    image_map = {

        "coal": "/static/images/coal.png",

        "sand": "/static/images/sand.png",

        "crushed stone": "/static/images/crushed-stone.png",

        "fly ash": "/static/images/fly-ash.png",

        "soil": "/static/images/soil.png",

    }



    materials_data = []



    for listing in listings:



        material_name = listing.material.name.strip()



        supplier_name = (

            listing.seller.get_full_name().strip()

            or listing.seller.username

        )



        materials_data.append({

            "listing": listing,

            "name": material_name,

            "slug": material_name.lower().replace(" ", "-"),

            "image": image_map.get(

                material_name.lower(),

                "/static/images/logo.png"

            ),

            "supplier": supplier_name,

            "description": listing.description or (

                f"Quality {material_name.lower()} "

                "from trusted suppliers."

            ),

            "unit": listing.material.get_unit_display(),

            "quantity": listing.quantity_available,

            "price": listing.price_per_unit,

            "location": listing.location,

        })



    locations = sorted(

        set(

            listing.location

            for listing in listings

            if listing.location

        )

    )



    return render(

        request,

        "customer/materials.html",

        {

            "user": request.user,

            "materials_data": materials_data,

            "locations": locations,

        }

    )





@login_required

def orders(request):



    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    customer_orders = (

        Order.objects

        .filter(customer=request.user)

        .prefetch_related(

            "items__listing__material",

            "items__listing__seller"

        )

        .order_by("-created_at")

    )



    total_orders = customer_orders.count()



    pending_orders = customer_orders.filter(

        status=Order.Status.PENDING

    ).count()



    confirmed_orders = customer_orders.filter(

        status=Order.Status.CONFIRMED

    ).count()



    delivered_orders = customer_orders.filter(

        status=Order.Status.DELIVERED

    ).count()



    cancelled_orders = customer_orders.filter(

        status=Order.Status.CANCELLED

    ).count()



    return render(

        request,

        "customer/orders.html",

        {

            "user": request.user,

            "orders": customer_orders,

            "total_orders": total_orders,

            "pending_orders": pending_orders,

            "confirmed_orders": confirmed_orders,

            "delivered_orders": delivered_orders,

            "cancelled_orders": cancelled_orders,

        }

    )





@login_required

def create_order(request):



    if request.user.role != User.Role.CUSTOMER:



        return JsonResponse({

            "success": False,

            "message": "Only customers can place orders."

        }, status=403)



    if request.method != "POST":



        return JsonResponse({

            "success": False,

            "message": "Invalid request method."

        }, status=400)



    listing_id = request.POST.get(

        "listing_id",

        ""

    ).strip()



    quantity_value = request.POST.get(

        "quantity",

        ""

    ).strip()



    delivery_address = request.POST.get(

        "delivery_address",

        ""

    ).strip()



    if not listing_id:



        return JsonResponse({

            "success": False,

            "message": "Material listing was not found."

        }, status=400)



    if not quantity_value:



        return JsonResponse({

            "success": False,

            "message": "Please provide a quantity."

        }, status=400)



    if not delivery_address:



        return JsonResponse({

            "success": False,

            "message": "Please provide a delivery address."

        }, status=400)



    # ---------------------------------------------------------

    # Convert quantity to Decimal

    # ---------------------------------------------------------



    try:



        quantity = Decimal(quantity_value)



    except InvalidOperation:



        return JsonResponse({

            "success": False,

            "message": "Please enter a valid quantity."

        }, status=400)



    if quantity <= 0:



        return JsonResponse({

            "success": False,

            "message": "Quantity must be greater than zero."

        }, status=400)



    # ---------------------------------------------------------

    # Database transaction

    # ---------------------------------------------------------



    with transaction.atomic():



        try:



            listing = (

                MaterialListing.objects

                .select_for_update()

                .select_related(

                    "material",

                    "seller"

                )

                .get(

                    id=listing_id,

                    is_available=True

                )

            )



        except MaterialListing.DoesNotExist:



            return JsonResponse({

                "success": False,

                "message": "This material is no longer available."

            }, status=404)



        # -----------------------------------------------------

        # Check available stock

        # -----------------------------------------------------



        if quantity > listing.quantity_available:



            return JsonResponse({

                "success": False,

                "message": (

                    f"Only {listing.quantity_available} "

                    f"{listing.material.get_unit_display()} "

                    "is available."

                )

            }, status=400)



        # -----------------------------------------------------

        # Calculate order amount

        # -----------------------------------------------------



        unit_price = listing.price_per_unit



        subtotal = unit_price * quantity



        # -----------------------------------------------------

        # Create Order

        # -----------------------------------------------------



        order = Order.objects.create(

            customer=request.user,

            status=Order.Status.PENDING,

            total_amount=subtotal,

            delivery_address=delivery_address

        )



        # -----------------------------------------------------

        # Create Order Item

        # -----------------------------------------------------



        OrderItem.objects.create(

            order=order,

            listing=listing,

            quantity=quantity,

            unit_price=unit_price,

            subtotal=subtotal

        )



        # -----------------------------------------------------

        # Reduce seller stock

        # -----------------------------------------------------



        listing.quantity_available -= quantity



        if listing.quantity_available <= 0:



            listing.quantity_available = Decimal("0")



            listing.is_available = False



        listing.save(

            update_fields=[

                "quantity_available",

                "is_available",

                "updated_at"

            ]

        )



    # ---------------------------------------------------------

    # Success response

    # ---------------------------------------------------------



    return JsonResponse({

        "success": True,

        "message": "Your order has been placed successfully.",

        "order_id": order.id,

        "total_amount": str(order.total_amount)

    })





@login_required

def cancel_order(request, order_id):



    if request.user.role != User.Role.CUSTOMER:



        return JsonResponse({

            "success": False,

            "message": "You are not allowed to cancel this order."

        }, status=403)



    if request.method != "POST":



        return JsonResponse({

            "success": False,

            "message": "Invalid request method."

        }, status=405)



    try:



        with transaction.atomic():



            # -------------------------------------------------

            # Lock the order while cancelling it

            # -------------------------------------------------



            order = (

                Order.objects

                .select_for_update()

                .prefetch_related("items__listing")

                .get(

                    id=order_id,

                    customer=request.user

                )

            )



            # -------------------------------------------------

            # Only pending orders can be cancelled

            # -------------------------------------------------



            if order.status != Order.Status.PENDING:



                return JsonResponse({

                    "success": False,

                    "message": "Only pending orders can be cancelled."

                })



            # -------------------------------------------------

            # Restore stock for every item

            # -------------------------------------------------



            for item in order.items.all():



                listing = (

                    MaterialListing.objects

                    .select_for_update()

                    .get(id=item.listing_id)

                )



                listing.quantity_available += item.quantity



                # Material is available again if stock exists

                listing.is_available = (

                    listing.quantity_available > 0

                )



                listing.save(

                    update_fields=[

                        "quantity_available",

                        "is_available",

                        "updated_at"

                    ]

                )



            # -------------------------------------------------

            # Finally cancel the order

            # -------------------------------------------------



            order.status = Order.Status.CANCELLED



            order.save(

                update_fields=[

                    "status",

                    "updated_at"

                ]

            )



        return JsonResponse({

            "success": True,

            "message": (

                f"Order #{order.id} has been "

                "cancelled successfully."

            ),

            "order_id": order.id

        })



    except Order.DoesNotExist:



        return JsonResponse({

            "success": False,

            "message": "Order not found."

        }, status=404)



    except Exception:



        return JsonResponse({

            "success": False,

            "message": (

                "Something went wrong while "

                "cancelling the order."

            )

        }, status=500)





@login_required

def vehicles(request):



    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    vehicles_queryset = (

        Vehicle.objects

        .filter(is_available=True)

        .select_related("owner")

        .order_by("-created_at")

    )



    image_map = {

        "EXCAVATOR": "customer/vehicle_images/excavator.png",

        "LOADER": "customer/vehicle_images/loader.png",

        "DUMPER": "customer/vehicle_images/dumper.png",

        "CRANE": "customer/vehicle_images/crane.png",

        "BACKHOE": "customer/vehicle_images/backhoe.png",

        "ROLLER": "customer/vehicle_images/roller.png",

        "TRACTOR": "customer/vehicle_images/tractor.png",

        "TIPPER": "customer/vehicle_images/tipper.png",

        "JCB": "customer/vehicle_images/loader.png",

        "TRUCK": "customer/vehicle_images/tipper.png",

        "OTHER": "customer/vehicle_images/other.png",

    }



    vehicle_cards = []



    for vehicle in vehicles_queryset:



        if vehicle.vehicle_image:

            image_url = vehicle.vehicle_image.url

        else:

            image_url = static(

                image_map.get(

                    vehicle.vehicle_type,

                    "customer/images/other.png"

                )

            )



        vehicle_cards.append({

            "vehicle": vehicle,

            "image_url": image_url,

        })



    return render(

        request,

        "customer/vehicles.html",

        {

            "user": request.user,

            "vehicle_cards": vehicle_cards,

            "vehicle_count": len(vehicle_cards),

            "today": timezone.localdate(),

        }

    )

@login_required

def create_vehicle_rental(request):



    if request.user.role != User.Role.CUSTOMER:

        return JsonResponse({

            "success": False,

            "message": "You are not allowed to rent vehicles."

        }, status=403)



    if request.method != "POST":

        return JsonResponse({

            "success": False,

            "message": "Invalid request method."

        }, status=405)



    vehicle_id = request.POST.get("vehicle_id")

    start_date_text = request.POST.get("start_date")

    end_date_text = request.POST.get("end_date")



    if not vehicle_id or not start_date_text or not end_date_text:

        return JsonResponse({

            "success": False,

            "message": "Please select the vehicle and rental dates."

        })



    try:

        start_date = date.fromisoformat(start_date_text)

        end_date = date.fromisoformat(end_date_text)

    except ValueError:

        return JsonResponse({

            "success": False,

            "message": "Please enter valid rental dates."

        })



    today = timezone.localdate()



    if start_date < today:

        return JsonResponse({

            "success": False,

            "message": "Rental cannot start in the past."

        })



    if end_date < start_date:

        return JsonResponse({

            "success": False,

            "message": "End date must be after or equal to start date."

        })



    try:



        with transaction.atomic():



            vehicle = (

                Vehicle.objects

                .select_for_update()

                .get(

                    id=vehicle_id,

                    is_available=True

                )

            )



            overlapping_rental = (

                VehicleRental.objects

                .filter(

                    vehicle=vehicle,

                    status__in=[

                        VehicleRental.Status.PENDING,

                        VehicleRental.Status.CONFIRMED,

                    ],

                    start_date__lte=end_date,

                    end_date__gte=start_date,

                )

                .exists()

            )



            if overlapping_rental:

                return JsonResponse({

                    "success": False,

                    "message": (

                        "This vehicle is already booked "

                        "for the selected dates."

                    )

                })



            rental_days = (

                end_date - start_date

            ).days + 1



            total_amount = (

                vehicle.rental_price_per_day *

                Decimal(rental_days)

            )



            rental = VehicleRental.objects.create(

                customer=request.user,

                vehicle=vehicle,

                start_date=start_date,

                end_date=end_date,

                total_amount=total_amount,

                status=VehicleRental.Status.PENDING,

            )



        return JsonResponse({

            "success": True,

            "message": "Vehicle rental request submitted successfully.",

            "rental_id": rental.id,

            "total_amount": str(total_amount),

            "rental_days": rental_days,

        })



    except Vehicle.DoesNotExist:



        return JsonResponse({

            "success": False,

            "message": "Vehicle is no longer available."

        }, status=404)



    except Exception:



        return JsonResponse({

            "success": False,

            "message": (

                "Something went wrong while creating "

                "the rental request."

            )

        }, status=500)





@login_required

def rentals(request):



    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    customer_rentals = (

        VehicleRental.objects

        .filter(customer=request.user)

        .select_related(

            "vehicle",

            "vehicle__owner"

        )

        .order_by("-created_at")

    )



    today = timezone.localdate()



    rental_cards = []



    for rental in customer_rentals:



        rental_days = (

            rental.end_date - rental.start_date

        ).days + 1



        # Determine display status

        if rental.status == VehicleRental.Status.CANCELLED:



            display_status = "Cancelled"

            status_class = "cancelled"



        elif rental.status == VehicleRental.Status.COMPLETED:



            display_status = "Completed"

            status_class = "completed"



        elif (

            rental.status == VehicleRental.Status.CONFIRMED

            and rental.start_date <= today <= rental.end_date

        ):



            display_status = "Active"

            status_class = "active"



        elif (

            rental.status in [

                VehicleRental.Status.PENDING,

                VehicleRental.Status.CONFIRMED,

            ]

            and rental.start_date > today

        ):



            display_status = "Upcoming"

            status_class = "upcoming"



        elif (

            rental.status == VehicleRental.Status.CONFIRMED

            and rental.end_date < today

        ):



            display_status = "Completed"

            status_class = "completed"



        else:



            display_status = rental.get_status_display()

            status_class = rental.status.lower()



        rental_cards.append({

            "rental": rental,

            "rental_days": rental_days,

            "display_status": display_status,

            "status_class": status_class,

        })



    active_rentals = sum(

        1

        for item in rental_cards

        if item["display_status"] == "Active"

    )



    upcoming_rentals = sum(

        1

        for item in rental_cards

        if item["display_status"] == "Upcoming"

    )



    completed_rentals = sum(

        1

        for item in rental_cards

        if item["display_status"] == "Completed"

    )



    total_rentals = len(rental_cards)



    return render(

        request,

        "customer/rentals.html",

        {

            "user": request.user,

            "rental_cards": rental_cards,

            "active_rentals": active_rentals,

            "upcoming_rentals": upcoming_rentals,

            "completed_rentals": completed_rentals,

            "total_rentals": total_rentals,

        }

    )



@login_required

def cancel_rental(request, rental_id):



    if request.user.role != User.Role.CUSTOMER:

        return JsonResponse({

            "success": False,

            "message": "You are not allowed to cancel rentals."

        }, status=403)



    if request.method != "POST":

        return JsonResponse({

            "success": False,

            "message": "Invalid request method."

        }, status=405)



    try:



        rental = (

            VehicleRental.objects

            .select_for_update()

            .get(

                id=rental_id,

                customer=request.user

            )

        )



        if rental.status != VehicleRental.Status.PENDING:

            return JsonResponse({

                "success": False,

                "message": (

                    "Only pending rental requests "

                    "can be cancelled."

                )

            })



        rental.status = VehicleRental.Status.CANCELLED



        rental.save(

            update_fields=["status"]

        )



        return JsonResponse({

            "success": True,

            "message": "Rental cancelled successfully."

        })



    except VehicleRental.DoesNotExist:



        return JsonResponse({

            "success": False,

            "message": "Rental not found."

        }, status=404)



    except Exception:



        return JsonResponse({

            "success": False,

            "message": (

                "Something went wrong while cancelling "

                "the rental."

            )

        }, status=500)



@login_required

def profile(request):

    if request.user.role != User.Role.CUSTOMER:

        return redirect("home")



    user = request.user



    if request.method == "POST":

        action = request.POST.get("action", "")



        if action == "update_profile":

            first_name = request.POST.get("first_name", "").strip()

            last_name = request.POST.get("last_name", "").strip()

            email = request.POST.get("email", "").strip()



            if not first_name or not last_name or not email:

                messages.error(request, "Please fill in all required fields.")



            elif User.objects.filter(

                email__iexact=email

            ).exclude(pk=user.pk).exists():

                messages.error(request, "This email is already registered.")



            else:

                user.first_name = first_name

                user.last_name = last_name

                user.email = email

                user.save(update_fields=["first_name", "last_name", "email"])



                messages.success(request, "Profile updated successfully.")

                return redirect("profile")



        elif action == "change_password":

            current_password = request.POST.get("current_password", "")

            new_password = request.POST.get("new_password", "")

            confirm_password = request.POST.get("confirm_password", "")



            if not user.check_password(current_password):

                messages.error(request, "Current password is incorrect.")

            elif len(new_password) < 8:

                messages.error(request, "Password must be at least 8 characters.")

            elif new_password != confirm_password:

                messages.error(request, "New passwords do not match.")

            elif current_password == new_password:

                messages.error(request, "Choose a different new password.")

            else:

                user.set_password(new_password)

                user.save(update_fields=["password"])



                from django.contrib.auth import update_session_auth_hash

                update_session_auth_hash(request, user)



                messages.success(request, "Password changed successfully.")

                return redirect("profile")



        else:

            messages.error(request, "Invalid form submission.")



    return render(request, "customer/profile.html", {

        "user": user,

        "total_orders": Order.objects.filter(customer=user).count(),

        "total_rentals": VehicleRental.objects.filter(customer=user).count(),

        "member_since": user.date_joined,

    })





# ============================================================

# DRIVER

# ============================================================



@role_required(User.Role.DRIVER)
def driver_dashboard(request):
    profile_obj = DriverProfile.objects.filter(driver=request.user).first()
    applications = DriverApplication.objects.filter(driver=request.user).select_related("job")
    open_jobs_count = DriverJob.objects.filter(status=DriverJob.Status.OPEN).count()
    return render(
        request,
        "driver/dashboard.html",
        {
            "user": request.user,
            "driver_profile": profile_obj,
            "open_jobs_count": open_jobs_count,
            "applications_count": applications.count(),
            "hired_count": applications.filter(status=DriverApplication.Status.HIRED).count(),
            "recent_applications": applications.order_by("-applied_at")[:5],
        },
    )


@role_required(User.Role.DRIVER)
def driver_jobs(request):
    if request.method == "POST":
        job_id = request.POST.get("job_id")
        job = get_object_or_404(DriverJob, id=job_id, status=DriverJob.Status.OPEN)
        if DriverApplication.objects.filter(job=job, driver=request.user).exists():
            messages.warning(request, "You have already applied for this job.")
        else:
            DriverApplication.objects.create(job=job, driver=request.user)
            messages.success(request, f"Successfully applied for {job.title}.")
        return redirect("driver_jobs")

    q = request.GET.get("q", "").strip()
    location = request.GET.get("location", "").strip()
    jobs = DriverJob.objects.filter(status=DriverJob.Status.OPEN).select_related("posted_by")
    if q:
        jobs = jobs.filter(title__icontains=q)
    if location:
        jobs = jobs.filter(location__icontains=location)
    applied_job_ids = set(
        DriverApplication.objects.filter(driver=request.user).values_list("job_id", flat=True)
    )
    return render(
        request,
        "driver/jobs.html",
        {
            "user": request.user,
            "jobs": jobs.order_by("-created_at"),
            "applied_job_ids": applied_job_ids,
            "q": q,
            "location": location,
        },
    )


@role_required(User.Role.DRIVER)
def driver_my_jobs(request):
    applications = (
        DriverApplication.objects.filter(driver=request.user)
        .select_related("job", "job__posted_by")
        .order_by("-applied_at")
    )
    return render(
        request,
        "driver/my_jobs.html",
        {
            "user": request.user,
            "applications": applications,
        },
    )


@role_required(User.Role.DRIVER)
def driver_profile(request):
    profile_obj = DriverProfile.objects.filter(driver=request.user).first()
    if request.method == "POST":
        licence_number = request.POST.get("licence_number", "").strip()
        licence_document = request.FILES.get("licence_document")
        allowed_extensions = {".pdf", ".jpg", ".jpeg", ".png"}

        if not licence_number:
            messages.error(request, "Licence number is required.")
            return redirect("driver_profile")

        if licence_document:
            import os
            ext = os.path.splitext(licence_document.name)[1].lower()
            if ext not in allowed_extensions:
                messages.error(request, "Invalid file type. Only PDF, JPG, JPEG, and PNG are allowed.")
                return redirect("driver_profile")
            if licence_document.size > 5 * 1024 * 1024:
                messages.error(request, "File size must not exceed 5 MB.")
                return redirect("driver_profile")

        if profile_obj:
            profile_obj.licence_number = licence_number
            if licence_document:
                profile_obj.licence_document = licence_document
                profile_obj.verification_status = DriverProfile.VerificationStatus.PENDING
            profile_obj.save()
        else:
            if not licence_document:
                messages.error(request, "Please upload your driving licence document.")
                return redirect("driver_profile")
            DriverProfile.objects.create(
                driver=request.user,
                licence_number=licence_number,
                licence_document=licence_document,
            )
        messages.success(request, "Driver profile updated successfully.")
        return redirect("driver_profile")

    return render(
        request,
        "driver/profile.html",
        {
            "user": request.user,
            "driver_profile": profile_obj,
        },
    )


@role_required(User.Role.DRIVER)
def driver_earnings(request):
    hired_applications = (
        DriverApplication.objects.filter(
            driver=request.user, status=DriverApplication.Status.HIRED
        )
        .select_related("job")
        .order_by("-applied_at")
    )
    total_earnings = (
        hired_applications.aggregate(total=Sum("job__salary"))["total"] or Decimal("0.00")
    )
    return render(
        request,
        "driver/earnings.html",
        {
            "user": request.user,
            "hired_applications": hired_applications,
            "total_earnings": total_earnings,
        },
    )


@role_required(User.Role.DRIVER)
def driver_settings(request):
    if request.method == "POST":
        from django.contrib.auth import update_session_auth_hash
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError

        current_password = request.POST.get("current_password", "")
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not request.user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
        elif new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
        else:
            try:
                validate_password(new_password, request.user)
                request.user.set_password(new_password)
                request.user.save(update_fields=["password"])
                update_session_auth_hash(request, request.user)
                messages.success(request, "Password updated successfully.")
            except ValidationError as exc:
                for err in exc.messages:
                    messages.error(request, err)
        return redirect("driver_settings")

    return render(
        request,
        "driver/settings.html",
        {
            "user": request.user,
        },
    )





# ============================================================

# VEHICLE OWNER

# ============================================================



@role_required(User.Role.VEHICLE_OWNER)
def owner_dashboard(request):
    vehicles_qs = Vehicle.objects.filter(owner=request.user)
    rentals_qs = VehicleRental.objects.filter(vehicle__owner=request.user).select_related(
        "vehicle", "customer"
    )
    total_earnings = (
        rentals_qs.filter(status=VehicleRental.Status.COMPLETED).aggregate(
            total=Sum("total_amount")
        )["total"]
        or Decimal("0.00")
    )
    return render(
        request,
        "owner/dashboard.html",
        {
            "user": request.user,
            "total_vehicles": vehicles_qs.count(),
            "available_vehicles": vehicles_qs.filter(is_available=True).count(),
            "pending_requests": rentals_qs.filter(status=VehicleRental.Status.PENDING).count(),
            "total_earnings": total_earnings,
            "recent_requests": rentals_qs.order_by("-created_at")[:5],
        },
    )


@role_required(User.Role.VEHICLE_OWNER)
def owner_vehicles(request):
    if request.method == "POST":
        action = request.POST.get("action", "create")
        vehicle_id = request.POST.get("vehicle_id")

        if action == "toggle" and vehicle_id:
            vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
            vehicle.is_available = not vehicle.is_available
            vehicle.save(update_fields=["is_available"])
            messages.success(request, f"Availability updated for {vehicle.registration_number}.")
            return redirect("owner_vehicles")

        vehicle_type = request.POST.get("vehicle_type", "").strip()
        registration_number = request.POST.get("registration_number", "").strip().upper()
        model_name = request.POST.get("model_name", "").strip()
        capacity = request.POST.get("capacity", "").strip()
        fuel_type = request.POST.get("fuel_type", Vehicle.FuelType.DIESEL).strip()
        location = request.POST.get("location", "").strip()
        description = request.POST.get("description", "").strip()
        rental_price_raw = request.POST.get("rental_price_per_day", "0").strip()
        vehicle_image = request.FILES.get("vehicle_image")

        try:
            rental_price = Decimal(rental_price_raw)
            if rental_price <= 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            messages.error(request, "Please enter a valid positive daily rental price.")
            return redirect("owner_vehicles")

        if vehicle_image:
            import os
            ext = os.path.splitext(vehicle_image.name)[1].lower()
            if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
                messages.error(request, "Invalid image format. Allowed: JPG, JPEG, PNG, WEBP.")
                return redirect("owner_vehicles")
            if vehicle_image.size > 5 * 1024 * 1024:
                messages.error(request, "Image size must not exceed 5 MB.")
                return redirect("owner_vehicles")

        if action == "edit" and vehicle_id:
            vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
            vehicle.vehicle_type = vehicle_type or vehicle.vehicle_type
            vehicle.model_name = model_name or vehicle.model_name
            vehicle.capacity = capacity
            vehicle.fuel_type = fuel_type or vehicle.fuel_type
            vehicle.rental_price_per_day = rental_price
            vehicle.location = location or vehicle.location
            vehicle.description = description
            if vehicle_image:
                vehicle.vehicle_image = vehicle_image
            vehicle.save()
            messages.success(request, "Vehicle updated successfully.")
        else:
            if not registration_number or not model_name or not location:
                messages.error(request, "Registration number, model name, and location are required.")
                return redirect("owner_vehicles")
            if Vehicle.objects.filter(registration_number=registration_number).exists():
                messages.error(request, "A vehicle with this registration number already exists.")
                return redirect("owner_vehicles")
            Vehicle.objects.create(
                owner=request.user,
                vehicle_type=vehicle_type or Vehicle.VehicleType.OTHER,
                registration_number=registration_number,
                model_name=model_name,
                capacity=capacity,
                fuel_type=fuel_type,
                vehicle_image=vehicle_image,
                rental_price_per_day=rental_price,
                location=location,
                description=description,
            )
            messages.success(request, "Vehicle added successfully.")
        return redirect("owner_vehicles")

    vehicles_qs = Vehicle.objects.filter(owner=request.user).order_by("-created_at")
    return render(
        request,
        "owner/vehicles.html",
        {
            "user": request.user,
            "vehicles": vehicles_qs,
            "vehicle_types": Vehicle.VehicleType.choices,
            "fuel_types": Vehicle.FuelType.choices,
        },
    )


@role_required(User.Role.VEHICLE_OWNER)
def owner_rental_requests(request):
    if request.method == "POST":
        rental_id = request.POST.get("rental_id")
        decision = request.POST.get("decision")
        with transaction.atomic():
            rental = get_object_or_404(
                VehicleRental.objects.select_for_update(),
                id=rental_id,
                vehicle__owner=request.user,
                status=VehicleRental.Status.PENDING,
            )
            if decision == "accept":
                overlap = VehicleRental.objects.filter(
                    vehicle=rental.vehicle,
                    status=VehicleRental.Status.CONFIRMED,
                    start_date__lte=rental.end_date,
                    end_date__gte=rental.start_date,
                ).exclude(id=rental.id).exists()
                if overlap:
                    messages.error(request, "Cannot accept: overlapping confirmed booking exists.")
                else:
                    rental.status = VehicleRental.Status.CONFIRMED
                    rental.save(update_fields=["status"])
                    messages.success(request, f"Rental #{rental.id} confirmed.")
            elif decision == "reject":
                rental.status = VehicleRental.Status.CANCELLED
                rental.save(update_fields=["status"])
                messages.success(request, f"Rental #{rental.id} rejected.")
        return redirect("owner_rental_requests")

    requests_qs = (
        VehicleRental.objects.filter(
            vehicle__owner=request.user, status=VehicleRental.Status.PENDING
        )
        .select_related("vehicle", "customer")
        .order_by("-created_at")
    )
    return render(
        request,
        "owner/rental_requests.html",
        {
            "user": request.user,
            "rental_requests": requests_qs,
        },
    )


@role_required(User.Role.VEHICLE_OWNER)
def owner_rentals(request):
    if request.method == "POST":
        rental_id = request.POST.get("rental_id")
        rental = get_object_or_404(
            VehicleRental,
            id=rental_id,
            vehicle__owner=request.user,
            status=VehicleRental.Status.CONFIRMED,
        )
        rental.status = VehicleRental.Status.COMPLETED
        rental.save(update_fields=["status"])
        messages.success(request, f"Rental #{rental.id} marked as completed.")
        return redirect("owner_rentals")

    rentals_qs = (
        VehicleRental.objects.filter(vehicle__owner=request.user)
        .select_related("vehicle", "customer")
        .order_by("-created_at")
    )
    return render(
        request,
        "owner/rentals.html",
        {
            "user": request.user,
            "rentals": rentals_qs,
        },
    )


@role_required(User.Role.VEHICLE_OWNER)
def owner_earnings(request):
    rentals_qs = VehicleRental.objects.filter(vehicle__owner=request.user).select_related(
        "vehicle", "customer"
    )
    total_earnings = (
        rentals_qs.filter(status=VehicleRental.Status.COMPLETED).aggregate(
            total=Sum("total_amount")
        )["total"]
        or Decimal("0.00")
    )
    confirmed_earnings = (
        rentals_qs.filter(status=VehicleRental.Status.CONFIRMED).aggregate(
            total=Sum("total_amount")
        )["total"]
        or Decimal("0.00")
    )
    return render(
        request,
        "owner/earnings.html",
        {
            "user": request.user,
            "total_earnings": total_earnings,
            "confirmed_earnings": confirmed_earnings,
            "completed_rentals": rentals_qs.filter(status=VehicleRental.Status.COMPLETED).order_by("-created_at"),
        },
    )


@role_required(User.Role.VEHICLE_OWNER)
def owner_profile(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        whatsapp_number = request.POST.get("whatsapp_number", "").strip()

        if whatsapp_number and (not whatsapp_number.isdigit() or len(whatsapp_number) != 10):
            messages.error(request, "WhatsApp number must be 10 digits.")
        else:
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.email = email
            if whatsapp_number:
                request.user.whatsapp_number = whatsapp_number
            request.user.save(update_fields=["first_name", "last_name", "email", "whatsapp_number"])
            messages.success(request, "Profile updated successfully.")
        return redirect("owner_profile")

    return render(
        request,
        "owner/profile.html",
        {
            "user": request.user,
        },
    )





# ============================================================

# SELLER
# ============================================================

@login_required
def seller_dashboard(request):
    if request.user.role != User.Role.SELLER:
        return redirect("home")

    listings = MaterialListing.objects.filter(
        seller=request.user
    ).select_related("material")

    active_listings = listings.filter(
        is_available=True, quantity_available__gt=0
    ).count()
    total_listings = listings.count()

    seller_orders = Order.objects.filter(
        items__listing__seller=request.user
    ).distinct()
    total_orders = seller_orders.count()
    pending_orders = seller_orders.filter(
        status=Order.Status.PENDING
    ).count()

    total_earnings = OrderItem.objects.filter(
        listing__seller=request.user,
        order__status=Order.Status.DELIVERED,
    ).aggregate(total=Sum("subtotal"))["total"] or Decimal("0")

    recent_order_items = (
        OrderItem.objects.filter(listing__seller=request.user)
        .select_related("order", "order__customer", "listing", "listing__material")
        .order_by("-order__created_at", "-id")[:8]
    )

    top_materials = list(
        OrderItem.objects.filter(listing__seller=request.user)
        .values("listing__material__name")
        .annotate(sales=Sum("subtotal"), quantity_sold=Sum("quantity"))
        .order_by("-sales")[:5]
    )
    highest_sales = max(
        (item["sales"] or Decimal("0") for item in top_materials),
        default=Decimal("0"),
    )
    for item in top_materials:
        item["name"] = item.pop("listing__material__name")
        item["percentage"] = (
            round(float(item["sales"] or 0) / float(highest_sales) * 100)
            if highest_sales else 0
        )

    context = {
        "user": request.user,
        "total_listings": total_listings,
        "active_listings": active_listings,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "total_earnings": total_earnings,
        "recent_order_items": recent_order_items,
        "top_materials": top_materials,
        "material_listings": listings.order_by("-updated_at")[:5],
    }
    return render(request, "seller/dashboard.html", context)


@login_required
def seller_materials(request):
    if request.user.role != User.Role.SELLER:
        return redirect("home")

    if request.method == "POST":
        listing_id = request.POST.get("listing_id", "").strip()
        listing = get_object_or_404(
            MaterialListing, id=listing_id, seller=request.user
        )
        price_raw = request.POST.get("price_per_unit", "").strip()
        quantity_raw = request.POST.get("quantity_available", "").strip()
        location = request.POST.get("location", "").strip()
        description = request.POST.get("description", "").strip()
        is_available = request.POST.get("is_available") == "on"

        try:
            price = Decimal(price_raw)
            if not price.is_finite() or price <= 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            return JsonResponse({
                "success": False,
                "message": "Enter a valid price greater than zero.",
            }, status=400)

        try:
            quantity = Decimal(quantity_raw)
            if not quantity.is_finite() or quantity < 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            return JsonResponse({
                "success": False,
                "message": "Enter a valid quantity of zero or more.",
            }, status=400)

        if not location:
            return JsonResponse({
                "success": False, "message": "Location is required."
            }, status=400)
        if len(location) > 255:
            return JsonResponse({
                "success": False,
                "message": "Location must be 255 characters or fewer.",
            }, status=400)

        listing.price_per_unit = price
        listing.quantity_available = quantity
        listing.location = location
        listing.description = description
        listing.is_available = is_available and quantity > 0
        listing.save()
        return JsonResponse({
            "success": True,
            "message": f"{listing.material.name} updated successfully.",
        })

    material_listings = (
        MaterialListing.objects.filter(seller=request.user)
        .select_related("material")
        .order_by("-updated_at")
    )
    total_materials = material_listings.count()
    active_listings = material_listings.filter(is_available=True).count()
    low_stock = material_listings.filter(quantity_available__lt=40).count()
    total_stock = sum(
        (listing.quantity_available for listing in material_listings),
        Decimal("0"),
    )

    stock_colors = {
        "Coal": "#70462B",
        "Sand": "#D39A52",
        "Crushed Stone": "#81766C",
        "Fly Ash": "#A99B8C",
        "Soil": "#5E4935",
    }
    dot_classes = {
        "Coal": "coal-dot",
        "Sand": "sand-dot",
        "Crushed Stone": "stone-dot",
        "Fly Ash": "flyash-dot",
        "Soil": "soil-dot",
    }
    stock_data = []
    gradient_parts = []
    current_percentage = Decimal("0")

    for listing in material_listings:
        percentage = (
            listing.quantity_available / total_stock * Decimal("100")
            if total_stock > 0 else Decimal("0")
        )
        stock_data.append({
            "listing": listing,
            "percentage": percentage,
            "dot_class": dot_classes.get(listing.material.name, "soil-dot"),
        })
        if total_stock > 0:
            next_percentage = current_percentage + percentage
            color = stock_colors.get(listing.material.name, "#81766C")
            gradient_parts.append(
                f"{color} {current_percentage:.2f}% {next_percentage:.2f}%"
            )
            current_percentage = next_percentage

    stock_gradient = (
        ", ".join(gradient_parts) if gradient_parts else "#E8DED2 0% 100%"
    )

    return render(request, "seller/materials.html", {
        "user": request.user,
        "material_listings": material_listings,
        "total_materials": total_materials,
        "active_listings": active_listings,
        "low_stock": low_stock,
        "total_stock": total_stock,
        "stock_data": stock_data,
        "stock_gradient": stock_gradient,
    })


@login_required
def seller_add_materials(request):
    if request.user.role != User.Role.SELLER:
        return redirect("home")

    available_materials = Material.objects.filter(
        is_active=True
    ).order_by("name")
    form_data = {
        "material_id": "",
        "quantity_available": "",
        "price_per_unit": "",
        "location": "",
        "description": "",
    }

    if request.method == "POST":
        form_data = {
            "material_id": request.POST.get("material_id", "").strip(),
            "quantity_available": request.POST.get("quantity_available", "").strip(),
            "price_per_unit": request.POST.get("price_per_unit", "").strip(),
            "location": request.POST.get("location", "").strip(),
            "description": request.POST.get("description", "").strip(),
        }
        errors = []
        try:
            material = available_materials.get(pk=form_data["material_id"])
        except (Material.DoesNotExist, ValueError, TypeError):
            material = None
            errors.append("Please select a valid material.")

        try:
            quantity = Decimal(form_data["quantity_available"])
            if not quantity.is_finite() or quantity <= 0:
                errors.append("Quantity must be greater than zero.")
        except (InvalidOperation, ValueError):
            quantity = None
            errors.append("Enter a valid quantity.")

        try:
            price = Decimal(form_data["price_per_unit"])
            if not price.is_finite() or price <= 0:
                errors.append("Price must be greater than zero.")
        except (InvalidOperation, ValueError):
            price = None
            errors.append("Enter a valid price.")

        if not form_data["location"]:
            errors.append("Location is required.")
        elif len(form_data["location"]) > 255:
            errors.append("Location must be 255 characters or fewer.")
        if not errors:
            MaterialListing.objects.create(
                seller=request.user,
                material=material,
                quantity_available=quantity,
                price_per_unit=price,
                location=form_data["location"],
                description=form_data["description"],
                is_available=True,
            )
            messages.success(
                request, f"{material.name} has been added successfully."
            )
            return redirect("seller_add_materials")

        for error in errors:
            messages.error(request, error)

    return render(request, "seller/add_materials.html", {
        "user": request.user,
        "available_materials": available_materials,
        "form_data": form_data,
    })


@role_required(User.Role.SELLER)
def seller_order(request):
    if request.method == "POST":
        order_id = request.POST.get("order_id")
        new_status = request.POST.get("status")
        valid_transitions = {
            Order.Status.PENDING: {Order.Status.CONFIRMED, Order.Status.CANCELLED},
            Order.Status.CONFIRMED: {Order.Status.DELIVERED, Order.Status.CANCELLED},
        }
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                id=order_id,
                items__listing__seller=request.user,
            )
            allowed = valid_transitions.get(order.status, set())
            if new_status in allowed:
                if new_status == Order.Status.CANCELLED:
                    for item in order.items.select_related("listing").select_for_update():
                        item.listing.quantity_available += item.quantity
                        item.listing.is_available = True
                        item.listing.save(update_fields=["quantity_available", "is_available"])
                order.status = new_status
                order.save(update_fields=["status", "updated_at"])
                messages.success(request, f"Order #{order.id} updated to {order.get_status_display()}.")
            else:
                messages.error(request, "Invalid order status transition.")
        return redirect("seller_order")

    order_items = (
        OrderItem.objects.filter(listing__seller=request.user)
        .select_related("order", "order__customer", "listing", "listing__material")
        .order_by("-order__created_at")
    )
    return render(
        request,
        "seller/order.html",
        {
            "user": request.user,
            "order_items": order_items,
        },
    )


@role_required(User.Role.SELLER)
def seller_earning(request):
    seller_items = OrderItem.objects.filter(listing__seller=request.user).select_related(
        "order", "listing", "listing__material"
    )
    total_earnings = (
        seller_items.filter(order__status=Order.Status.DELIVERED).aggregate(
            total=Sum("subtotal")
        )["total"]
        or Decimal("0.00")
    )
    pending_earnings = (
        seller_items.filter(
            order__status__in=[Order.Status.PENDING, Order.Status.CONFIRMED]
        ).aggregate(total=Sum("subtotal"))["total"]
        or Decimal("0.00")
    )
    delivered_items = seller_items.filter(order__status=Order.Status.DELIVERED).order_by(
        "-order__created_at"
    )
    return render(
        request,
        "seller/earning.html",
        {
            "user": request.user,
            "total_earnings": total_earnings,
            "pending_earnings": pending_earnings,
            "delivered_items": delivered_items,
        },
    )


@role_required(User.Role.SELLER)
def seller_profile(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        whatsapp_number = request.POST.get("whatsapp_number", "").strip()

        if whatsapp_number and (not whatsapp_number.isdigit() or len(whatsapp_number) != 10):
            messages.error(request, "WhatsApp number must be 10 digits.")
        else:
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.email = email
            if whatsapp_number:
                request.user.whatsapp_number = whatsapp_number
            request.user.save(update_fields=["first_name", "last_name", "email", "whatsapp_number"])
            messages.success(request, "Profile updated successfully.")
        return redirect("seller_profile")

    return render(
        request,
        "seller/profile.html",
        {
            "user": request.user,
        },
    )
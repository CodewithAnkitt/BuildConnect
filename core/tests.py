from datetime import date, timedelta
from decimal import Decimal
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from .models import (
    DriverApplication,
    DriverJob,
    DriverProfile,
    Material,
    MaterialListing,
    Order,
    OrderItem,
    User,
    Vehicle,
    VehicleRental,
)


class BuildConnectBaseTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.customer = User.objects.create_user(
            username="cust1",
            password="StrongPassword123!",
            role=User.Role.CUSTOMER,
            phone_number="9000000001",
            whatsapp_number="9000000001",
            first_name="Cust",
            last_name="One",
            email="cust1@example.com",
        )
        self.seller = User.objects.create_user(
            username="sell1",
            password="StrongPassword123!",
            role=User.Role.SELLER,
            phone_number="9000000002",
            whatsapp_number="9000000002",
            first_name="Sell",
            last_name="One",
            email="sell1@example.com",
        )
        self.other_seller = User.objects.create_user(
            username="sell2",
            password="StrongPassword123!",
            role=User.Role.SELLER,
            phone_number="9000000005",
            whatsapp_number="9000000005",
        )
        self.driver = User.objects.create_user(
            username="drv1",
            password="StrongPassword123!",
            role=User.Role.DRIVER,
            phone_number="9000000003",
            whatsapp_number="9000000003",
            first_name="Drv",
            last_name="One",
        )
        self.owner = User.objects.create_user(
            username="own1",
            password="StrongPassword123!",
            role=User.Role.VEHICLE_OWNER,
            phone_number="9000000004",
            whatsapp_number="9000000004",
            first_name="Own",
            last_name="One",
        )
        self.other_owner = User.objects.create_user(
            username="own2",
            password="StrongPassword123!",
            role=User.Role.VEHICLE_OWNER,
            phone_number="9000000006",
            whatsapp_number="9000000006",
        )

        self.material = Material.objects.create(
            name="River Sand", unit=Material.Unit.TON, is_active=True
        )
        self.listing = MaterialListing.objects.create(
            seller=self.seller,
            material=self.material,
            quantity_available=Decimal("100.00"),
            price_per_unit=Decimal("500.00"),
            location="Mumbai",
            is_available=True,
        )
        self.vehicle = Vehicle.objects.create(
            owner=self.owner,
            vehicle_type=Vehicle.VehicleType.TIPPER,
            registration_number="MH01AB1234",
            model_name="Tata Prima",
            rental_price_per_day=Decimal("3000.00"),
            location="Mumbai",
            is_available=True,
        )
        self.job = DriverJob.objects.create(
            posted_by=self.owner,
            title="Tipper Driver Needed",
            description="Experienced driver for site transport",
            location="Mumbai",
            salary=Decimal("25000.00"),
            status=DriverJob.Status.OPEN,
        )


class AuthAndAuthorizationTests(BuildConnectBaseTestCase):
    def test_anonymous_redirected_to_login(self):
        resp = self.client.get(reverse("customer_dashboard"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp.url)

    def test_role_based_access_control(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse("seller_order")).status_code, 403)
        self.assertEqual(self.client.get(reverse("driver_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("owner_dashboard")).status_code, 403)

    def test_valid_login_and_logout(self):
        resp = self.client.post(
            reverse("login"),
            {
                "phone_number": "9000000001",
                "password": "StrongPassword123!",
                "role": "CUSTOMER",
            },
        )
        self.assertEqual(resp.status_code, 302)
        resp_logout = self.client.post(reverse("logout"))
        self.assertEqual(resp_logout.status_code, 302)


class CustomerModuleTests(BuildConnectBaseTestCase):
    def test_browse_materials_and_vehicles(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse("materials")).status_code, 200)
        self.assertEqual(self.client.get(reverse("vehicles")).status_code, 200)

    def test_order_creation_and_stock_consistency(self):
        self.client.force_login(self.customer)
        resp = self.client.post(
            reverse("create_order"),
            {
                "listing_id": self.listing.id,
                "quantity": "10",
                "delivery_address": "123 Site Road, Mumbai",
            },
        )
        self.assertIn(resp.status_code, (200, 302))
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, Decimal("90.00"))
        order = Order.objects.filter(customer=self.customer).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.total_amount, Decimal("5000.00"))

    def test_reject_order_exceeding_stock(self):
        self.client.force_login(self.customer)
        resp = self.client.post(
            reverse("create_order"),
            {
                "listing_id": self.listing.id,
                "quantity": "500",
                "delivery_address": "123 Site Road, Mumbai",
            },
        )
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, Decimal("100.00"))
        self.assertEqual(Order.objects.filter(customer=self.customer).count(), 0)


class SellerModuleTests(BuildConnectBaseTestCase):
    def test_seller_order_status_update_and_isolation(self):
        order = Order.objects.create(
            customer=self.customer,
            total_amount=Decimal("2500.00"),
            delivery_address="Site A",
            status=Order.Status.PENDING,
        )
        OrderItem.objects.create(
            order=order,
            listing=self.listing,
            quantity=Decimal("5.00"),
            unit_price=Decimal("500.00"),
            subtotal=Decimal("2500.00"),
        )
        # Other seller cannot update this order
        self.client.force_login(self.other_seller)
        resp_other = self.client.post(
            reverse("seller_order"),
            {"order_id": order.id, "status": Order.Status.CONFIRMED},
        )
        self.assertEqual(resp_other.status_code, 404)

        # Actual seller can confirm and deliver
        self.client.force_login(self.seller)
        self.client.post(
            reverse("seller_order"),
            {"order_id": order.id, "status": Order.Status.CONFIRMED},
        )
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CONFIRMED)


class DriverModuleTests(BuildConnectBaseTestCase):
    def test_driver_job_application_and_duplicate_prevention(self):
        self.client.force_login(self.driver)
        self.client.post(reverse("driver_jobs"), {"job_id": self.job.id})
        self.assertEqual(
            DriverApplication.objects.filter(job=self.job, driver=self.driver).count(),
            1,
        )
        # Duplicate application via view
        self.client.post(reverse("driver_jobs"), {"job_id": self.job.id})
        self.assertEqual(
            DriverApplication.objects.filter(job=self.job, driver=self.driver).count(),
            1,
        )

    def test_driver_profile_rejects_executable_upload(self):
        self.client.force_login(self.driver)
        bad_file = SimpleUploadedFile("malware.exe", b"MZ...", content_type="application/octet-stream")
        self.client.post(
            reverse("driver_profile"),
            {"licence_number": "MH1234567890", "licence_document": bad_file},
        )
        self.assertFalse(DriverProfile.objects.filter(driver=self.driver).exists())


class VehicleOwnerModuleTests(BuildConnectBaseTestCase):
    def test_owner_cannot_edit_other_owner_vehicle(self):
        self.client.force_login(self.other_owner)
        resp = self.client.post(
            reverse("owner_vehicles"),
            {
                "action": "edit",
                "vehicle_id": self.vehicle.id,
                "rental_price_per_day": "4000",
            },
        )
        self.assertEqual(resp.status_code, 404)

    def test_owner_accept_rental_prevents_overlap(self):
        start = date.today() + timedelta(days=1)
        end = date.today() + timedelta(days=3)
        r1 = VehicleRental.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            start_date=start,
            end_date=end,
            total_amount=Decimal("9000.00"),
            status=VehicleRental.Status.PENDING,
        )
        r2 = VehicleRental.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            start_date=start,
            end_date=end,
            total_amount=Decimal("9000.00"),
            status=VehicleRental.Status.PENDING,
        )
        self.client.force_login(self.owner)
        self.client.post(
            reverse("owner_rental_requests"),
            {"rental_id": r1.id, "decision": "accept"},
        )
        r1.refresh_from_db()
        self.assertEqual(r1.status, VehicleRental.Status.CONFIRMED)

        # Second overlapping request cannot be accepted
        self.client.post(
            reverse("owner_rental_requests"),
            {"rental_id": r2.id, "decision": "accept"},
        )
        r2.refresh_from_db()
        self.assertEqual(r2.status, VehicleRental.Status.PENDING)


class DatabaseIntegrityTests(BuildConnectBaseTestCase):
    def test_unique_driver_application_constraint(self):
        DriverApplication.objects.create(job=self.job, driver=self.driver)
        with self.assertRaises(IntegrityError):
            DriverApplication.objects.create(job=self.job, driver=self.driver)

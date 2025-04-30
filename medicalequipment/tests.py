from django.test import TestCase, Client
from medicalequipment.utils import haversine_distance
from django.urls import reverse
from medicalequipment.models import Equipment, Department, Location, Type, ItemReview, UserProfile, Collection, EquipmentUsageRequest
from medicalequipment.forms import AddEquipmentToCollectionForm
from django.contrib.auth.models import User, Group
import re

# Create your tests here.
class HaversineTests(TestCase):
    def test_london_to_tokyo(self):
        distance_between_london_and_tokyo = 9559.36 * 1000
        london = Location(name=None, latitude=51.5072, longitude=0.1276, floor=None)
        tokyo = Location(name=None, latitude=36.6764, longitude=360 - 139.6500, floor=None)
        accuracy = 100 * 1000 # 100km
        computed_dist = haversine_distance(london, tokyo)
        self.assertIs(abs(computed_dist - distance_between_london_and_tokyo) < accuracy, True)

class EquipmentSearchTest(TestCase):
    def setUp(self):
        self.radiology = Department.objects.create(name="Radiology")
        self.emergency = Department.objects.create(name="Emergency")

        self.xray = Type.objects.create(name="X-Ray Machine", description="Uses X-Rays to image the body, especially bones")
        self.mri = Type.objects.create(name="MRI Machine", description="Uses magnets to image the body, best to image tissue")
        self.defib = Type.objects.create(name="Defibrillator", description="Attempts to restore a normal heartbeat in the event of a heart attack")

        self.jpj = Location.objects.create(name="JPJ Arena", latitude=38.04611330536238, longitude=-78.50676903179848, floor=1)
        self.rice = Location.objects.create(name="Rice Hall", latitude=38.03179626640802, longitude=-78.51076006931363, floor=1)
        self.fontaine = Location.objects.create(name="Fontaine Research Park", latitude=38.02485860238736, longitude=-78.52588486561253, floor=1)
        self.hospital = Location.objects.create(name="UVA Hospital", latitude=38.03153699957678, longitude=-78.49849811586492, floor=2)

        self.item1 = Equipment.objects.create(type=self.xray, department=self.radiology, location=self.jpj, dropoff_location=self.hospital, is_checked_out=False)
        self.item2 = Equipment.objects.create(type=self.xray, department=self.radiology, location=self.rice, dropoff_location=self.hospital, is_checked_out=True)
        self.item3 = Equipment.objects.create(type=self.mri, department=self.radiology, location=self.fontaine, dropoff_location=self.hospital, is_checked_out=True)
        self.item4 = Equipment.objects.create(type=self.defib, department=self.emergency, location=self.hospital, dropoff_location=self.hospital, is_checked_out=False)

    def test_search_by_department(self):
        response = self.client.get(reverse('equipment_list'), {'department': self.radiology.pk})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "X-Ray Machine")
        self.assertContains(response, "MRI Machine")
        self.assertNotContains(response, "Defibrillator") # shouldn't be in radiology

    def test_search_by_location(self):
        response = self.client.get(reverse('equipment_list'), {'location': self.jpj.pk})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "X-Ray Machine")
        self.assertNotContains(response, "MRI Machine")
        self.assertNotContains(response, "Defibrillator")

    def test_search_by_name(self):
        response = self.client.get(reverse('equipment_list'), {'search': 'MRI'})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MRI Machine")
        self.assertNotContains(response, "X-Ray Machine")
        self.assertNotContains(response, "Defibrillator")

    def test_combined_search(self):
        response = self.client.get(reverse('equipment_list'), {'department': self.radiology.pk, 'location': self.jpj.pk})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "X-Ray Machine")
        self.assertNotContains(response, "MRI Machine")
        self.assertNotContains(response, "Defibrillator")

    def test_sortby_nearest(self):
        response = self.client.get(reverse('equipment_list'), {'sortby': 'nearest', 'latitude': 38.036018577670745, 'longitude': -78.50384033558811}) # at the rotunda

        # from the rotunda, we get the following distances (as the crow flies):
        # -UVA Hospital: 0.63km ~> item4
        # -Rice Hall: 0.78km ~> item2
        # -JPJ Arena: 1.18km ~> item1
        # -Fontaine Research Park: 2.33km ~> item3

        equipment_list = response.context_data['equipments']
        self.assertEqual(response.status_code, 200)
        self.assertEqual(equipment_list, [self.item4, self.item2, self.item1, self.item3])

class ReviewTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(username="john", password="testpass")
        UserProfile.objects.create(user=self.user)
        self.other_user = User.objects.create_user(username="jane", password="testpass")

        self.equipment_type = Type.objects.create(name="X-Ray Machine", description="Test device")
        self.department = Department.objects.create(name="Radiology")
        self.location = Location.objects.create(name="Room 101", latitude=0.0, longitude=0.0, floor="1")

        self.equipment = Equipment.objects.create(
            type=self.equipment_type,
            department=self.department,
            location=self.location,
            dropoff_location=self.location,
        )

        self.review_url = reverse('equipment_detail', args=[self.equipment.id])

    def test_review_submission_by_authenticated_user(self):
        self.client.login(username="john", password="testpass")

        response = self.client.post(self.review_url, {
            'review-rating': '5',
            'review-comment': 'Great equipment!',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ItemReview.objects.count(), 1)
        review = ItemReview.objects.first()
        self.assertEqual(review.comment, 'Great equipment!')
        self.assertEqual(review.user, self.user)

    def test_review_submission_blocked_for_unauthenticated_user(self):
        response = self.client.post(self.review_url, {
            'review-rating': '4',
            'review-comment': 'Trying to sneak in a review'
        })

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login", response.url)
        self.assertEqual(ItemReview.objects.count(), 0)

    def test_review_displayed_on_equipment_page(self):
        ItemReview.objects.create(
            equipment=self.equipment,
            user=self.user,
            rating=4,
            comment="Nice tool"
        )

        response = self.client.get(self.review_url)
        self.assertContains(response, "Nice tool")
        self.assertContains(response, "4")

    def test_user_can_delete_their_own_review(self):
        review = ItemReview.objects.create(
            equipment=self.equipment,
            user=self.user,
            rating=5,
            comment="Solid"
        )
        delete_url = reverse('delete_review', args=[review.id])
        self.client.login(username="john", password="testpass")

        response = self.client.post(delete_url)

        self.assertEqual(response.status_code, 302)
        self.assertFalse(ItemReview.objects.filter(id=review.id).exists())

    def test_user_cannot_delete_others_review(self):
        review = ItemReview.objects.create(
            equipment=self.equipment,
            user=self.other_user,
            rating=3,
            comment="Nope"
        )
        delete_url = reverse('delete_review', args=[review.id])
        self.client.login(username="john", password="testpass")

        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(ItemReview.objects.filter(id=review.id).exists())

class RoleBasedRedirectTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='john', password='testpass')
        UserProfile.objects.create(user=self.user)

    def test_patron_redirect(self):
        self.client.login(username='john', password='testpass')
        response = self.client.get(reverse('role_redirect'))
        self.assertRedirects(response, reverse('patron_dashboard'))

    def test_librarian_redirect(self):
        group = Group.objects.create(name='Librarian')
        self.user.groups.add(group)
        self.client.login(username='john', password='testpass')
        response = self.client.get(reverse('role_redirect'))
        self.assertRedirects(response, reverse('librarian_dashboard'))

class AddEquipmentToCollectionFormTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(username='creator', password='testpass')
        UserProfile.objects.create(user=self.creator, role='librarian')

        self.collection = Collection.objects.create(
            name='Test Collection',
            is_public=True,
            creator=self.creator
        )

        self.department = Department.objects.create(name='Radiology')
        self.location = Location.objects.create(name='Room 101')
        self.equipment_type = Type.objects.create(name='X-Ray')

        self.equipment = Equipment.objects.create(
            type=self.equipment_type,
            department=self.department,
            location=self.location,
            dropoff_location=self.location
        )

    def test_form_validity(self):
        form = AddEquipmentToCollectionForm(data={'equipment': self.equipment.id})
        self.assertTrue(form.is_valid())

class CollectionAccessRequestTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(username='creator', password='pass')
        self.requester = User.objects.create_user(username='requester', password='pass')

        UserProfile.objects.create(user=self.creator, role='librarian')
        UserProfile.objects.create(user=self.requester, role='patron')

        self.collection = Collection.objects.create(
            name='Private Collection',
            is_public=False,
            creator=self.creator
        )

    def test_request_access(self):
        self.client.login(username='requester', password='pass')
        response = self.client.post(reverse('collection_list'), {
            'request_access': f'{self.requester.id},{self.collection.id}'
        })

        self.assertEqual(response.status_code, 302)
        self.collection.refresh_from_db()
        self.assertIn(self.requester, self.collection.requesting_users.all())


class EquipmentCleanStatusTests(TestCase):
    def setUp(self):
        self.librarian = User.objects.create_user(username='lib', password='testpass')
        group = Group.objects.create(name='Librarian')
        self.librarian.groups.add(group)
        UserProfile.objects.create(user=self.librarian)
        self.department = Department.objects.create(name='Surgery')
        self.location = Location.objects.create(name='Room 202')
        self.equipment_type = Type.objects.create(name='MRI')
        self.equipment = Equipment.objects.create(
            type=self.equipment_type,
            department=self.department,
            location=self.location,
            dropoff_location=self.location
        )

    def test_mark_clean(self):
        self.client.login(username='lib', password='testpass')
        response = self.client.post(reverse('update_equipment_status', args=[self.equipment.id]), {'clean_status': 'clean'})
        self.assertEqual(response.status_code, 302)

class PromotePatronTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin', password='testpass', email='admin@example.com')
        self.patron = User.objects.create_user(username='patron', password='testpass')
        UserProfile.objects.create(user=self.patron)
        Group.objects.create(name='Librarian')

    def test_promote(self):
        self.client.login(username='admin', password='testpass')
        response = self.client.post(reverse('promote_user', args=[self.patron.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.patron.groups.filter(name='Librarian').exists())

class UsageRequestTests(TestCase):
    def setUp(self):
        self.librarian = User.objects.create_user(username='lib', password='testpass')
        group = Group.objects.create(name='Librarian')
        self.librarian.groups.add(group)
        UserProfile.objects.create(user=self.librarian)

        self.patron = User.objects.create_user(username='patron', password='testpass')
        UserProfile.objects.create(user=self.patron, role='patron')

        self.department = Department.objects.create(name='Radiology')
        self.location = Location.objects.create(name='Main', latitude=0.0, longitude=0.0)
        self.equipment_type = Type.objects.create(name='MRI', description='Magnetic Resonance Imaging')

        self.equipment = Equipment.objects.create(
            type=self.equipment_type,
            department=self.department,
            location=self.location,
            dropoff_location=self.location
        )

    def test_patron_request_and_librarian_approval(self):
        self.client.login(username='patron', password='testpass')

        response = self.client.post(reverse('request_usage'), {
            'equipment_id': self.equipment.id,
            'start_time': '2025-05-01T10:00',
            'end_time': '2025-05-01T12:00'
        })        

        request = EquipmentUsageRequest.objects.get(user=self.patron, equipment=self.equipment)

        self.client.logout()
        self.client.login(username='lib', password='testpass')
        response = self.client.post(reverse('approve_request', args=[request.id]))

        self.assertEqual(response.status_code, 302)

        request.refresh_from_db()
        self.assertEqual(request.status, 'approved')

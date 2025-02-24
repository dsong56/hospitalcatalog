from django.test import TestCase
from .utils import haversine_distance, Point
from django.urls import reverse
from .models import Equipment, Department

# Create your tests here.
class HaversineTests(TestCase):
    def test_london_to_tokyo(self):
        distance_between_london_and_tokyo = 9559.36 * 1000
        london = Point(51.5072, 0.1276)
        tokyo = Point(36.6764, 360 - 139.6500)
        accuracy = 100 * 1000
        computed_dist = haversine_distance(london, tokyo)
        self.assertIs(abs(computed_dist - distance_between_london_and_tokyo) < accuracy, True)

# Create your tests here.
class EquipmentSearchTest(TestCase):
    def setUp(self):
        self.radiology = Department.objects.create(name="Radiology")
        self.emergency = Department.objects.create(name="Emergency")

        Equipment.objects.create(name="X-Ray Machine", department=self.radiology, location="Room 101", is_checked_out=False)
        Equipment.objects.create(name="MRI Machine", department=self.radiology, location="Room 102", is_checked_out=True)
        Equipment.objects.create(name="Defibrillator", department=self.emergency, location="ER Ward", is_checked_out=False)

    def test_search_by_department(self):
        response = self.client.get(reverse('equipment_list'), {'department': self.radiology.id})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "X-Ray Machine")
        self.assertContains(response, "MRI Machine")
        self.assertNotContains(response, "Defibrillator") # shouldn't be in radiology

    def test_search_by_location(self):
        response = self.client.get(reverse('equipment_list'), {'location': 'Room 101'})
        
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
        response = self.client.get(reverse('equipment_list'), {'department': self.radiology.id, 'location': 'Room 101'})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "X-Ray Machine")
        self.assertNotContains(response, "MRI Machine")
        self.assertNotContains(response, "Defibrillator")

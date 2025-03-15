from django.test import TestCase
from medicalequipment.utils import haversine_distance
from django.urls import reverse
from medicalequipment.models import Equipment, Department, Location, Make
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

        self.xray = Make.objects.create(name="X-Ray Machine", description="Uses X-Rays to image the body, especially bones")
        self.mri = Make.objects.create(name="MRI Machine", description="Uses magnets to image the body, best to image tissue")
        self.defib = Make.objects.create(name="Defibrillator", description="Attempts to restore a normal heartbeat in the event of a heart attack")

        self.jpj = Location.objects.create(name="JPJ Arena", latitude=38.04611330536238, longitude=-78.50676903179848, floor=1)
        self.rice = Location.objects.create(name="Rice Hall", latitude=38.03179626640802, longitude=-78.51076006931363, floor=1)
        self.fontaine = Location.objects.create(name="Fontaine Research Park", latitude=38.02485860238736, longitude=-78.52588486561253, floor=1)
        self.hospital = Location.objects.create(name="UVA Hospital", latitude=38.03153699957678, longitude=-78.49849811586492, floor=2)

        self.item1 = Equipment.objects.create(make=self.xray, department=self.radiology, location=self.jpj, dropoff_location=self.hospital, is_checked_out=False)
        self.item2 = Equipment.objects.create(make=self.xray, department=self.radiology, location=self.rice, dropoff_location=self.hospital, is_checked_out=True)
        self.item3 = Equipment.objects.create(make=self.mri, department=self.radiology, location=self.fontaine, dropoff_location=self.hospital, is_checked_out=True)
        self.item4 = Equipment.objects.create(make=self.defib, department=self.emergency, location=self.hospital, dropoff_location=self.hospital, is_checked_out=False)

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

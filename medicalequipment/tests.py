from django.test import TestCase
from .utils import haversine_distance, Point

# Create your tests here.
class HaversineTests(TestCase):
    def test_london_to_tokyo(self):
        distance_between_london_and_tokyo = 9559.36 * 1000
        london = Point(51.5072, 0.1276)
        tokyo = Point(36.6764, 360 - 139.6500)
        accuracy = 100 * 1000
        computed_dist = haversine_distance(london, tokyo)
        self.assertIs(abs(computed_dist - distance_between_london_and_tokyo) < accuracy, True)

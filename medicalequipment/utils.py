from math import acos, cos, pi

class Point:
    def __init__(self, latitude, longitude, in_radians=False):
        self.lat = latitude
        self.long = longitude
        self.in_radians = in_radians

    def convert_to_rad(self):
        if not self.in_radians:
            self.lat = self.lat / 360 * 2 * pi
            self.long = self.long / 360 * 2 * pi
            self.in_radians = True

class TestEquipment:
    def __init__(self, id, type, location):
        self.id = id
        self.type = type
        self.location = location

# see: https://en.wikipedia.org/wiki/Haversine_formula
def haversine_distance(point1, point2):
    point1.convert_to_rad()
    point2.convert_to_rad()
    radius = 6378.0 * 1000 # radius in meters
    dlat = point2.lat - point1.lat
    dlong = point2.long - point1.long
    hav = lambda x : (1 - cos(x))/2
    ahav = lambda x : acos(1 - 2 * x)
    havtheta = hav(dlat) + cos(point1.lat) * cos(point2.lat) * hav(dlong)
    theta = ahav(havtheta)
    return radius * theta

def sort_equipment_by_distance(reference, equipment):
    distances = []
    for item in equipment:
        distance = haversine_distance(item.location, reference)
        distances.append(distance)
    # TODO: make this a little cleaner
    return [(item, distance) for distance, item in sorted(zip(distances, equipment))]
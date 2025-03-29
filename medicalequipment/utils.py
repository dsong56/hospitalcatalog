from math import acos, cos, pi

import logging
logger = logging.getLogger(__name__)

def convert_deg_to_rad(angle):
    return angle / 360 * 2 * pi

# see: https://en.wikipedia.org/wiki/Haversine_formula
def haversine_distance(point1, point2):
    lat1, long1 = convert_deg_to_rad(point1.latitude), convert_deg_to_rad(point1.longitude)
    lat2, long2 = convert_deg_to_rad(point2.latitude), convert_deg_to_rad(point2.longitude)
    radius = 6378.0 * 1000 # radius in meters
    dlat = lat2 - lat1
    dlong = long2 - long1
    hav = lambda x : (1 - cos(x))/2
    ahav = lambda x : acos(1 - 2 * x)
    havtheta = hav(dlat) + cos(lat1) * cos(lat2) * hav(dlong)
    theta = ahav(havtheta)
    return radius * theta

def sort_list1_by_list2(list1, list2):
    list_to_sort = [(item1, item2) for item1, item2 in zip(list1, list2)]
    sorted_list = [pair[0] for pair in sorted(list_to_sort, key=lambda pair: pair[1])]
    return sorted_list

def sortby_distance(curr_location, equipment):
    distances = []
    for item in equipment:
        distance = haversine_distance(item.location, curr_location)
        distances.append(distance)
    return sort_list1_by_list2(equipment, distances)

def sortby_alphabetic(equipment):
    names = []
    for item in equipment:
        name = item.type.name.lower()
        names.append(name)
    return sort_list1_by_list2(equipment, names)
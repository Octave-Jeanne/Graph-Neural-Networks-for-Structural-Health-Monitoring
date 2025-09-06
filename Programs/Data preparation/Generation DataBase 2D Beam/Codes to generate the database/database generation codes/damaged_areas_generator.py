# -*- coding: utf-8 -*-
"""
Created on Mon Apr 22 12:42:57 2024

@author: octav
"""

import random as rd


def generate_ball_area():
    ################################################################################################################################
    #Create a function defining a ball area with a random center contained in the nominal beam area and a radius between 0 and 1 m
    ################################################################################################################################
    x0=rd.randint(0, 1000)/100
    y0=rd.randint(0, 2000)/1000
    R=rd.randint(100, 1000)/1000
    def function(coordinates):
        x=coordinates[0]
        y=coordinates[1]
        
        #return ((x)**2)+((y)**2)-((rd.randint(0, 1000)/1000)**2)
        return ((x-x0)**2)+((y-y0)**2)-(R**2)
    return function

def generate_damage_magnitude(E_nominal):
    return round(E_nominal*(1-rd.uniform(0.000000001, 0.999999999)),4)
    
list_damaged_areas=[generate_ball_area() for i in range(3)]
list_damages_magnitudes=[generate_damage_magnitude(2) for i in range(3)]

#print(list_damages_magnitudes)

#print(list_damaged_areas[0](1,1))

f=generate_ball_area()

#print(f([0,0]))
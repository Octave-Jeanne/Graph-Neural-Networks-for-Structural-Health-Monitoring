# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 17:31:18 2024

@author: octav
"""

class Element_set():
    def __init__(self,name):
        self.name = name
        self.elements = []
        #The material properties of the set are taken None by default
        self.E = None
        self.mu = None
        self.d = None
        self.material_name = None
    
    def __str__(self):
        return f'Element set :\nName :\t{self.name}\nNumber of element :\t{len(self.elements)}\nMaterial name :\t{self.material_name}\nYoung Modulus :\t{self.E}\nPoisson coefficient :\t{self.mu}\nDamage :\t{self.d}'
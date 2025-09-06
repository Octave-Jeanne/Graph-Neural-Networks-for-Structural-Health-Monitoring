# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 19:22:01 2024

@author: octav
"""
import random as rd
import importlib

current_directory = __name__
current_directory = current_directory.strip('damage_function')
current_directory = current_directory.strip('__main__')



Node = importlib.import_module(current_directory+'node')
Element = importlib.import_module(current_directory+'element')
Element_Set = importlib.import_module(current_directory+'element_set')

class Damage_function():
    def __init__(self):
        self.x0=rd.randint(0, 1000)/100
        self.y0=rd.randint(0, 2000)/1000
        self.R=rd.randint(100, 1000)/1000
        self.magnitude = round(1-rd.uniform(0.000000001, 0.999999999),4)
        
    def damage(self, element):
        if self.element_in_damaged_area(element):
            return self.magnitude
        return 0
        
    def element_in_damaged_area(self,element):
        element_in_damaged_area = True
        for node in element.nodes:
            if (node.x - self.x0)**2 + (node.y - self.y0)>self.R:
                element_in_damaged_area = False
        return element_in_damaged_area
    
    def __str__(self):
        return f'Damage function : \nCircle with :\nx0 : {self.x0}\ty0 : {self.y0}\t R : {self.R}\nMagnitude : {self.magnitude}'
        
                
        
if __name__ == '__main__':
    f_d = Damage_function()
    nodes = [Node.Node(0, f_d.x0, f_d.y0), Node.Node(1, f_d.x0 + f_d.R/2, f_d.y0), Node.Node(2, f_d.x0 + f_d.R/2, f_d.y0)]
    element_1 = Element.Element(0, nodes)
    nodes = [Node.Node(0, f_d.x0+2*f_d.R, f_d.y0), Node.Node(1, f_d.x0 + f_d.R/2, f_d.y0), Node.Node(2, f_d.x0 + f_d.R/2, f_d.y0)]
    element_2 = Element.Element(0, nodes)
    
    
    print(f_d)
    print(f_d.damage(element_1))
    print(f_d.damage(element_2))

    
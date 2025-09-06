# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 17:32:00 2024

@author: octav
"""

class Element():
    def __init__(self,index,nodes):
        self.index = index
        self.nodes = nodes
        #Damage is None by default for convenience
        self.d = None

    def __str__(self):
        return f'FEM element :\n index :\t{self.index}\nnode 1 :\t{self.nodes[0].index}\nnode 2 :\t{self.nodes[1].index}\nnode 3 :\t{self.nodes[2].index}'
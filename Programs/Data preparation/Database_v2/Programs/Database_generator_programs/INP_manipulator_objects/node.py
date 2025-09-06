# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 17:33:00 2024

@author: octav
"""

class Node():
    def __init__(self,index,x,y):
        self.index = index
        self.x = x
        self.y = y
        
    
    def __str__(self):
        return f"FEM mesh node :\nindex :\t{self.index}\nx :\t{self.x}\ny :\t{self.y}\n"

# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 19:14:05 2024

@author: octav
"""

import random as rd
import importlib

current_directory = __name__
current_directory = current_directory.strip('damaged_mesh')
current_directory = current_directory.strip('__main__')


Node = importlib.import_module(current_directory+'node')
Element = importlib.import_module(current_directory+'element')
Element_Set = importlib.import_module(current_directory+'element_set')
Nominal_mesh = importlib.import_module(current_directory+'nominal_mesh')
Damage_function = importlib.import_module(current_directory+'damage_function')


class Damaged_mesh():
    def __init__(self, nominal_mesh, damage_functions):
        self.elements = [Element.Element(element.index, element.nodes) for element in nominal_mesh.elements]
        self.generate_damage(nominal_mesh, damage_functions)
        
        


    
    def generate_damage(self,nominal_mesh, damage_functions):
        self.sets = []
        assigned_elements = []
        for function_index, function in enumerate(damage_functions):
            #Set-1 is already taken for the boundary conditions
            
            set_name = f'Set-{function_index+2}'
            material_name = f'Damaged {function.magnitude}'
            material_name = material_name.split('.')
            material_name = material_name[0] + material_name[1]
            mu = nominal_mesh.nominal_set.mu
            d = function.magnitude
            E = (1-d)*nominal_mesh.nominal_set.E
            
            damaged_set = Element_Set.Element_set(set_name)
            damaged_set.material_name = material_name
            damaged_set.mu = mu
            damaged_set.d = d
            damaged_set.E = E
            
            for element in self.elements:
                element.d = function.damage(element)
                if element.d != 0 and element.index not in assigned_elements:
                    damaged_set.elements.append(element)
                    assigned_elements.append(element.index)
                    
            self.sets.append(damaged_set)
                    
        nominal_set = Element_Set.Element_set('Nominal-Set')
        nominal_set.E = nominal_mesh.nominal_set.E
        nominal_set.mu = nominal_mesh.nominal_set.mu
        nominal_set.material_name = nominal_mesh.nominal_set.material_name
        nominal_set.d = 0
        for element in self.elements:
            if element.d == 0 and element.index not in assigned_elements:
                nominal_set.elements.append(element)
                
        self.sets.append(nominal_set)
        
    def __str__(self):
        mes = f'Damaged mesh with the following sets :\n\n'
        for element_set in self.sets:
            mes += f'{element_set}\n\n'
        return mes
        
        
    
                
                    
if __name__ == '__main__':
    inp_file_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Data/Data_nominal/nominal.inp'
    nominal_mesh = Nominal_mesh.Nominal_mesh(inp_file_path)
    damage_functions = [Damage_function.Damage_function() for i in range(3)]
    mesh = Damaged_mesh(nominal_mesh, damage_functions)
    
    print(mesh)
            
        
        
        
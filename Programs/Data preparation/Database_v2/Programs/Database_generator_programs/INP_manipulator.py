"""
Created on Sat Jun  8 17:17:10 2024

@author: octav
"""
import os
import importlib

current_directory = __name__
current_directory = current_directory.strip('INP_manipulator')
current_directory = current_directory.strip('__main__')


Nominal_mesh = importlib.import_module(current_directory+'INP_manipulator_objects.nominal_mesh')
Damaged_mesh = importlib.import_module(current_directory+'INP_manipulator_objects.damaged_mesh')
Damage_function = importlib.import_module(current_directory+'INP_manipulator_objects.damage_function')
Load = importlib.import_module(current_directory+'INP_manipulator_objects.load')

class INP_manipulator():
    def __init__(self, nominal_inp_file_path):
        nominal_inp_file = open(nominal_inp_file_path, 'r')
        self.nominal_content = nominal_inp_file.readlines()
        nominal_inp_file.close()        
        self.clean_nominal_inp()
        
    def clean_nominal_inp(self):
        line_index = 0
        self.nodes_elements_and_node_sets_declaration = ''
        while '*Elset' not in self.nominal_content[line_index]:
            self.nodes_elements_and_node_sets_declaration += self.nominal_content[line_index]
            line_index +=1
        while '*End Part' not in self.nominal_content[line_index]:
            line_index +=1
        self.assembly_declaration_begin = ''
        
        while 'nset=Set-2' not in self.nominal_content[line_index]:
            self.assembly_declaration_begin += self.nominal_content[line_index]
            line_index += 1
            
        line_index += 1
            
        
        self.assembly_declaration_end = ''
        while '** MATERIALS' not in self.nominal_content[line_index]:
            line_index+=1
            self.assembly_declaration_end += self.nominal_content[line_index]
        line_index += 1
        self.assembly_declaration_end += self.nominal_content[line_index]
        
        self.boundary_conditions_declaration = ''
        while '** ---' not in self.nominal_content[line_index]:
            line_index += 1
        
        while '** LOADS' not in self.nominal_content[line_index]:
            self.boundary_conditions_declaration += self.nominal_content[line_index]
            line_index+=1
        self.boundary_conditions_declaration += self.nominal_content[line_index]
        line_index +=1
        self.boundary_conditions_declaration += self.nominal_content[line_index]
        
        self.end_content = ''
        while '** OUTPUT REQUESTS' not in self.nominal_content[line_index]:
            line_index += 1
        
        line_index += -1
        while line_index < len(self.nominal_content):
            self.end_content += self.nominal_content[line_index]
            line_index += 1
        
       
            
        
    def create_custom_inp(self, mesh, load, saving_path, file_name):
        elsets_and_sections_declaration, materials_declaration = self.declare_element_sets(mesh)
        load_node_set_declaration, load_declaration = self.declare_load(load)
        
        custom_inp_content = self.nodes_elements_and_node_sets_declaration
        custom_inp_content += elsets_and_sections_declaration
        custom_inp_content += self.assembly_declaration_begin
        custom_inp_content += load_node_set_declaration
        custom_inp_content += self.assembly_declaration_end
        custom_inp_content += materials_declaration
        custom_inp_content += self.boundary_conditions_declaration
        custom_inp_content += load_declaration
        custom_inp_content += self.end_content
        self.save_inp_content(custom_inp_content, saving_path, file_name)
    
    
    def declare_element_sets(self, mesh):
        elsets_declaration = ''
        sections_declaration = ''
        materials_declaration = ''
        for element_set in mesh.sets:
            elsets_declaration += self.declare_elset(element_set)
            sections_declaration += self.declare_section(element_set)
            materials_declaration += self.declare_material(element_set)
            
        
        elsets_and_sections_declaration = elsets_declaration + sections_declaration
        
        return elsets_and_sections_declaration, materials_declaration
    
    def declare_elset(self, element_set):
        mes = f'*Elset, elset={element_set.name}\n'
        for element_index, element in enumerate(element_set.elements):
            mes +=f'{element.index}'
            if element_index < len(element_set.elements)-1:
                mes += ',\n'
            else:
                mes += '\n'
        return mes
    
    def declare_section(self, element_set):
        return f'**Section : {element_set.material_name}\n*Solid Section, elset={element_set.name},material={element_set.material_name}\n,\n'
    
    
    def declare_material(self, element_set):
        mes = f'*Material, name={element_set.material_name}\n'
        mes += f'*Density\n8000.,\n'
        mes += f'*Elastic\n{element_set.E},{element_set.mu}\n'
        return mes
    
        
                
    def declare_load(self, load):
        load_node_set_declaration = '*Nset, nset=Set-2, instance="Nominal Beam-1"\n'
        load_node_set_declaration += f'{load.node},\n'
        load_declaration = '** Name: Force   Type: Concentrated force\n*Cload\n'
        load_declaration += f'Set-2'
        if load.Fx != 0:
            load_declaration += f',1,{load.Fx}\n'
        
        if load.Fy != 0:
            load_declaration += f',2,{load.Fy}\n'
        return load_node_set_declaration, load_declaration
    
    def save_inp_content(self, custom_inp_content, saving_path, file_name):
         # Check if the file already exists
        if os.path.exists(f"{saving_path}/{file_name}.txt"):
            # If the file exists, delete it
            os.remove(f"{saving_path}/{file_name}.txt")
            # Check if the file already exists
        if os.path.exists(f"{saving_path}/{file_name}.inp"):
            # If the file exists, delete it
            os.remove(f"{saving_path}/{file_name}.inp")
        os.makedirs(saving_path, exist_ok = True)
        with open(f"{saving_path}/{file_name}.txt", "w") as file:
            file.write(custom_inp_content)
        
        #Rename the saved file to add the inp extension
        os.rename(f"{saving_path}/{file_name}.txt", f"{saving_path}/{file_name}.inp")
        
        
    
            
        
            
            
        
        
        







if __name__ == '__main__':
    nominal_inp_file_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Data/Data_nominal/nominal.inp'
    inp_manipulator = INP_manipulator(nominal_inp_file_path)
    nominal_mesh = Nominal_mesh.Nominal_mesh(nominal_inp_file_path)
    damage_functions = [Damage_function.Damage_function() for i in range(3)]
    mesh = Damaged_mesh.Damaged_mesh(nominal_mesh, damage_functions)
    
    load = Load.Load(0,-10000,2121)
    saving_path = 'Test_saving_inp'
    file_name = 'test'
    
    
    
    inp_manipulator.create_custom_inp(mesh, load, saving_path, file_name)
    print("Done")
    
    
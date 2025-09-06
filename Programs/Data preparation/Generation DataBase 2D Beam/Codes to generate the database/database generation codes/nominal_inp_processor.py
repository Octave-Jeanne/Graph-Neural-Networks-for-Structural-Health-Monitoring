# -*- coding: utf-8 -*-
"""
This code is meant to modify the inp file of the nominal beam in order to create a damaged beam inp file.
"""

import os
from damaged_areas_generator import generate_ball_area,generate_damage_magnitude


class Processor_nominal_inp():
    def __init__(self,nominal_inp_path,inp_folder_path,odb_folder_path):
        
        ##########################################
        #initiate the parts of the custom inp file
        ##########################################
        self.odb_folder_path=odb_folder_path
            
        self.save_path=inp_folder_path
        
        #Puts the text of the nominal inp file in a variable
        nominal_inp_file=open(nominal_inp_path,'r')
        self.nominal_inp_content=nominal_inp_file.readlines()
        nominal_inp_file.close()
        
        #Takes all that is needed to generate the damaged model inp files from the nominal inp file text
        #print(self.nominal_inp_content)
        index_end=self.nominal_inp_content.index( '4000, 2121, 2120, 2019\n')
        self.heading_begining=self.nominal_inp_content[0]
        self.heading_and_elements_def=self.nominal_inp_content[2:index_end+1]
        self.sets_def=''
        self.section_def=''
        index_begining=self.nominal_inp_content.index('*End Part\n')
        index_end=self.nominal_inp_content.index(' 2e+11, 0.3\n')
        self.end_part_and_begining_materials_def=self.nominal_inp_content[index_begining:index_end+1]
        self.custom_materials_def=''
        self.end_file=self.nominal_inp_content[index_end+1:]
        
        ###########################
        #initiate custom attributes
        ###########################
        
        #list to avoid creating duplicate of the same damaged material
        self.list_damages_magnitudes=[]
        
        #list of nodes with elements in the format [node index,x,y]
        self.nodes=[]
        index_begining=self.nominal_inp_content.index('*Node\n')
        index_end=self.nominal_inp_content.index('*Element, type=CPS3\n')
        for i in range(index_begining+1,index_end):
            line=self.nominal_inp_content[i].strip('\n').split(',')
            self.nodes.append([int(line[0]),float(line[1]),float(line[2])])
        
        
        
        #list of elements with elements in the format [element index, node 1 index, node 2 index, node 3 index]
        self.elements=[]
        index_begining=self.nominal_inp_content.index('*Element, type=CPS3\n')
        index_end=self.nominal_inp_content.index('*Nset, nset=Set-1, generate\n')
        
        for i in range(index_begining+1,index_end):
            line=self.nominal_inp_content[i].strip('\n').split(',')
            self.elements.append([int(k) for k in line])
            
        #list of elements used in damaged areas ( will be used to select all the non-damaged elements)
        self.damaged_elements=[]
        
        
        
    def create_material(self,damage_magnitude):
        ############################################################
        #Write the definition of the custom material in the inp file
        ############################################################
        
        #Save damage magnitude to avoid duplicating materials
        self.list_damages_magnitudes.append(damage_magnitude)
        damage_magnitude_for_name=str(damage_magnitude).split('.')[0]+str(damage_magnitude).split('.')[1]
        material_name=f'"Steel ODG damaged {damage_magnitude_for_name}"'
        material_name=material_name.strip('.')
        E_damaged=damage_magnitude
        material_def=f'\n*Material, name={material_name}\n*Density\n8000.,\n*Elastic\n{E_damaged}e+11, 0.3\n'
        material_def+='** ----------------------------------------------------------------\n**'
        self.custom_materials_def+=material_def
        
        
    def node_in_area(self,area_function,node_index):
        #########################################################################
        #Evaluate if a node is in the area defined by the given area function
        #########################################################################
        if area_function([self.nodes[node_index-1][1],self.nodes[node_index-1][2]])>0:
            return False
        #print(area_function([self.nodes[node_index-1][1],self.nodes[node_index-1][2]]))

        return True
        
        
        
    
    def element_in_area(self,area_function,element_index):
        #########################################################################
        #Evaluate if an element is in the area defined by the given area function
        #########################################################################
        #If the element is already a part of an other damaged area then it is not considered
        if element_index in self.damaged_elements:
            return False
        
        #If every node of the element is in the area then the element is in the area
        for node_index in self.elements[element_index-1][1:]:
            if not self.node_in_area(area_function,node_index):
                return False
        self.damaged_elements.append(element_index)
        return True
        
        
    def define_damaged_area(self,area_function,damage_magnitude):
        ################################################
        #Write the definition of the custom damaged area
        ################################################
        
        #List containing the index of the elements in the area
        area_elements=[]
        
        #If the corresponding damaged material do not exist then create it
        if damage_magnitude not in self.list_damages_magnitudes:
            self.create_material(damage_magnitude)
        
        #Find all the elements in the damaged area
        for element in self.elements:
            if self.element_in_area(area_function, element[0]):
                area_elements.append(element[0])
        if len(area_elements)!=0:
            element_set_def=f'*Elset, elset=Set-{area_elements[0]}\n'
            for element_index in area_elements:
                element_set_def+=f'{element_index},\n'
            
            element_set_def=element_set_def[:-2]+'\n'
            damage_magnitude_for_name=str(damage_magnitude).split('.')[0]+str(damage_magnitude).split('.')[1]

            section_name=f'Damaged section {area_elements[0]}'
            material_name=f"Steel ODG damaged {damage_magnitude_for_name}"
            section_def=f'** Section: {section_name}\n*Solid Section, elset=Set-{area_elements[0]},material="{material_name}"\n,\n'
            
            self.sets_def+=element_set_def
            self.section_def+=section_def
            
        
    def define_nominal_area(self):
        #########################################
        #Write the definition of the nominal area
        #########################################
        element_set_def='*Elset, elset=Nominal-Set\n'
        for element in self.elements:
            #If the element is not damaged then it is part of the nominal set
            if element[0] not in self.damaged_elements:
                element_set_def+=f'{element[0]},\n'
        #Removes the ',' at the end of the set declaration
        element_set_def=element_set_def[:-2]+'\n'
        section_def='** Section: Nominal section\n*Solid Section, elset=Nominal-Set,material="Steel ODG"\n,\n'
        self.sets_def+=element_set_def
        self.section_def+=section_def
        
                
                
    def generate_inp_file(self,list_damages_areas,list_damages_magnitudes,file_name,job_name,model_name):
        #####################################################
        #Modify the nominal inp file to add the damaged areas
        #####################################################
        
        #Initialize the attributes to be modified
        self.heading_title=''
        self.sets_def=''
        self.section_def=''
        self.custom_materials_def=''
        self.list_damages_magnitudes=[]
        self.damaged_elements=[]
        
        
        #Complete the heading
        self.heading_title=f'** Job name: {job_name} Model name: {model_name}\n'
        
        #Create the inp code to define the damaged areas and their properties
        for i in range(len(list_damages_areas)):
            self.define_damaged_area(list_damages_areas[i], list_damages_magnitudes[i])
        #Create the inp code to define the nominal area
        self.define_nominal_area()
        
        #Write the whole inp file
        file_content=self.heading_begining+self.heading_title
        for i in self.heading_and_elements_def:
            file_content+=str(i)
        file_content+=self.sets_def+self.section_def
        for i in self.end_part_and_begining_materials_def:
            file_content+=str(i)
        file_content+='**\n** ----------------------------------------------------------------\n**'
        file_content+=self.custom_materials_def
        for i in self.end_file:
            file_content+=str(i)
        
        #Specification to indicate that the stress datas should be calculated at the nodes
        #stress_specification = "*OUTPUT, FIELD, VARIABLE=PRESELECT\n*ELEMENT OUTPUT, ELSET=ALL, S\n*NODE OUTPUT, NSET=ALL, S\n"
        
        # print(stress_specification)
        # x=input()
        # print(file_content[-100:-11])
        # print("\n\n")
        # print(file_content[-11:])
        # x=input()
        #file_content=file_content[:-11]+stress_specification+file_content[-11:]
        # print(file_content[-100:])
        # x=input()
        
        
        
        #print(file_content)
            
        #Add the path to the odb folder in the inp file 
        
        #file_content+=f"\n*DATABASE\nbinary\noutput, odbFile={self.odb_folder_path}/{file_name}.odb"
            
        # Check if the file already exists
        if os.path.exists(f"{self.save_path}/{file_name}.txt"):
            # If the file exists, delete it
            os.remove(f"{self.save_path}/{file_name}.txt")
            # Check if the file already exists
        if os.path.exists(f"{self.save_path}/{file_name}.inp"):
            # If the file exists, delete it
            os.remove(f"{self.save_path}/{file_name}.inp")
        #Save the inp code in a txt format so that we can write in it
        with open(f"{self.save_path}/{file_name}.txt", "w") as file:
            file.write(file_content)
        
        #Rename the saved file to add the inp extension
        os.rename(f"{self.save_path}/{file_name}.txt", f"{self.save_path}/{file_name}.inp")
        
        
       
        
        
        
        
        
    
        
        
        
        
#nominal_inp_path = "C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/Nominal 2D Beam/nominal.inp"
# processor=Processor_nominal_inp(nominal_inp_path)

# ###################################
# #Test
# ###################################

# list_damages_areas=[generate_ball_area() for i in range(3)]
# list_damages_magnitudes=[generate_damage_magnitude(2) for i in range(3)]

# file_name='test_random_damages'
# job_name='job-test'
# model_name='test-model'

# processor.generate_inp_file(list_damages_areas, list_damages_magnitudes, file_name, job_name, model_name)




    
        
        
    
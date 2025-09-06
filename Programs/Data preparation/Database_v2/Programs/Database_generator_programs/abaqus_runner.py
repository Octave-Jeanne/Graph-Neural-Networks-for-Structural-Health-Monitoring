# -*- coding: utf-8 -*-
"""
Created on Sun Jun  9 17:48:06 2024

@author: octav
"""
import subprocess
import random as rd
import os
import sys
import time

class Abaqus_runner():
    def __init__(self):
        pass
    
    def generate_odb_from_inp(self,data_folder_path, job_name):
        inp_file_names = []
        for file_name in os.listdir(data_folder_path):
            if file_name.endswith('.inp'):
                inp_file_names.append(file_name)
            else:
                os.remove(os.path.join(data_folder_path,file_name))
        
        for inp_file_name in inp_file_names:
            local_job_name = job_name + inp_file_name.strip('.inp')
            path_inp = os.path.join(data_folder_path, inp_file_name)
            cmd=f'abaqus job={local_job_name} input="{path_inp}"'
            subprocess.run(cmd, shell=True,cwd=data_folder_path)
            
            ###############################################################################################
            #If the code freezes it means that the windows command terminal is waiting for clarification
            #To fix this kill the code and the kernel. Then delete all the files from the odb files folder.
            ###############################################################################################
            
            # Time break to let some processes finish on Abaqus
            print('\nTime break, Abaqus is closing files...')
            time.sleep(10)
        
    
        
if __name__ == '__main__':
    runner = Abaqus_runner()
    data_folder_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Programs/Database_generator_programs/Test_saving_inp'
    datas_folder_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Programs/Database_generator_programs'
    job_name = 'job_'
    runner.generate_odb_from_inp(data_folder_path, job_name)
    print("odb generated")
        
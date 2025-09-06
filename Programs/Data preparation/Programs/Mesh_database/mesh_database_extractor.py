import os
import importlib

current_directory = __name__
current_directory = current_directory.replace('raw_data_loader', '')
current_directory = current_directory.replace('__main__','')

Mesh_extractor = importlib.import_module(current_directory+'Mesh_objects.mesh_extractor')



class Mesh_database_extractor():
    def __init__(self):
        self.mesh_extractor = Mesh_extractor.Mesh_extractor()

    #Create a raw_data object based on the saved csv files in the given folder
    def extract_mesh_database(self, raw_data_folder_path, destination_folder_path):
        inp_folder_path, nominal_folder_path, results_folder_path, mesh_database_folder_path = self.manage_path(raw_data_folder_path, destination_folder_path)
        self.extract(inp_folder_path, nominal_folder_path, results_folder_path, mesh_database_folder_path)

    #Create the path and directions that atre necessary for the extraction
    @staticmethod
    def manage_path(raw_data_folder_path, destination_folder_path):
        inp_folder_path = os.path.join(raw_data_folder_path, 'inp_files')
        nominal_folder_path = os.path.join(raw_data_folder_path, 'nominal_files')
        results_folder_path = os.path.join(raw_data_folder_path, 'result_files')

        mesh_database_folder_path = os.path.join(destination_folder_path, 'Mesh_database')
        os.makedirs(mesh_database_folder_path, exist_ok = True)

        return inp_folder_path, nominal_folder_path, results_folder_path, mesh_database_folder_path

    def extract(self, inp_folder_path, nominal_folder_path, results_folder_path, mesh_database_folder_path):
        self.extract_nominal_mesh(nominal_folder_path, mesh_database_folder_path)
        self.extract_damaged_meshes(inp_folder_path, results_folder_path, mesh_database_folder_path)

    #Extract save and plot the nominal mesh
    def extract_nominal_mesh(self, nominal_folder_path, mesh_database_folder_path):
        index = 'nominal'

        saving_folder_path = os.path.join(mesh_database_folder_path, f'Data_{index}')
        os.makedirs(saving_folder_path, exist_ok = True)
        inp_file_path = os.path.join(nominal_folder_path, 'nominal.inp')
        result_file_path = os.path.join(nominal_folder_path, f'Nominal_job_variables_data.txt')

        self.mesh_extractor.process_mesh(inp_file_path, result_file_path, saving_folder_path, index)

    #Extract save and plot all the damaged meshes
    def extract_damaged_meshes(self, inp_folder_path, results_folder_path, mesh_database_folder_path):
        for inp_file_name in os.listdir(inp_folder_path):
            index = inp_file_name.strip('.inp').split('_')[-1]

            saving_folder_path = os.path.join(mesh_database_folder_path, f'Data_{index}')
            os.makedirs(saving_folder_path, exist_ok = True)
            inp_file_path = os.path.join(inp_folder_path, inp_file_name)
            result_file_path = os.path.join(results_folder_path, f'job_damaged_analysis_{index}_variables_data.txt')

            self.mesh_extractor.process_mesh(inp_file_path, result_file_path, saving_folder_path, index)
            


if __name__ == '__main__':
    mesh_database_extractor = Mesh_database_extractor()
    raw_data_folder_path = '/teamspace/studios/this_studio/Data/Raw data'
    destination_folder_path = os.path.join('/teamspace/studios/this_studio', 'Mesh_database')
    mesh_database_extractor.extract_mesh_database(raw_data_folder_path, destination_folder_path)

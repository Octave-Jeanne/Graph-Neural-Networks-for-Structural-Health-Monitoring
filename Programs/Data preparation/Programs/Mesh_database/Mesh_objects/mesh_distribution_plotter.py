import matplotlib.pyplot as plt

class Mesh_distribution_plotter():
    def __init__(self):
        pass

    
    def plot(self, raw_data, field, delta = ''):
        field_distribution = self.plot_without_labels(raw_data, field)
        plt.title(f'Data {raw_data.index} - {delta}{field}')
        units = 'm'
        number_type = 'nodes'
        if field in 'd':
            units = ''
            number_type = 'elements'
        plt.xlabel(f'{delta}{field} ({units})')
        plt.ylabel(f'Number of {number_type}')
        return field_distribution


    
    #Plot the specified field distribution without any title or labels
    #This method is meant to be used in "plot"
    #Or by the "raw_data_media_processor" in the context of a larger plot
    def plot_without_labels(self, raw_data, field):
        field_distribution = self.get_field_distribution(raw_data, field)
        plt.hist(field_distribution, bins=30, color='blue', edgecolor='black')
        return field_distribution

    #Get the field distribution
    #This method is meant to be used in "plot_without_labels"
    #or by the "raw_data_media_processor" to be a part of a bigger plot
    @staticmethod
    def get_field_distribution(raw_data, field):
        if field in 'd':
            return [element.d for element in raw_data.elements]

        elif field in 'u1':
            return [node.u1 for node in raw_data.nodes]

        elif field in 'u2':
            return [node.u2 for node in raw_data.nodes]


        else:
            return [node.magnitude_u for node in raw_data.nodes]

            



    
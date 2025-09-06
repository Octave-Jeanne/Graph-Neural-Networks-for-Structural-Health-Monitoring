class Metric_avg():
    def __init__(self, metric_name):
        self.metric_name = metric_name
    
    def compute_metric(self, metric_values_list):
        return sum(metric_values_list) / len(metric_values_list)

    def __str__(self):
        return f'{self.metric_name}_avg'


class Progress():
    def __init__(self, default_value, train_loss_sequence_length):
        self.train_loss_sequence = []
        self.default_value = default_value
        self.train_loss_sequence_length = train_loss_sequence_length

    def compute_metric(self, avg_train_loss):
        self.update_train_loss_sequence(avg_train_loss)
        if len(self.train_loss_sequence)<self.train_loss_sequence_length:
            return self.default_value
        
        return 1000*((sum(self.train_loss_sequence)/(len(self.train_loss_sequence)*min(self.train_loss_sequence)))-1)
        

    def update_train_loss_sequence(self, avg_train_loss):
        if len(self.train_loss_sequence)>=self.train_loss_sequence_length:
            self.train_loss_sequence.pop(0)
        self.train_loss_sequence.append(avg_train_loss)

    def __str__(self):
        return 'Progress'


class Generalization_loss():
    def __init__(self):
        self.validation_loss_min = None
    
    def compute_metric(self, avg_validation_loss):
        if self.validation_loss_min == None or avg_validation_loss<self.validation_loss_min:
            self.validation_loss_min = avg_validation_loss
        
        return 100*((avg_validation_loss / self.validation_loss_min) - 1)

    def __str__(self):
        return 'Generalization_loss'


class Generalization_loss_progress_ratio():
    def __init__(self, default_value):
        self.default_value = default_value
    
    def compute_metric(self, generalization_loss_progress_ratio_args):
        generalization_loss = generalization_loss_progress_ratio_args[0]
        progress = generalization_loss_progress_ratio_args[1]
        if progress == 0:
            return self.default_value
        return generalization_loss / progress
    
    def __str__(self):
        return 'Generalization_loss_progress_ratio'

from torch import nn
import torch
from torch_scatter import scatter_add


class Dirichlet_energy(nn.Module):
    def __init__(self):
        super().__init__()
    
    #Compute the Dirichlet energy of the graph x and assign it to its global state y
    def forward(self, x):
        device = x.x.device  # Ensure all tensors are on the same device as x.x

        # Clone x and move to the correct device
        x_copy = x.clone()

        # Compute edge attributes on the correct device
        x_copy.edge_attr = ((x.x[x.edge_index[0] - 1] - x.x[x.edge_index[1] - 1])**2).to(device)
        x_copy.edge_attr = x_copy.edge_attr.sum(1).unsqueeze(1)

        # Create arrange_tensor on the same device
        #arrange_tensor = torch.arange(x_copy.num_nodes, device=device).unsqueeze(1)
        
        x.y = torch.zeros(x.x.size()).to(x.x.device)
        x.y = scatter_add(x_copy.edge_attr, x_copy.edge_index[1] - 1, dim=0, dim_size=x.x.size(0))
        x.y = x.y + scatter_add(x_copy.edge_attr, x_copy.edge_index[0] - 1, dim=0, dim_size=x.x.size(0))
        x.y = x.y.sum()/len(x.y)

        # Compute masks on the correct device
        #mask_0 = (x_copy.edge_index[0] == arrange_tensor).to(device)
        #mask_1 = (x_copy.edge_index[1] == arrange_tensor).to(device)
        
        # Compute new node attributes
        #x_copy.x = torch.matmul(mask_0.float(), x_copy.edge_attr) + torch.matmul(mask_1.float(), x_copy.edge_attr)

        # Compute global state
        #x.y = x_copy.x.sum() / len(x_copy.x)

        return x
    
    def __str__(self):
        return 'Dirichlet Energy'



if __name__ == '__main__':

    from torch_geometric.data import Data

    dirichlet_energy = Dirichlet_energy()

    edge_index = torch.tensor([[1,2,3],
                                [2,3,1]])

    x = torch.tensor([[1],
                    [2],
                    [3]], dtype = torch.float32)

    data = Data(x = x, edge_index = edge_index)


    data = dirichlet_energy(data)

    print(data.y)

    






    
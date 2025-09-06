class Node():
    def __init__(self,index,x,y):
        self.index = index
        self.x = x
        self.y = y
        #Displacement properties are set null by default for convenience
        self.magnitude_u = 0
        self.u1 = 0
        self.u2 = 0

    
    def __str__(self):
        return f"FEM mesh node :\nindex :\t{self.index}\nx :\t{self.x}\ny :\t{self.y}\n||u|| :\t{self.magnitude_u}\nu1 :\t{self.u1}\nu2 :\t{self.u2}"

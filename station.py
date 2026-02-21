class station:
    #Finch ID: String, VMC ID: String, departure times: array<int>, pin int, LED coords: array<int> [High:Low]
    def __init__(self, d1id, d0id, dt, ledc):
        self.d1id = d1id
        self.d0id = d0id
        self.dt = dt
        self.ledc = ledc
    def set_dt(self, dt): #For updating, everything else stays relatively constant as long as initialization is good.
        self.dt = dt
    def set_d0id(self, d0id):
        self.d0id = d0id
    def set_d1id(self, d1id):
        self.d1id = d1id
    def get_d0id(self):
        return self.d0id
    def get_d1id(self):
        return self.d1id
    def get_ledc(self):
        return self.ledc
    def __repr__(self):#Debugging more than display
        return f"|{self.d0id}, {self.d1id}, {self.dt}, {self.ledc}|\n"

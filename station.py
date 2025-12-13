class station:
    #Finch ID: String, VMC ID: String, departure times: array<int>, pin int, LED coords: array<int> [High:Low]
    def __init__(self, fid, vmcid, dt, ledc):
        self.fid = fid
        self.vmcid = vmcid
        self.dt = dt
        self.ledc = ledc
    def set_dt(self, dt): #For updating, everything else stays relatively constant as long as initialization is good.
        self.dt = dt
    def set_fid(self, fid):
        self.fid = fid
    def set_vmcid(self, vmcid):
        self.vmcid = vmcid
    def get_fid(self):
        return self.fid
    def get_vmcid(self):
        return self.vmcid
    def get_ledc(self):
        return self.ledc
    def __repr__(self):#Debugging more than display
        return f"|{self.fid}, {self.vmcid}, {self.dt}, {self.ledc}|\n"

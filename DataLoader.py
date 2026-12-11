import json
from pathlib import Path


class DataLoader:
    profilesPath = Path.cwd() / "Profile"
    profilesFile = profilesPath / "profiles.json"
    
    layoutsPath = Path.cwd()
    layoutsFile = Path.cwd() / "layouts.json"
    
    Instanced = False
    
    def __init__(self):
        # self.loadMethods: list[Callable] = []
        
        # print(DataLoader.layoutsFile)
        
        self.loadJsonData()
        
        pass
    
    def loadJsonData(self):
        # Load UI Maps from json
        with open(DataLoader.layoutsFile, "r", encoding = "utf-8") as f:
            self.layouts = json.load(f)
        
        # Load stored Profiles from JSON
        with open(DataLoader.profilesFile, "r", encoding = "utf-8") as j:
            self.profiles = json.load(j)

        
        DataLoader.Instanced = True
            
    def getProfile(self, name):
        return next((sub for sub in self.profiles if sub['name'] == name), None)
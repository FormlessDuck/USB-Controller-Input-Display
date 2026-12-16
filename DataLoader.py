import json
# from data.profile import Profile
from pathlib import Path
# from PIL.Image import Image, ImageTk
import customtkinter as ctk


class DataLoader:
    profilesPath = Path.cwd() / "data"
    profilesFile = profilesPath / "profiles.json"
    
    layoutsPath = Path.cwd()
    layoutsFile = Path.cwd() / "layouts.json"
    
    def __init__(self):
        # self.loadMethods: list[Callable] = []
        
        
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

        # Mapping Functions (move top Mapping class later?)
    # def getMappingImageForInput(self, layoutLabel, input):
    #     mapping = self.layouts.get(layoutLabel, None)
    #     if mapping is not None:
            
    #         layout = mapping.get("buttons")
    #         button = layout.get(input, None)
        
    #         image = None
        
    #         if button is not None:
    #             _image = Image.open(button.get("pressed", {}))
    #             image = ctk.CTkImage( _image, size=(32,32 ))

    #     return image
            
    def getProfile(self, name):
        return next((sub for sub in self.profiles if sub['name'] == name), None)

    def getDefaultLayout(self, name):
        return self.layouts.get(name, None)
    
    def getProfileLayout(self, name, profile):
        layout = None
        if profile.customLayout:
            # Do the custom stuff
            print("Custom layout not implemented.")
            layout = profile.get("custom_layout", None)
        else:
            layout = self.getDefaultLayout(profile.layout)
        
    
    def saveProfile(self, profile):
        with open("profile.json", "w", encoding="utf-8") as f:
            # json.dump(profile, f, default=vars, indent=4)
            json.dump(profile, f, indent=4)

        pass
    
dl = DataLoader()
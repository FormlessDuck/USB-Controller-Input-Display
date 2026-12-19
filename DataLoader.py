import json
# from data.profile import Profile
from pathlib import Path
# from PIL.Image import Image, ImageTk
import customtkinter as ctk
from collections.abc import Callable


class DataLoader:
    profilesPath = Path.cwd() / "data"
    profilesFile = profilesPath / "profiles.json"
    
    layoutsPath = Path.cwd()
    layoutsFile = Path.cwd() / "layouts.json"
    
    def __init__(self):
        # Callable = Methods
        # Methods in this array get called after a JSON load. in: self.loadJsonData()
        # In your window or widget add a method to this array to refresh UI, etc. before making a call to dataLoader.loadJsonData()
        # An example is in the MainApp(Profile.py) constructor. `self.dataLoader.loadMethods.append(self.update_frame_bar_ui)`
        # So that when NewProfileWindow::submit_form() saves profile and reloads the Json, the profile dropdown gets updated automatically
        # NewProfileWindow.submit_form() -> dataLoader.saveProfile() -> dataLoader.loadJsonData() -> MainApp.update_frame_bar_ui() (refreshes profile list)
        self.loadMethods: list[Callable[[], None]] = []
        
        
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
        
        for _call in self.loadMethods:
            _call()
            
    def getProfile(self, name):
        return next((sub for sub in self.profiles if sub['name'] == name), None)

    def getDefaultLayout(self, name):
        return self.layouts.get(name, None)
    
    def getProfileLayout(self, profile):
        layout = None
        # if profile.customLayout:
        #     # Do the custom stuff
        #     print("Custom layout not implemented.")
        #     layout = profile.get("custom_layout", None)
        # else:
        layout = self.getDefaultLayout(profile["layout"])
        return layout
        
    
    def saveProfile(self, profile):
        with open(DataLoader.profilesFile, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=4)
            
        self.loadJsonData()

        pass
    
dl = DataLoader()
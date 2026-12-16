# from DataLoader import dl

class UserProfile:
    def __init__(self, name, layoutBase, layoutName, customLayout = False) -> None:
        # Get buttonName list and pre-populate for default
        
        #if standard controller, list buttons
        
        # for now, just create a mapping
        #self.controller = {}
        #self.uiMap = {}
        
        self.name = name
        
        self.layoutBase = layoutBase
        self.layout = self.layoutBase # to match current .json structure
        
        self.layoutName = "custom_" + layoutName # Should be a name, user input if custom
        self.customLayout = customLayout
        
        self.inputMap = None # no paparam for this yet
        
        # if customLayout:
        #     # Do the stuff
        #     pass
        # else:
        #     self.inputMap = dl
        
        # Dont have inputMap logic so just N64 for now
        
        defaultProfile = dl.getProfile("default")
        
        d_inputMap = defaultProfile.get("inputMap")
        

        self.inputMap = d_inputMap
        
            
        
        self.setInputMap({})
        
        self.temp_prof = Profile("test", "N64", "testLay", False)
        dl.saveProfile(self.temp_prof)

        pass
    
    def setInputMap(self, map):
        self.inputMap = {}
        pass
    
    def setProfileName(self, name):
        self.name = name
        
    def setControllerMap(self, map):
        self.uiMap = map
        pass
    
    # Load Save
    def saveJson(self):
        
        pass
    



from DataLoader import dl
from controller_profile import Profile

class ProfileFactory:
    DEFAULT_CONFIG_PATH = "defaults.json"

    @classmethod
    def create_new(cls, name: str, custom_layout: bool = False) -> Profile:
        defaults = dl.load_json(cls.DEFAULT_CONFIG_PATH)
        return Profile(
            name=name,
            custom_layout=custom_layout,
            custom_data={},
            default_data=defaults
        )

    @classmethod
    def load_from_file(cls, filepath: str) -> Profile:
        saved_data = dl.load_json(filepath)
        defaults = dl.load_json(cls.DEFAULT_CONFIG_PATH)
        
        return Profile(
            name=saved_data.get("name", "Player 1"),
            custom_layout=saved_data.get("customLayout", False),
            custom_data=saved_data.get("layout", {}),
            default_data=defaults
        )

    @classmethod
    def save(cls, profile: Profile, filepath: str):
        dl.save_json(profile.to_dict(), filepath)

    

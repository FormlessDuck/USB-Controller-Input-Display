from DataLoader import DataLoader
class Profile:
    def __init__(self, name, layoutBase, layoutName, customLayout = False) -> None:
        # Get buttonName list and pre-populate for default
        
        #if standard controller, list buttons
        
        # for now, just create a mapping
        #self.controller = {}
        #self.uiMap = {}
        
        self.name = name
        self.layoutBase = layoutBase
        self.layoutName = "custom_" + layoutName # Should be a name, user input if custom
        self.customLayout = customLayout
        
        # Dont have inputMap logic so just N64 for now
        
        defaultProfile = app.dataLoader.getProfile("default")
        
        d_inputMap = defaultProfile.get("inputMap")
        

        self.inputMap = d_inputMap
        
            
        
        self.setInputMap({})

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
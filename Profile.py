import json
import os
import ctypes
import sdl2
import customtkinter as ctk
from PIL import Image, ImageTk

import time


class ProfileTest(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color = "Gray25")

        self.root_dir = ""
        
        self.activeLayout = None
        
        # Top Bar
        self.app_bar = ctk.CTkFrame(
            self,
            height = 45,
            bg_color = "Gray35"
        )
        self.app_bar.pack(side="top", fill="x")
        
        # Add widgets inside the app bar
        self.title_label = ctk.CTkLabel(
            self.app_bar, text="My Application", bg_color="Gray", fg_color="transparent", font=("Arial", 12, "bold")
        )
        self.title_label.pack(side="left", padx=15)
        
        self.profileSelect = ctk.CTkOptionMenu(self.app_bar, 
                                               values=["None"],
                                                command=self.profileSelectCallback)
        self.profileSelect.pack(side="left", padx=10)

        # New Profile
        new_btn = ctk.CTkButton(
            self.app_bar, 
            text="New +", 
            bg_color="#34495e", 
            fg_color="Gray50"
        )
        new_btn.pack(side="right", padx=15, pady=8)

        action_btn = ctk.CTkButton(
            self.app_bar, 
            text="Don't Press", 
            bg_color="#34495e", 
            fg_color="white",
            command= self.isaiddontpress
        )
        action_btn.pack(side="right", padx=15, pady=8)


        self.canvas = ctk.CTkCanvas(
            self,
            bg = "Gray35",
            highlightthickness = 0
        )
        self.canvas.pack(side="top", fill="both", expand=True)
        
        # Initialize and fill UI with JSON data
        self.loadData()
        
    def loadData(self):
        # Load UI Maps from json
        with open("layouts.json", "r", encoding = "utf-8") as f:
            self.layouts = json.load(f)
        
        # Load stored Profiles from JSON
        with open("Profile/profiles.json", encoding = "utf-8") as j:
            self.profiles = json.load(j)

        
        # Functions to call after data load
        self.update_frame_bar_ui()
        self.drawUIMap()
        
    # -- UI Update Functions
    
    def drawUIMap(self, mapLabel = "N64"): # Gotten from profile.layout
        
        if self.layouts is None:
            print("Create UI Layout: Error reading map data")
            return
        
        if mapLabel not in self.layouts:
            print(f"Create UI Layout: Error drawing selected map -> {mapLabel}" )

        self.UIButtons = {}
        uiMap = self.layouts.get(mapLabel).get("buttons")  # will never throw because of the check above. If mapLabel is not in self.layouts, we have a bigger problem.
        
        # for button, values in self.n64Buttons.items():
        for button, values in uiMap.items():
            buttonSize = values.get("size", {})
            pressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("pressed", {}))
                                            .resize((buttonSize[0], buttonSize[1]))) 
            unpressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("unpressed", {}))
                                              .resize((buttonSize[0], buttonSize[1])))
            buttonX, buttonY = values.get("pos", {})
            buttonID = self.canvas.create_image(buttonX, buttonY, image = unpressedImg, anchor = "center")
            self.UIButtons[button] = [buttonID, unpressedImg, pressedImg]

        # Just left this and can mess with it later
        self.UISticks = {}
        for stick, values in self.layouts.get(mapLabel).get("sticks").items():
            stickSize = values.get("size", {})
            stickImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("image", {}))
                                          .resize((stickSize[0], stickSize[1])))
            stickX, stickY = values.get("center", {})
            stickID = self.canvas.create_image(stickX, stickY, image = stickImg, anchor = "center")
            self.UISticks[stick] = [stickID, stickImg]

    # Update values in the buttons, labels, menus, etc
    def update_frame_bar_ui(self):
        profileList = []
        
        if self.layouts is None:
            print("Update UI Bar: Error loading JSON")
            return
            
        # for layout, data in self.layouts.items():
        #     profileList.append(layout)
            
        for profile in self.profiles:
            profileList.append(profile["name"])
            
        print(profileList)
            
        self.profileSelect.configure(values = profileList)
        self.profileSelect.set(profileList[0])
        
    # -- UI Event Callbacks
        
    def profileSelectCallback(self, choice):
        print(choice)
        # Choice will be the name of profile, need to get layout from the profile and then self.layouts
        # NO idea what this means, but it gets the correct profile from the list. 
        chosenProfile = next((sub for sub in self.profiles if sub['name'] == choice), None)

        print(chosenProfile.get("layout", None))

        chosenLayout = chosenProfile.get("layout", None)

        # if choice in self.layouts:
        if chosenLayout is not None:
            self.activeLayout = chosenLayout
            self.drawUIMap(chosenLayout)

        pass
   
    











    
    def isaiddontpress(self):
        t_minus = "Self-destruct in: "
        print(t_minus)

        x = 10
        while x > 0:
            t_minus = f"T-minus {x}..."
            print(t_minus)
            x -= 1
            time.sleep(0.9)
        self.destroy()

    



















class Mapping:
    def __init__(self) -> None:
        
        pass

class Profile:
    def __init__(self) -> None:
        # Get buttonName list and pre-populate for default
        
        #if standard controller, list buttons
        
        # for now, just create a mapping
        #self.controller = {}
        #self.uiMap = {}
        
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
        

        
        

def createProfile(): pass



app = ProfileTest()
app.mainloop()
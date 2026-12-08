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

        self.root_dir = "../"
        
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
        with open("../layouts.json", "r", encoding = "utf-8") as f:
            self.layouts = json.load(f)

        # self.n64Layout = self.layouts.get("N64", {})
        # self.n64Map = self.n64Layout.get("inputMap", {})
        # self.n64Buttons = self.n64Layout.get("buttons", {})
        
        # Functions to call after data load
        self.update_frame_bar_ui()
        self.drawUIMap()
        
    # -- UI Update Functions
    
    def drawUIMap(self, mapLabel = "N64"):
        
        if self.layouts is None:
            print("Create UI Layout: Error reading map data")
            return
        
        if mapLabel not in self.layouts:
            print(f"Create UI Layout: Error drawing selected map -> {mapLabel}" )

        self.UIButtons = {}
        # for button, values in self.n64Buttons.items():
        for button, values in self.layouts.get(mapLabel).get("buttons").items(): # will never throw because of the check on line 78. If mapLabel is not in self.layouts, we have a bigger problem.
            buttonSize = values.get("size", {})
            pressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("pressed", {}))
                                            .resize((buttonSize[0], buttonSize[1])))
            unpressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("unpressed", {}))
                                              .resize((buttonSize[0], buttonSize[1])))
            buttonX, buttonY = values.get("pos", {})
            buttonUI = self.canvas.create_image(buttonX, buttonY, image = unpressedImg, anchor = "center")
            self.UIButtons[button] = [buttonUI, unpressedImg, pressedImg]

        # Just left this and can mess with it later
        # # self.n64Stick = self.n64Layout.get("sticks", {}).get("left", {})

        # # self.stickImage = ImageTk.PhotoImage(Image.open(self.root_dir + self.n64Stick.get("image", {})).resize(self.n64Stick.get("size", {})))
        # # self.stickX, self.stickY = self.n64Buttons.get("THUMB_BASE", {}).get("pos", {})
        # # self.stickId = self.canvas.create_image(self.stickX, self.stickY, image = self.stickImage, anchor = "center")

        # # self.stickCenter = self.n64Stick.get("center", {})
        # # self.MAX_OFFSET = self.n64Stick.get("MAX_OFFSET", {})
        # # self.prevStick = (0.0, 0.0)

    # Update values in the buttons, labels, menus, etc
    def update_frame_bar_ui(self):
        profileList = []
        
        if self.layouts is None:
            print("Update UI Bar: Error loading JSON")
            return
            
        for layout, data in self.layouts.items():
            profileList.append(layout)
            
        print(profileList)
            
        self.profileSelect.configure(values = profileList)
        self.profileSelect.set(profileList[0])
        
    # -- UI Event Callbacks
        
    def profileSelectCallback(self, choice):
        print(choice)
        
        if choice in self.layouts:
            self.activeLayout = choice
            self.drawUIMap(choice)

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
import json
import os
from typing import Callable
import customtkinter as ctk
from widgets.ControllerInfoFrame import ControllerInfoFrame
from widgets.InputDisplayCanvas import InputDisplayCanvas
from widgets.NewProfileWindow import NewProfileWindow

from DataLoader import DataLoader
from InputListener import InputHandler

import time


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color = "Gray25")
        
        self.dataLoader = DataLoader()
        self.dataLoader.loadJsonData()
        self.dataLoader.loadMethods.append(self.update_frame_bar_ui)

        self.inputHandler = InputHandler()
        
        defaultProfile = self.dataLoader.getProfile("default")
        self.activeProfile = defaultProfile

        self.controller_info_open = False
        self.controller_data = []
        
        self.setupUI()
        
        # NewProfileWindow
        self.newProfileWindow = None
        
        # Update UI with loaded data
        self.update_frame_bar_ui()

        self.inputHandler.startInputListen(self)
        
    def setupUI(self):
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
        
        self.profileLabel= ctk.CTkLabel(self.app_bar, text="Profile:")
        self.profileLabel.pack(side="left")
        
        self.profileSelect = ctk.CTkOptionMenu(self.app_bar, 
                                               values=["None"],
                                                command=self.profileSelectCallback)
        self.profileSelect.pack(side="left", padx=10)
        
        # New Profile
        new_btn = ctk.CTkButton(
            self.app_bar, 
            text="New +", 
            bg_color="#34495e", 
            fg_color="Gray50",
            command = self.openNewProfileWindow
        )
        new_btn.pack(side="left", padx=15, pady=8)

        
        self.InputDisplayCanvas = InputDisplayCanvas(self, self.dataLoader)
        self.InputDisplayCanvas.pack(pady = 10, padx = 10)
        # Get map: default or last used, etc
        
        self.InputDisplayCanvas.drawUIMap(self.activeProfile.get("layout"))
        
        # Bottom Status bar
        self.status_bar = ctk.CTkFrame(
            self,
            height = 25,
            bg_color = "Gray25"
        )
        self.status_bar.pack(side="bottom", fill="x")
        
        self.status_controllerLabel = ctk.CTkLabel(
                self.status_bar,
                text="Looking for Controller..."
            )
        self.status_controllerLabel.pack(side="left", padx="10")
        
        self.controllerInfoBtn = ctk.CTkButton(
            self.status_bar,
            text="\u24d8",  # Renders as ⓘ
            width=12,
            height=12,
            corner_radius=14,
            fg_color="transparent",
            text_color=("gray20", "gray80"),
            hover_color=("gray85", "gray25"),
            font=("Arial", 18),
            command=self.toggleControllerInfo
        )
        self.controllerInfoBtn.pack(side="left", before=self.status_controllerLabel, padx=5, pady=5, expand=False, anchor="w")
        
        self.controller_info = ControllerInfoFrame(self, self.dataLoader, self.inputHandler)
        
        
    #  -- UI Update Functions
    
    def onDataLoadedCallback(self):
        self.update_frame_bar_ui()

    # Update values in the buttons, labels, menus, etc
    def update_frame_bar_ui(self):
        profileList = []
        
        if self.dataLoader.layouts is None:
            print("Update UI Bar: Error loading JSON")
            return
            
        for profile in self.dataLoader.profiles:
            profileList.append(profile["name"])
            
        self.profileSelect.configure(values = profileList)
        self.profileSelect.set(profileList[0])
        
    # -- UI Event Callbacks
        
    # Profile Select dropdown event
    def profileSelectCallback(self, choice):
        chosenProfileWhichDoesntBreakMyBrain = self.dataLoader.getProfile(choice)

        chosenProfile = chosenProfileWhichDoesntBreakMyBrain # Rename the var
        self.activeProfile = chosenProfile

        chosenLayout = chosenProfile.get("layout", None)

        # if choice in self.layouts:
        if chosenLayout is not None:
            self.dataLoader.activeLayout = chosenLayout
            self.InputDisplayCanvas.drawUIMap(chosenLayout)
            self.controller_info.setLayout(chosenLayout)

        pass
   
    # New profile btn press - open window
    def openNewProfileWindow(self):
        if self.newProfileWindow is None or not self.newProfileWindow.winfo_exists():
            self.newProfileWindow = NewProfileWindow(self, self.dataLoader, self.inputHandler)  # create window if its None or destroyed
            self.inputHandler.startInputListen(self.newProfileWindow) # Pass the input listening to the NewProfileWIndow
            
            # Bind to the 'close' event so we can run code when that happens
            self.newProfileWindow.protocol("WM_DELETE_WINDOW", self.on_toplevel_close)
            self.newProfileWindow.focus()
        else:
            self.newProfileWindow.focus()  # if window exists focus it
            
    def on_toplevel_close(self):
        # Run any cleanup or variable updates here
        self.inputHandler.startInputListen(self) # Consume the input here and no longer pass it to NewProfileWindow

        self.newProfileWindow.destroy()
        self.newProfileWindow = None
        
    def toggleControllerInfo(self):
        
        self.controller_info_open = not self.controller_info_open
        
        if self.controller_info_open:
            if len(self.controllerData) > 0:
                self.controller_info.handleControllerConnect(self.controllerData[0], self.controllerData[1], self.controllerData[2])
            self.controller_info.pack(expand=True, fill="x", padx=20, pady=20)
            layout = self.dataLoader.getProfileLayout(self.activeProfile)
            self.controller_info.setLayout(layout)
        else:
            self.controller_info.pack_forget()

        pass
            
    # -----------------------------------------------
    # --------- Input Handling ----------------------
    # -----------------------------------------------
    
    # Called when input read is done. This is the 'Update' method and should continue the input loop
    def updateInputFrame(self):
        self.after(16, self.inputHandler.updateLoop)
    
    # Passed off to a child canvs. multiple widgets can be sent inpuit using these though.
    # def handleButtonInput(self, isPressed = False, isReleased = False, rawName = "", mappedName = ""):
    # Fix for multiple mapped inputs (see: InputListener updateLoop or below)    
    def handleButtonInput(self, isPressed = False, rawName = "", mappedName = ""):
        # Map it since it doesn't happen in InputHandler
        
        mappedButton = self.activeProfile["inputMap"].get(rawName)
        
        # if self.activeProfile["inputMap"].get("axisAsButton") is not None:
        #     axisAsButtonMap = self.activeProfile["inputMap"]["axisAsButton"]
        #     if rawName in axisAsButtonMap:
        #         mappedButton = axisAsButtonMap[rawName]
        
        # Fix for multiple mapping assignments of the same button
        # Also requires some changes for inputDisplayCanvas hupdateButtonImage & ALL handleButtonInput() new param: isReleased & InputListener buttonrelase events
        # self.InputDisplayCanvas.updateButtonImage(mappedButton, isPressed, isReleased)
        
        self.InputDisplayCanvas.updateButtonImage(mappedButton, isPressed)
        
        if self.controller_info_open:
            self.controller_info.handleButtonInput(isPressed, rawName, mappedButton)
        
    def handleAxisInput(self, axisArr):
        self.InputDisplayCanvas.updateAxisImage(axisArr)
        if self.controller_info_open:
            self.controller_info.handleAxisInput(axisArr)
        pass
        
    def handleControllerConnect(self, type, name, controller):
        self.controllerData = [type, name, controller]
        self.InputDisplayCanvas.handleControllerConnect(type, name, controller)
        self.status_controllerLabel.configure(text = f"Connected ({type}): {name}")
        
        if self.controller_info_open:
            self.controller_info.handleControllerConnect(type, name, controller)
            
        self.controllerInfoBtn.pack(side="left", before=self.status_controllerLabel, padx=5, pady=5, expand=False, anchor="w")

        pass
        
    def handleCloseActiveControllers(self):
        self.controller_data = []
        self.InputDisplayCanvas.handleCloseActiveControllers() 
        if self.controller_info_open:
            self.controller_info.handleCloseActiveControllers()
            self.toggleControllerInfo()
        self.controllerInfoBtn.pack_forget()



app = MainApp()
app.mainloop()
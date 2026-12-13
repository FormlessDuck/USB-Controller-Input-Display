import json
import os
from typing import Callable
import customtkinter as ctk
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
        self.inputHandler = InputHandler()
        
        defaultProfile = self.dataLoader.getProfile("default")
        self.activeProfile = defaultProfile
        
        # print(defaultProfile)
        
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
        
        self.profileSelect = ctk.CTkButton(
            self.app_bar,
            text="Select Profile  v",
            command=self.toggleProfileMenu
        )
        self.profileSelect.pack(side="left", padx=10)
        self.profileMenu = ctk.CTkFrame(self, corner_radius=6, border_width=1)
        self._profileMenuBindingId = None

        # New Profile
        new_btn = ctk.CTkButton(
            self.app_bar, 
            text="New +", 
            bg_color="#34495e", 
            fg_color="Gray50",
            command = self.openNewProfileWindow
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
        # self.status_controllerLabel = ctk.CTkLabel(self, text="Looking for Controller...")
        
        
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
            
        self.profileSelect.configure(text=f"{profileList[0]}  v")
        for child in self.profileMenu.winfo_children():
            child.destroy()

        for profileName in profileList:
            option = ctk.CTkButton(
                self.profileMenu,
                text=profileName,
                anchor="w",
                height=32,
                fg_color="transparent",
                command=lambda name=profileName: self.profileSelectCallback(name)
            )
            option.pack(fill="x", padx=4, pady=2)
        
    # -- UI Event Callbacks
        
    # Profile Select dropdown event
    def profileSelectCallback(self, choice):
        self.closeProfileMenu()
        chosenProfileWhichDoesntBreakMyBrain = self.dataLoader.getProfile(choice)

        chosenProfile = chosenProfileWhichDoesntBreakMyBrain # Rename the var
        self.activeProfile = chosenProfile
        self.profileSelect.configure(text=f"{choice}  v")

        chosenLayout = chosenProfile.get("layout", None)

        # if choice in self.layouts:
        if chosenLayout is not None:
            self.dataLoader.activeLayout = chosenLayout
            self.InputDisplayCanvas.drawUIMap(chosenLayout)

        pass

    def toggleProfileMenu(self):
        if self.profileMenu.winfo_manager():
            self.closeProfileMenu()
            return

        x = self.app_bar.winfo_rootx() - self.winfo_rootx() + self.profileSelect.winfo_x()
        y = self.app_bar.winfo_rooty() - self.winfo_rooty() + self.app_bar.winfo_height()
        self.profileMenu.configure(width=self.profileSelect.winfo_width())
        self.profileMenu.place(x=x, y=y)
        self.profileMenu.lift()
        self._profileMenuBindingId = self.bind(
            "<Button-1>",
            self.closeProfileMenuOnOutsideClick,
            add="+"
        )

    def closeProfileMenuOnOutsideClick(self, event):
        widget = event.widget
        while widget is not None:
            if widget is self.profileMenu or widget is self.profileSelect:
                return
            widget = getattr(widget, "master", None)

        self.closeProfileMenu()

    def closeProfileMenu(self):
        self.profileMenu.place_forget()
        if self._profileMenuBindingId is not None:
            self.unbind("<Button-1>", self._profileMenuBindingId)
            self._profileMenuBindingId = None
   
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
            
    # ---- Input Handling
    
    # Called when input read is done. This is the 'Update' method and should continue the input loop
    def updateInputFrame(self):
        self.after(16, self.inputHandler.updateLoop)
    
    # Passed off to a child canvs. multiple widgets can be sent inpuit using these though.
    def handleButtonInput(self, isPressed = False, rawName = "", mappedName = ""):
        # Map it since it doesn't happen in InputHandler
        
        mappedButton = self.activeProfile["inputMap"].get(rawName)
        
        self.InputDisplayCanvas.updateButtonImage(mappedButton, isPressed)
        
    def handleStickInput(self, axisArr):
        self.InputDisplayCanvas.updateAxisImage(axisArr)
        pass
        
    def handleControllerConnect(self, type, name, controller):
        self.InputDisplayCanvas.handleControllerConnect(type, name, controller)
        self.status_controllerLabel.configure(text = f"Connected ({type}): {name}")
        pass
        
    def handleCloseActiveControllers(self):
        self.InputDisplayCanvas.handleCloseActiveControllers() 



    def isaiddontpress(self):
        t_minus = "Self-destruct in: "
        print(t_minus)

        x = 11 
        while x > 0:
            t_minus = f"T-minus {x}..."
            print(t_minus)
            x -= 1
            time.sleep(0.9)
        self.destroy()


app = MainApp()
app.mainloop()
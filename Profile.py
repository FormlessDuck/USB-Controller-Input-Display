import json
import os
import ctypes
from typing import Callable
import sdl2
import customtkinter as ctk
from PIL import Image, ImageTk
from pathlib import Path

import time


class ProfileTest(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color = "Gray25")

        self.root_dir = ""
        
        # NewProfileWindow
        self.newProfileWindow = None
        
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

        
        self.InputDisplayCanvas = InputDisplayCanvas(self)
        self.InputDisplayCanvas.pack(side="top", fill="both", expand=True)
        # self.InputDisplayCanvas.grid(row=5, rowspan=2,  column=0, columnspan=6, padx=10, pady=(15,10), sticky="nesw")
        self.InputDisplayCanvas.drawUIMap()
        
        # Bottom Status bar
        self.status_bar = ctk.CTkFrame(
            self,
            height = 45,
            bg_color = "Gray35"
        )
        self.app_bar.pack(side="top", fill="x")
        
        self.status_controllerLabel = ctk.CTkLabel(
                self.status_bar,
                height = 45,
                bg_color="Gray65"
            )
        self.status_controllerLabel.pack(side="left", padx=10)
        
        # Initialize and fill UI with JSON data
        if DataLoader.Instanced:
            self.onDataLoadedCallback()
        # self.loadData()
        
    # def loadData(self):
        # Load UI Maps from json
        # with open("layouts.json", "r", encoding = "utf-8") as f:
        #     self.layouts = json.load(f)
        
        # # Load stored Profiles from JSON
        # with open("Profile/profiles.json", encoding = "utf-8") as j:
        #     self.profiles = json.load(j)

        
        # # Functions to call after data load
        # self.update_frame_bar_ui()
        # self.drawUIMap()
        
    # -- UI Update Functions
    
    # def drawUIMap(self, mapLabel = "N64"): # Gotten from profile.layout
        
    #     if self.layouts is None:
    #         print("Create UI Layout: Error reading map data")
    #         return
        
    #     if mapLabel not in self.layouts:
    #         print(f"Create UI Layout: Error drawing selected map -> {mapLabel}" )

    #     self.UIButtons = {}
    #     uiMap = self.layouts.get(mapLabel).get("buttons")  # will never throw because of the check above. If mapLabel is not in self.layouts, we have a bigger problem.
        
    #     # for button, values in self.n64Buttons.items():
    #     for button, values in uiMap.items():
    #         buttonSize = values.get("size", {})
    #         pressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("pressed", {}))
    #                                         .resize((buttonSize[0], buttonSize[1]))) 
    #         unpressedImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("unpressed", {}))
    #                                           .resize((buttonSize[0], buttonSize[1])))
    #         buttonX, buttonY = values.get("pos", {})
    #         buttonID = self.canvas.create_image(buttonX, buttonY, image = unpressedImg, anchor = "center")
    #         self.UIButtons[button] = [buttonID, unpressedImg, pressedImg]

    #     # Just left this and can mess with it later
    #     self.UISticks = {}
    #     for stick, values in self.layouts.get(mapLabel).get("sticks").items():
    #         stickSize = values.get("size", {})
    #         stickImg = ImageTk.PhotoImage(Image.open(self.root_dir + values.get("image", {}))
    #                                       .resize((stickSize[0], stickSize[1])))
    #         stickX, stickY = values.get("center", {})
    #         stickID = self.canvas.create_image(stickX, stickY, image = stickImg, anchor = "center")
    #         self.UISticks[stick] = [stickID, stickImg]
    
    
    
    #  -- UI Update Functions
    
    def onDataLoadedCallback(self):
        self.update_frame_bar_ui()

    # Update values in the buttons, labels, menus, etc
    def update_frame_bar_ui(self):
        profileList = []
        
        if dataLoader.layouts is None:
            print("Update UI Bar: Error loading JSON")
            return
            
        # for layout, data in self.layouts.items():
        #     profileList.append(layout)
            
        for profile in dataLoader.profiles:
            profileList.append(profile["name"])
            
        # print(profileList)
            
        self.profileSelect.configure(values = profileList)
        self.profileSelect.set(profileList[0])
        
    # -- UI Event Callbacks
        
    # Profile Select dropdown event
    def profileSelectCallback(self, choice):
        print(choice)
        # Choice will be the name of profile, need to get layout from the profile and then self.layouts
        # NO idea what this means, but it gets the correct profile from the list. 
        chosenProfile = next((sub for sub in dataLoader.profiles if sub['name'] == choice), None)

        print(chosenProfile.get("layout", None))

        chosenLayout = chosenProfile.get("layout", None)

        # if choice in self.layouts:
        if chosenLayout is not None:
            dataLoader.activeLayout = chosenLayout
            self.InputDisplayCanvas.drawUIMap(chosenLayout)

        pass
   
    # New profile btn press - open window
    def openNewProfileWindow(self):
        if self.newProfileWindow is None or not self.newProfileWindow.winfo_exists():
            self.newProfileWindow = NewProfileWindow(self)  # create window if its None or destroyed
        else:
            self.newProfileWindow.focus()  # if window exists focus it










    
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

    

class NewProfileWindow(ctk.CTkToplevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.geometry("400x300")
        
        # Window setup
        self.title("User Registration Form")
        self.geometry("450x480")
        self.resizable(False, False)

        # Configure root grid to center the form card
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main form container card
        self.form_frame = ctk.CTkFrame(self, corner_radius=12)
        self.form_frame.grid(row=0, column=0, padx=25, pady=25, sticky="nsew")
        self.form_frame.grid_columnconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkLabel(
            self.form_frame, 
            text="New Profile Setup", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.header.grid(row=0, column=0, columnspan=2, pady=(20, 15))

        # 1. Text Entry (Name)
        ctk.CTkLabel(self.form_frame, text="Profile Name:").grid(
            row=1, column=0, padx=(20, 10), pady=10, sticky="w"
        )
        self.name_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Jane Doe")
        self.name_entry.grid(row=1, column=1, padx=(0, 20), pady=10, sticky="ew")


        # 3. Dropdown / OptionMenu (Role)
        layoutNames = []
        for layout, data in dataLoader.layouts.items():
            layoutNames.append(layout)
            
        ctk.CTkLabel(self.form_frame, text="Layout:").grid(
            row=4, column=0, padx=(20, 10), pady=10, sticky="w"
        )
        self.layout_select = ctk.CTkOptionMenu(
            # self.form_frame, values=["Developer", "Designer", "Manager", "Other"]
            self.form_frame, values=layoutNames, command=self.profileSelectCallback
        )
        self.layout_select.grid(row=4, column=1, padx=(0, 20), pady=10, sticky="ew")
        
        # 5. Checkbox (Terms)
        self.custom_layout_var = ctk.BooleanVar(value=False)
        self.custom_layout = ctk.CTkCheckBox(
            self.form_frame, 
            text="Use Custom Layout", 
            variable=self.custom_layout_var,
            command=self.customLayoutToggle
        )
        self.custom_layout.grid(row=3, column=0, columnspan=2, padx=20, pady=(15, 10), sticky="w")

        self.form_frame.grid_rowconfigure(5, weight=1)

        self.InputDisplayCanvas = InputDisplayCanvas(self.form_frame)
        self.InputDisplayCanvas.grid(row=5, rowspan=2,  column=0, columnspan=6, padx=20, pady=(15,10), sticky="nesw")
        self.InputDisplayCanvas.drawUIMap()

        # Status / Error Message Label
        self.status_label = ctk.CTkLabel(self.form_frame, text="", text_color="#ff5555")
        self.status_label.grid(row=6, column=0, columnspan=2, pady=(0, 5))

        # Submit Button
        self.submit_btn = ctk.CTkButton(
            self.form_frame, text="Submit Form", command=self.submit_form
        )
        self.submit_btn.grid(row=7, column=0, columnspan=2, padx=20, pady=(5, 20), sticky="ew")


        pass
    
    #UI Events
    
    def customLayoutToggle(self):
        if self.custom_layout_var is True:
            self.layout_select.configure(state = "disabled")
            
        else:
            self.layout_select.configure(state = "normal")
    
    def submit_form(self):
        
        newProfile = Profile("try", "N64", "new", False)
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(newProfile, f, indent=4)

        pass
    

        # Profile Select dropdown event
    def profileSelectCallback(self, choice):
        print(choice)
        # Choice will be the name of profile, need to get layout from the profile and then self.layouts
        # NO idea what this means, but it gets the correct profile from the list. 



        # if choice in self.layouts:
        if choice in dataLoader.layouts:
            self.activeLayout = choice
            if self.InputDisplayCanvas is not None:
                self.InputDisplayCanvas.drawUIMap(choice)

        pass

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
    
    def loadJsonData(self, context = None, dataType = None):
        # Load UI Maps from json
        with open(DataLoader.layoutsFile, "r", encoding = "utf-8") as f:
            self.layouts = json.load(f)
        
        # Load stored Profiles from JSON
        with open(DataLoader.profilesFile, "r", encoding = "utf-8") as j:
            self.profiles = json.load(j)

        
        DataLoader.Instanced = True
            
    def getProfile(self, name):
        chosenProfile = next((sub for sub in self.profiles if sub['name'] == name), None)
        return chosenProfile







class InputDisplayCanvas(ctk.CTkCanvas):
    def __init__(self, master):
        super().__init__(master=master, bg="Gray25")
        
        if not DataLoader.Instanced:
            dataLoader.loadJsonData()

        self.prevButtons = {} # dictionary of previous state of all controller inputs.
        
        
    # Input Events
    def startInputListen(self):
        # Starts the input loop and passes itself in as 'context'. 
        # This way inside of the listen loop, button events, etc., invoke `context.handleButtonInput()`. 
        # Which would in turn be this `InputDisplayCanvas.handleButtonInput()`. Which in turn would call `self.updateButtonImage()`
        
        inputListener.startInputListen(self)
        
    def updateInputFrame(self):
        self.after(16, inputListener.updateLoop)
        
    def handleButtonInput(self, name, isPressed):
        # Log for now
        if isPressed is True:
            print("buttonInput -- pressed -- FIXME", name)
            
        # buttonName = self.n64Map.get(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
        # activeProfile    

        self.updateButtonImage(name, isPressed)
        
    def handleStickInput(self, axisArr):
        # print(axisArr)
        
            

        # self.updateStickImage((axisArr["leftX"]), axisArr["leftY"]) # Doesn't handle more than this for now
        pass
        


        # print(axisArr["leftX"])
        
        # Should read map for "axisAsButton" and translate trigger to button here. (Z for N64)
        
        # Should rely on dataLoader.activeMap or something, idk
        # axisVal = axisArr["lefttrigger"] * 32767.0 - denormalize (or use normalized values in math below)
        
        # if axisVal > 16000:
        #     self.zLow = 0
        #     zPressed = True
        # elif axisVal < 8000:
        #     self.zLow = getattr(self, "zLow", 0) + 1
        #     zPressed = self.prevButtons.get("Z", False) if self.zLow < 2 else False
        # else:
        #     zPressed = self.prevButtons.get("Z", False)
        #self.updateButtonImage("Z", zPressed)
        pass
        
    def handleControllerConnect(self, type, name, controller):
        # Do the thing here like labels, etc
        pass
    
    def closeActiveControllers(self):
        print("Close Active - NA")
    
    # ----------- UI Methods
        
    # Draw selected InputMap
    def drawUIMap(self, mapLabel = "N64"): # Gotten from profile.layout
        
        if dataLoader.layouts is None:
            print("Create UI Layout: Error reading map data")
            return
        
        if mapLabel not in dataLoader.layouts:
            print(f"Create UI Layout: Error drawing selected map -> {mapLabel}" )

        self.UIButtons = {}
        self.activeLayout = dataLoader.layouts.get(mapLabel)
        uiMap = self.activeLayout.get("buttons")  # will never throw because of the check above. If mapLabel is not in self.layouts, we have a bigger problem.
        
        # for button, values in self.n64Buttons.items():
        for button, values in uiMap.items():
            buttonSize = values.get("size", {})
            pressedImg = ImageTk.PhotoImage(Image.open(values.get("pressed", {}))
                                            .resize((buttonSize[0], buttonSize[1]))) 
            unpressedImg = ImageTk.PhotoImage(Image.open(values.get("unpressed", {}))
                                              .resize((buttonSize[0], buttonSize[1])))
            buttonX, buttonY = values.get("pos", {})
            buttonID = self.create_image(buttonX, buttonY, image = unpressedImg, anchor = "center")
            self.UIButtons[button] = [buttonID, unpressedImg, pressedImg]

        # Just left this and can mess with it later
        self.UISticks = {}
        for stick, values in self.activeLayout.get("sticks").items():
            stickSize = values.get("size", {})
            stickImg = ImageTk.PhotoImage(Image.open(values.get("image", {}))
                                          .resize((stickSize[0], stickSize[1])))
            stickX, stickY = values.get("center", {})
            stickID = self.create_image(stickX, stickY, image = stickImg, anchor = "center")
            self.UISticks[stick] = [stickID, stickImg]
            
        # If we should start the input listening, do so after map is drawn
        self.startInputListen()    
            
    # UI feedback for buttons
    def updateButtonImage(self, button, isPressed):
        wasPressed = self.prevButtons.get(button, False)
        buttonId = self.UIButtons.get(button, [None])[0]

        if isPressed != wasPressed and button in self.UIButtons:  
            newImg = self.UIButtons[button][2] if isPressed else self.UIButtons[button][1]
            self.itemconfig(buttonId, image = newImg)

        self.prevButtons[button] = isPressed

    # UI Feedback for sticks
    def updateStickImage(self, axisArr, a):
        
        pass

        # for stickName, values in self.activeLayout.get("sticks").items():
        #     if "
            
    # def updateStickImage(self, leftX, leftY):
    #     if (leftX, leftY) != self.prevStick:
    #         x, y = self.stickCenter
    #         self.canvas.coords(
    #             self.stickId, 
    #             x + (leftX * self.MAX_OFFSET),
    #             y + (leftY * self.MAX_OFFSET)
    #         )
    #         self.prevStick = (leftX, leftY)

        

class InputHandler:
    def __init__(self):
        sdl2.SDL_Init(sdl2.SDL_INIT_JOYSTICK | sdl2.SDL_INIT_GAMECONTROLLER)
        
        self.standardController = None # For use with standard controllers, i.e, XBox, Playstation, Switch
        self.genericController = None #For use with generic gamepads that use raw usb data
        self.activeDevice = None # Id of connected controller
        
        self.axis_enums = {
                "leftX": sdl2.SDL_CONTROLLER_AXIS_LEFTX,
                "leftY": sdl2.SDL_CONTROLLER_AXIS_LEFTY,
                "rightX": sdl2.SDL_CONTROLLER_AXIS_RIGHTX,
                "rightY": sdl2.SDL_CONTROLLER_AXIS_RIGHTY,
                "lefttrigger":  sdl2.SDL_CONTROLLER_AXIS_TRIGGERLEFT,
                "righttrigger": sdl2.SDL_CONTROLLER_AXIS_TRIGGERRIGHT
        }
        
        # self.connectController()
        # self.updateLoop()

        # New
        # self.startInputListen(None)
        
        # IMPORTANT ------- Listen loop DOES NOT START
        
    def startInputListen(self, context):
        # Context is the Canvas, Window, or CTk class that is currently controlling input listening.
        # It should have methods such as 'handleButtonInput()' & 'handleCOntrollerConnected()'
        # This way, different windows can take control and handle input differently depending on it's own needs. (button highlight on press vs. creating a new mapping)
        
        # This would make use of 'Interfaces' (each class has the same methods 'handleButtonInput', etc) & 'Injection' (relevant class is passed in at start and become the target of method calls, property updates, etc.)
        
        # InputDisplayCanvas is one such class. We can 'pack' this canvas into any window, call inputListener.startInputListen(self) and it will automatically take control of input reading and highlight buttons on presses.
        # You can see this in action when you run Profile.py. Both the first window and the 'NewProfileWindow' have InputDisplayCanvas and highlight buttons on press. but not both at the same time.
        self.context = context
        print("InputListener start")
        self.connectController()
        self.updateLoop()
        
    def connectController(self):
        self.closeActive(self.context)
        
        # TODO remove label reference and call method of injected class (self.context)
        # This 

        for i in range(sdl2.SDL_NumJoysticks()):
            if sdl2.SDL_IsGameController(i):
                self.standardController = sdl2.SDL_GameControllerOpen(i)
                gamepad = sdl2.SDL_GameControllerGetJoystick(self.standardController)
                self.activeDevice = sdl2.SDL_JoystickInstanceID(gamepad)
                name = sdl2.SDL_GameControllerName(self.standardController).decode("utf-8", errors = "ignore")
                
                # New self.context method
                self.context.handleControllerConnect("standard", name, self.standardController )
                
                return
            else:
                self.genericController = sdl2.SDL_JoystickOpen(i)
                self.activeDevice = sdl2.SDL_JoystickInstanceID(self.genericController)
                name = sdl2.SDL_JoystickName(self.genericController).decode("utf-8", errors = "ignore")
                
                # New self.context method
                self.context.handleControllerConnect("generic", name, self.genericController )
                
                return
            
    def closeActive(self, context): 
        # TODO actually close it
        if self.standardController:
            sdl2.SDL_GameControllerClose(self.standardController)
            self.standardController = None
        if self.genericController:
            sdl2.SDL_JoystickClose(self.genericController)
            self.genericController = None
        self.activeDevice = None
        
        self.context.closeActiveControllers() # New 
        # self.prevButtons.clear()    
        
    def updateLoop(self): # Input polling loop
        
        # print("in loop")
        event = sdl2.SDL_Event()
        while sdl2.SDL_PollEvent(ctypes.byref(event)) != 0:
            if event.type == sdl2.SDL_JOYDEVICEADDED and self.activeDevice is None:
                self.connectController()
            elif event.type == sdl2.SDL_JOYDEVICEREMOVED and event.jdevice.which == self.activeDevice:
                self.connectController()

        if self.standardController:
            
            

            axis_values = {}

            for label, axis in self.axis_enums.items():
                axis_values[label] = sdl2.SDL_GameControllerGetAxis(self.standardController, axis) / 32767.0

            # grab normalized analog axis positions
            # leftX = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTX) / 32767.0
            # leftY = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_LEFTY) / 32767.0
            # leftTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERLEFT) / 32767.0
            # rightTrigger = sdl2.SDL_GameControllerGetAxis(self.standardController, sdl2.SDL_CONTROLLER_AXIS_TRIGGERRIGHT) / 32767.0

            # self.updateStickImage(leftX, leftY)
            self.context.handleStickInput(axis_values)

            for button in range(sdl2.SDL_CONTROLLER_BUTTON_MAX):
                isPressed = bool(sdl2.SDL_GameControllerGetButton(self.standardController, button))
                
                # This should be handled differently since it depends on the profile.inputMap. This raw "GetStringForButton" should be passed and handled by the self.context
                # buttonName = self.n64Map.get(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
                # self.updateButtonImage(buttonName, isPressed)
                self.context.handleButtonInput(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper(), isPressed)
            
            # This block handles N64 controllers specifically, as the Z trigger reads as axis 4, rather than a button. This code reads the axis, and adds the button to the button dict.
            # some usb adapters poll at lower rates, so a held button, especially one that reads as an analog axis, will dip low for a frame when held. I updated this block to account for that so the button doesnt refire every frame unless i want it to. 
            joy = sdl2.SDL_GameControllerGetJoystick(self.standardController)
            if sdl2.SDL_JoystickNumAxes(joy) > 4:
                axisVal = sdl2.SDL_JoystickGetAxis(joy, 4)
                
                # zPressed = self.handleTriggerAsButton(axisVal) # Using method

                # if axisVal > 16000:
                #     self.zLow = 0
                #     zPressed = True
                # elif axisVal < 8000:
                #     self.zLow = getattr(self, "zLow", 0) + 1
                #     zPressed = self.prevButtons.get("Z", False) if self.zLow < 2 else False
                # else:
                #     zPressed = self.prevButtons.get("Z", False)

                # buttonName = self.n64Map.get("Z", "Z") # Prob broken for now
                # self.updateButtonImage(buttonName, zPressed)
                self.context.handleButtonInput("Z", False)
                

        elif self.genericController:
            numButtons = sdl2.SDL_JoystickNumButtons(self.genericController)

            if sdl2.SDL_JoystickNumAxes(self.genericController) >= 2:
                # leftX = sdl2.SDL_JoystickGetAxis(self.genericController, 0) /32767.0
                # leftY = sdl2.SDL_JoystickGetAxis(self.genericController, 1) / 32767.0
                for label, axis in self.axis_enums.items():
                    axis_values[label] = sdl2.SDL_GameControllerGetAxis(self.genericController, axis) / 32767.0

            for button in range(numButtons):
                isPressed = bool(sdl2.SDL_GameControllerGetButton(self.standardController, button)) # WONT WORK - needs to be Joystick function with self.genericController
                buttonName = self.n64Map.get(sdl2.SDL_GameControllerGetStringForButton(button).decode("utf-8").upper())
                # self.updateButtonImage(buttonName, isPressed)
                self.context.handleButtonInput(buttonName, isPressed)

            # This wont work for generic since it attempts to get Joystick reference from a SDtandard controller
            # joy = sdl2.SDL_GameControllerGetJoystick(self.standardController)
            # if sdl2.SDL_JoystickNumAxes(joy) > 4:
            if sdl2.SDL_JoystickNumAxes(self.genericController) > 4: # This corresponds to AXIS 4 which is LEFTTRIGGER. it will be present in `axis_values` as `lefttrigger`. However, in the dict, it has already been normalized
                axisVal = sdl2.SDL_JoystickGetAxis(joy, 4) # Z axis (as button)
                
                # zPressed = self.handleTriggerAsButton(axisVal) # Using method
            
                # if axisVal > 16000:
                #     self.zLow = 0
                #     zPressed = True
                # elif axisVal < 8000:
                #     self.zLow = getattr(self, "zLow", 0) + 1
                #     zPressed = self.prevButtons.get("Z", False) if self.zLow < 2 else False
                # else:
                #     zPressed = self.prevButtons.get("Z", False)
            
                buttonName = self.n64Map.get("Z", "Z")
                # self.updateButtonImage(buttonName, zPressed)
                self.context.handleButtonInput(buttonName, isPressed)
        
        # waits for 16 ms before calling the loop again. results in approx. 60 fps update time
        # Moved to being handled by the calling class        
        # self.after(16, self.updateLoop)
        self.context.updateInputFrame()        
        
    # This will eventually depend on the map and should happen 'in-self.context'
    # In other words, the calling class (self.context) should take the axis input and parse it according to the profile.inputMap and not here, same as buttons
    def handleTriggerAsButton(self, axisVal) -> bool:
        
        if axisVal > 16000:
            self.zLow = 0
            zPressed = True
        elif axisVal < 8000:
            self.zLow = getattr(self, "zLow", 0) + 1
            zPressed = self.prevButtons.get("Z", False) if self.zLow < 2 else False
        else:
            zPressed = self.prevButtons.get("Z", False)
            
        return zPressed





















class Mapping:
    def __init__(self) -> None:
        
        pass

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
        
        defaultProfile = dataLoader.getProfile("default")
        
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
        

        
        

def createProfile(): pass

dataLoader = DataLoader()
inputListener = InputHandler()

app = ProfileTest()
app.mainloop()
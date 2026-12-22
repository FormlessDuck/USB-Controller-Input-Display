from InputListener import InputHandler
from .InputDisplayCanvas import InputDisplayCanvas
from .ControllerInfoFrame import ControllerInfoFrame
from .MappingEditor import MappingEditor

import customtkinter as ctk
import sdl2
import ctypes
from PIL import Image, ImageTk

class NewProfileWindow(ctk.CTkToplevel):
    def __init__(self, master, dataLoader, inputHandler):
        super().__init__(master)
        
        self.dataLoader = dataLoader
        self.inputHandler = inputHandler
        
        self.chosenLayoutName = "N64"
        self.chosenLayout = self.dataLoader.layouts.get(self.chosenLayoutName)

        self.inputMapVar = self.chosenLayout.get("inputMap", None)

        self.setupUI()

        self.controller_info_frame.setLayout(self.chosenLayout)
        
        self.mapDetailsPaneShown = False
    
    # UI Setup
    def setupUI(self):
        self.minsize(width=500, height=0)
        # Window setup
        self.title("Profile Editor")
        self.resizable(True, True)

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
        
        # -------------------------------------------------

        # 1. Text Entry (Name)
        ctk.CTkLabel(self.form_frame, text="Profile Name:").grid(
            row=1, column=0, padx=(20, 10), pady=10, sticky="w"
        )
        
        self.name_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Jane Doe")
        self.name_entry.grid(row=1, column=1, padx=(0, 20), pady=10, sticky="ew")
        
        # -------------------------
        
        # 2. Checkbox (Terms)
        self.custom_layout_var = ctk.BooleanVar(value=False)
        self.custom_layout = ctk.CTkCheckBox(
            self.form_frame, 
            text="Use Custom Layout", 
            variable=self.custom_layout_var,
            command=self.customLayoutToggle
        )
        self.custom_layout.grid(row=2, column=0, columnspan=2, padx=20, pady=(15, 10), sticky="w")
        
        # --------------------------------------
        
        # 3. Dropdown / OptionMenu (Role)
        layoutNames = []
        for layout, data in self.dataLoader.layouts.items():
            layoutNames.append(layout)
            
        ctk.CTkLabel(self.form_frame, text="Layout:").grid(
            row=3, column=0, padx=(20, 10), pady=10, sticky="w"
        )
        self.layout_select = ctk.CTkOptionMenu(
            # self.form_frame, values=["Developer", "Designer", "Manager", "Other"]
            self.form_frame, values=layoutNames, command=self.layoutSelectCallback
        )
        self.layout_select.grid(row=3, column=1, padx=(0, 20), pady=10, sticky="ew")

        # # ------------------ Controller Info --------------------
        
        
        self.controller_info_frame = ControllerInfoFrame(self.form_frame, self.dataLoader, self.inputHandler)
        self.controller_info_frame.grid(row=4, column=0, columnspan=2, padx=(15,15), pady=(15,15), sticky="neswew")
        
        self.controller_none = ctk.CTkLabel(
            self.form_frame,
            text = "No Controller detected. Connect a controller to see info and test mappings.",
            bg_color = "Gray15",
            fg_color="Gray15")

        self.auto_choose_profile_var = ctk.BooleanVar(value=False)
        self.auto_choose_profile = ctk.CTkCheckBox(
            self.controller_info_frame, 
            text="Auto Switch to Profile when connecting this controller", 
            variable=self.auto_choose_profile_var,
            # command=self.customLayoutToggle
        )
        self.auto_choose_profile.grid(row=5, column=0, columnspan=2, padx=10, pady=(15, 10), sticky="w")
        
        # --------------------------------------------

        self.form_frame.grid_rowconfigure(5, weight=1)
        
        # ------ InputDisplayCanvas

        self.InputDisplayCanvas = InputDisplayCanvas(self.form_frame, self.dataLoader)
        self.InputDisplayCanvas.grid(row=10, rowspan=2,  column=0, columnspan=2, padx=20, pady=(0,10), sticky="n")
        self.InputDisplayCanvas.drawUIMap(self.chosenLayoutName)
        
        # --------------------------------------------------------

        # Status / Error Message Label
        # self.status_label = ctk.CTkLabel(self.form_frame, text="", text_color="#ff5555")
        # self.status_label.grid(row=8, column=0, columnspan=2, pady=(0, 5))

        # # Submit Button
        self.submit_btn = ctk.CTkButton(
            self.form_frame, text="Submit Form", command=self.submit_form
        )
        self.submit_btn.grid(row=12, column=0, columnspan=2, padx=20, pady=(5, 20), sticky="ew")
        
        # ---------- Map Details/Edit------------
        
        self.mapDetailsFrame = ctk.CTkFrame(self)
        self.mapDetailsFrame.grid(row=0, column=5, columnspan=500, sticky="nesw")
        


        # -----------------
        
        self.mappingEditor = MappingEditor(self.mapDetailsFrame, self.saveInputMapChanges, width= 400)
        # self.mappingEditor.grid(
        #         row=1, column=5, rowspan=100, 
        #         padx=(10,20), pady=25,
        #         sticky="nesw")

        self.mapExpandBtn = ctk.CTkButton(
            self.form_frame,
            text="View Map",
            command=self.toggleMapDetailsPane
        )
        self.mapExpandBtn.grid(row=9, column=0, columnspan=2, padx=20, pady=(5, 20), sticky="ew")

    # ---------------------------------------------------
    # ------------------ UI Events ----------------------
    # ---------------------------------------------------    
    
    def customLayoutToggle(self):
        if self.custom_layout_var.get() is True:
            self.layout_select.configure(state = "disabled")
        else:
            self.layout_select.configure(state = "normal")
    
    def submit_form(self):
        # print(self.inputMapVar)
        # TODO move to DataLoader
        # newProfile = Profile("try", "N64", "new", False)
        # with open("data.json", "w", encoding="utf-8") as f:
        #     json.dump(newProfile, f, indent=4)
        
        # Since this profile is JUST the n64 stuff, this is all that's needed
        isCustomLayout = self.custom_layout_var.get()
        layoutBase = ""
        # if isCustomLayout:
        #     pass
        # else:
        layoutBase = self.chosenLayoutName

            # Convert self.inputMappingVar to dict
        print("NewP: FINAL arr -------", self.inputMapVar)
        
        profileName = self.name_entry.get()
        if profileName == "":
            profileName = f"Profile_{len(self.dataLoader.profiles)}"
        
        profileDefaultsN64 = {
                "name": profileName,
                "hasCustomLayout": isCustomLayout,
                "layoutBase": layoutBase, # Reference to existing default layout
                "layout": layoutBase, # Actual custom ui layout if exists
                "inputMapBase": self.chosenLayoutName, # Reference to existing default inputMap
                "inputMap": self.inputMapVar, # Actual custom inputMap
            }

        profiles = self.dataLoader.profiles.copy()
        
        profiles.append(profileDefaultsN64)
        
        self.dataLoader.saveProfile(profiles)
    

        # Profile Select dropdown event
    def layoutSelectCallback(self, choice):
        self.chosenLayoutName = choice
        if choice in self.dataLoader.layouts:
            self.InputDisplayCanvas.drawUIMap(choice)
            self.chosenLayout = self.dataLoader.layouts.get(self.chosenLayoutName)
            self.inputMapVar = self.chosenLayout.get("inputMap")
            self.controller_info_frame.setLayout(self.chosenLayout)
            
            if self.mapDetailsPaneShown:
                self.mappingEditor.refreshView(self.chosenLayout)
            
    def toggleMapDetailsPane(self):
        self.mapDetailsPaneShown = not self.mapDetailsPaneShown
        if self.mapDetailsPaneShown:
            
            # Pack it (make visible)
            self.mappingEditor.grid(
                row=1, column=0, columnspan=2,
                padx=(10,20), pady=25,
                sticky="nesw")

          
            if self.activeController: # if controller is connected at the time of showing the mappings, give the detected inputs
                self.mappingEditor.setInputValues(self.inputHandler.getControllerInputs(self.activeController))
                
            self.mappingEditor.refreshView(self.chosenLayout)

        else:
            self.mappingEditor.grid_forget()
            
    # -------------------------------------
    # ---------- Window/Widget stuff ------  
    # -------------------------------------    
    
    def saveInputMapChanges(self, inputMapData: dict):
        self.inputMapVar = inputMapData
    
    # -----------------------------------------------------
    # --------------- Input Handling ----------------------
    # -----------------------------------------------------
    
    # Called when input read is done. This is the 'Update' method and should continue the input loop
    def updateInputFrame(self):
        self.after(16, self.inputHandler.updateLoop)
    
   # Passed off to a child canvs. multiple widgets can be sent inpuit using these though.
    def handleButtonInput(self, isPressed = False, isReleased = False, rawName = None, mappedName = None):
        if mappedName is None:
            mappedButton = self.chosenLayout.get("inputMap").get(rawName, None)
            if mappedButton is not None:
                mappedName = mappedButton

        if mappedName is None:
            mappedName = rawName
        
        
        self.InputDisplayCanvas.updateButtonImage(mappedName, isPressed, isReleased)
        
        if isPressed:
            self.controller_info_frame.handleButtonInput(True, rawName, mappedName)

        if self.mapDetailsPaneShown:
            self.mappingEditor.handleButtonInput(isPressed, rawName, mappedName)
                    
        
    def handleAxisInput(self, axisArr):
        self.InputDisplayCanvas.updateAxisImage(axisArr)
        self.controller_info_frame.handleAxisInput(axisArr)
        pass
        
    def handleControllerConnect(self, type, name, controller):
        self.activeController = controller
        self.InputDisplayCanvas.handleControllerConnect(type, name, controller)
        
        self.controller_info_frame.handleControllerConnect(type, name, controller)
        
        self.canvas_hint = ctk.CTkLabel(
            self.controller_info_frame, 
            text="Press buttons to test mapping layout", 
            fg_color="Gray45", 
            height=6
            )
        
        self.canvas_hint.grid(row=10, column=0, columnspan=2, padx=(30,30), pady=(10,10), sticky="ew")
        
        self.controller_none.grid_forget()
        
        # Reshow the controller info frame on connection
        self.controller_info_frame.grid(row=4, column=0, columnspan=2, padx=(15,15), pady=(15,15), sticky="neswew")
        
        inputVals = self.inputHandler.getControllerInputs(controller)
        self.mappingEditor.setInputValues(inputVals)
        

        pass
        
    def handleCloseActiveControllers(self):
        self.InputDisplayCanvas.handleCloseActiveControllers()

        self.controller_info_frame.handleCloseActiveControllers()
            
        self.controller_info_frame.grid_forget()

        self.controller_none.grid(row=4, column=0, columnspan=2, padx=(15,15), pady=(15,15), sticky="neswew")
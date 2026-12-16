from InputListener import InputHandler
from .InputDisplayCanvas import InputDisplayCanvas
from .ControllerInfoFrame import ControllerInfoFrame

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

        self.setupUI()

        self.controller_info_frame.setLayout(self.chosenLayout)
        
        self.mapDetailsPaneShown = False
        self.mapDetailsPaneLastPressed = None
        pass
    
    # UI Setup
    def setupUI(self):
        self.minsize(width=500, height=0)
        # Window setup
        self.title("User Registration Form")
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
        self.InputDisplayCanvas.grid(row=10, rowspan=2,  column=0, columnspan=2, padx=20, pady=(0,10), sticky="new")
        self.InputDisplayCanvas.drawUIMap()
        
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
        
        
        
        self.mapFrame = ctk.CTkFrame(
                self,
                width=300
            )
        # self.mapFrame.grid(
        #     row=0, column=5, rowspan=100, 
        #     padx=(10,20), pady=(10,10),
        #     sticky="nesw"
        #     )

        self.mapExpandBtn = ctk.CTkButton(self.form_frame,
                                          text="View Map",
                                          command=self.toggleMapDetailsPane
                                          )
        self.mapExpandBtn.grid(row=9, column=0, columnspan=2, padx=20, pady=(5, 20), sticky="ew")

    #UI Events
    
    def customLayoutToggle(self):
        if self.custom_layout_var.get() is True:
            self.layout_select.configure(state = "disabled")
        else:
            self.layout_select.configure(state = "normal")
    
    def submit_form(self):
        # TODO move to DataLoader
        # newProfile = Profile("try", "N64", "new", False)
        # with open("data.json", "w", encoding="utf-8") as f:
        #     json.dump(newProfile, f, indent=4)
        
        # Since this profile is JUST the n64 stuff, this is all that's needed
        isCustomLayout = self.custom_layout_var.get()
        layoutBase = ""
        if isCustomLayout:
            pass
        else:
            layoutBase = self.chosenLayoutName
        
        profileDefaultsN64 = {
                "name": self.name_entry.get(),
                "hasCustomLayout": isCustomLayout,
                "layoutBase": layoutBase, # Reference to existing default layout
                "layout": {}, # Actual custom inputMap
                "hasCustomInputMap": False,
                "inputMapBase": "N64", # Reference to existing default inputMap
                "inputMap": {}, # Actual custom inputMap
            }

        profiles = []
        
        profiles.append(profileDefaultsN64)
        
        self.dataLoader.saveProfile(profiles)

        pass
    

        # Profile Select dropdown event
    def layoutSelectCallback(self, choice):
        self.chosenLayoutName = choice
        if choice in self.dataLoader.layouts:
            self.InputDisplayCanvas.drawUIMap(choice)
            self.chosenLayout = self.dataLoader.layouts.get(self.chosenLayoutName)
            self.controller_info_frame.setLayout(self.chosenLayout)
            
    def toggleMapDetailsPane(self):
        self.mapDetailsPaneShown = not self.mapDetailsPaneShown
        if self.mapDetailsPaneShown:
            self.mapFrame.grid(
                row=0, column=5, rowspan=100, 
                padx=(10,20), pady=(10,10),
                sticky="nesw")
            
            # Populate map details
            
            self.c_label_a = ctk.CTkLabel(
                    self.mapFrame, 
                    text="Standard", 
                    font = ctk.CTkFont(size=16), 
                    border_color="Gray45",
                    border_width=1
                )
            self.c_label_a.grid(
                row=0, column=0, padx=(5, 0), pady=(5,5), sticky="ew", columnspan=2
            )
                
            self.c_label_b = ctk.CTkLabel(self.mapFrame, text="Mapped", font = ctk.CTkFont(size=16),
                border_color="Gray45",
                border_width=1
            )
            self.c_label_b.grid(
                row=0, column=3, padx=(5, 5), pady=(5,0), sticky="ew", columnspan=2
            )
            
            self.grid_columnconfigure(0, weight=1)
            self.grid_columnconfigure(1, weight=0)
            self.grid_columnconfigure(2, weight=1)
            
            self.mapDetailItems = {}
            
            _row_offset = 0
            for input, output in self.chosenLayout.get("inputMap").items():
                print(input)
                if input == "axisAsButton": continue
                
                # -------
                # input is rawName not mappedName of the button (before map conversion)
                # Output is mapped  (after map conversion)
                self.mapDetailItems[input] = []

                # [frame, inputLabel, arrow, outputLabel, image, imageLa]
                
                rowFrame = ctk.CTkFrame(
                        self.mapFrame,
                        border_color="Gray45",
                        border_width=1,
                        fg_color="Gray15",
                    )
                rowFrame.grid(
                        row=1 + _row_offset,
                        column=0, columnspan=5,
                        pady=(10,10), padx=(5,10),
                        sticky="nesw"
                    )
                self.mapDetailItems[input].append(rowFrame)
                
                # --------

                rowFrame.grid_columnconfigure(1, weight=1)
                rowFrame.grid_columnconfigure(2, weight=0)
                rowFrame.grid_columnconfigure(3, weight=1)

                c_input_a = ctk.CTkLabel(rowFrame, text=input,
                    border_color="Gray45",
                    border_width=1,
                    width=100
                )
                c_input_a.grid(
                    row=1 + _row_offset, column=1, padx=(5, 5), pady=(5,5), sticky="new"
                )
                
                self.mapDetailItems[input].append(c_input_a)
        
                c_input_arrow = ctk.CTkLabel(rowFrame, text=" ==> ")
                c_input_arrow.grid(
                    row=1 + _row_offset, column=2, padx=(5, 5), pady=(5,5), sticky="ew", rowspan=2
                )
                self.mapDetailItems[input].append(c_input_arrow)
                
                
                c_input_b = ctk.CTkLabel(rowFrame, text=output, width=100,border_color="Gray45", border_width=1)
                c_input_b.grid(
                    row=1 + _row_offset, column=3, padx=(5, 5), pady=(5,5), sticky="new"
                )
                self.mapDetailItems[input].append(c_input_b)

                # -- Image --

                image = None
                
                layoutButton = self.chosenLayout.get("buttons").get(output, None)
                if layoutButton is not None:
                    image = ctk.CTkImage(Image.open(layoutButton.get("pressed")), size=(32,32))
                    
                if image is None:
                    image = ctk.CTkImage(Image.new("RGBA", color=(0,0,0,0), size=(32,32)))
        
                self.mapDetailItems[input].append(image)

                c_input_image = ctk.CTkLabel(rowFrame, text="", image=image, height=32, width=32)
                c_input_image.grid(
                    row=0 + _row_offset, column=4, padx=(5, 10), pady=(5,5), sticky="nsew", rowspan=2
                )
                
                self.mapDetailItems[input].append(c_input_image)
                
                # -----------
                
                _row_offset = _row_offset + 2

        else:
            self.mapFrame.grid_forget()
            
        
    
     # ---- Input Handling
    
    # Called when input read is done. This is the 'Update' method and should continue the input loop
    def updateInputFrame(self):
        self.after(16, self.inputHandler.updateLoop)
    
   # Passed off to a child canvs. multiple widgets can be sent inpuit using these though.
    def handleButtonInput(self, isPressed = False, rawName = None, mappedName = None):
        if mappedName is None:
            mappedButton = self.chosenLayout.get("inputMap").get(rawName, None)
            if mappedButton is not None:
                mappedName = mappedButton

        if mappedName is None:
            mappedName = rawName
        
        
            

        self.InputDisplayCanvas.updateButtonImage(mappedName, isPressed)
        
        if isPressed:
            self.controller_info_frame.handleButtonInput(True, rawName, mappedName)
            


        if self.mapDetailsPaneShown:
            if self.mapDetailsPaneLastPressed == rawName: # skip
                return
            else:
                
                if isPressed:
                    # print(self.mapDetailsPaneLastPressed, self.mapDetailItems)
                # Unhighlight all (or just the last pressed)
                    lastPressed = self.mapDetailItems.get( self.mapDetailsPaneLastPressed, None)    
                    if self.mapDetailsPaneLastPressed is not None and lastPressed is not None:
                        # print("-----------------------------------")
                        lastPressed[0].configure(fg_color="Gray15")
                    
                    mappingRowFrame = self.mapDetailItems[rawName][0]
                    mappingRowFrame.configure(fg_color="Gray35")
                    # un-Highlight prev
                    # highlight new
                    self.mapDetailsPaneLastPressed = rawName
                    
            
        
        
        
    def handleStickInput(self, axisArr):
        self.InputDisplayCanvas.updateAxisImage(axisArr)
        self.controller_info_frame.handleStickInput(axisArr)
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
        pass
        
    def handleCloseActiveControllers(self):
        self.InputDisplayCanvas.handleCloseActiveControllers()

        self.controller_info_frame.handleCloseActiveControllers()
            
        self.controller_info_frame.grid_forget()

        self.controller_none.grid(row=4, column=0, columnspan=2, padx=(15,15), pady=(15,15), sticky="neswew")
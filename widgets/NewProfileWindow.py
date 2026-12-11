from .InputDisplayCanvas import InputDisplayCanvas
import customtkinter as ctk

class NewProfileWindow(ctk.CTkToplevel):
    def __init__(self, master, dataLoader, inputHandler):
        super().__init__(master)
        
        self.dataLoader = dataLoader
        self.inputHandler = inputHandler

        self.setupUI()
        pass
    
    # UI Setup
    def setupUI(self):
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
        for layout, data in self.dataLoader.layouts.items():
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

        self.InputDisplayCanvas = InputDisplayCanvas(self.form_frame, self.dataLoader, self.inputHandler)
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

    
    #UI Events
    
    def customLayoutToggle(self):
        if self.custom_layout_var is True:
            self.layout_select.configure(state = "disabled")
        else:
            self.layout_select.configure(state = "normal")
    
    def submit_form(self):
        # TODO move to DataLoader
        # newProfile = Profile("try", "N64", "new", False)
        # with open("data.json", "w", encoding="utf-8") as f:
        #     json.dump(newProfile, f, indent=4)

        pass
    

        # Profile Select dropdown event
    def profileSelectCallback(self, choice):
        if choice in self.dataLoader.layouts:
            self.InputDisplayCanvas.drawUIMap(choice)
    
     # ---- Input Handling
    
    # Called when input read is done. This is the 'Update' method and should continue the input loop
    def updateInputFrame(self):
        self.after(16, self.inputHandler.updateLoop)
    
   # Passed off to a child canvs. multiple widgets can be sent inpuit using these though.
    def handleButtonInput(self, name, isPressed):
        self.InputDisplayCanvas.updateButtonImage(name, isPressed)
        
    def handleStickInput(self, axisArr):
        # self.InputDisplayCanvas.updateStickImage(axisArr)
        pass
        
    def handleControllerConnect(self, type, name, controller):
        self.InputDisplayCanvas.handleControllerConnect(type, name, controller)
        pass
        
    def handleCloseActiveControllers(self):
        self.InputDisplayCanvas.handleCloseActiveControllers()
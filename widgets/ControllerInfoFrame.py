import customtkinter as ctk
from PIL import Image, ImageTk


class ControllerInfoFrame(ctk.CTkFrame):
    def __init__(self, master, dataLoader, inputHandler, **kargs):
        super().__init__(master, **kargs)
        
        self.dataLoader = dataLoader
        self.inputHandler = inputHandler
        
        # To compare input against and provide mapping name. Otherwise, only show raw input
        self.chosenLayout = None
        
        self.setupUI()
        
    def setupUI(self):
        self.setvar("releif", "sunken")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        config = {
            "corner_radius": 0,
            "border_width": 1,
            "border_color": "black",
            "bg_color": "Gray10"
            }
        
        self.configure(config)
        
        ctk.CTkLabel(self, text="Controller Info", font=ctk.CTkFont(size=16, weight="bold")).grid(
                row=1, column=0, columnspan=2, padx=(30,30), pady=(5,10), sticky="new"
            )

        ctk.CTkLabel(self, text="Name:").grid(
            row=2, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.controller_label = ctk.CTkLabel(self, text="None", bg_color="Gray15")
        self.controller_label.grid(
            row=2, column=1, padx=(5, 5), pady=(5,0), sticky="w"
        )

        ctk.CTkLabel(self, text="Type:").grid(
            row=3, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.controller_type = ctk.CTkLabel(self, text="Unknown", bg_color="Gray15")
        self.controller_type.grid(
            row=3, column=1, padx=(5, 5), pady=(5,0), sticky="w"
        )
        
        ctk.CTkLabel(self, text="Guuid:").grid(
            row=4, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.controller_frame_guuid = ctk.CTkLabel(self, text="235879fhgubkwsj")
        self.controller_frame_guuid.grid(
            row=4, column=1, padx=(5, 5), pady=(5,0), sticky="w"
        )
        
        self.c_input_label = ctk.CTkLabel(self, text="Input:")
        self.c_input_label.grid(
            row=6, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.grid_columnconfigure(1, weight=1)
        
        
        self.controller_input_view = ctk.CTkFrame(
            self,
            corner_radius=0,
            border_width=1,
            border_color="Gray25",
            bg_color="black"
        )
        self.controller_input_view.grid(row=6, column=1, columnspan=2, padx=(5,10), pady=(5,5), sticky="nesw")

        self.c_input_a = ctk.CTkLabel(self.controller_input_view, text="A")
        self.c_input_a.grid(
            row=0, column=1, padx=(5, 5), pady=(5,0), sticky="e"
        )
        
        self.c_input_arrow = ctk.CTkLabel(self.controller_input_view, text=" ==> ")
        self.c_input_arrow.grid(
            row=0, column=2, padx=(5, 5), pady=(5,0), sticky="e"
        )

        self.c_input_b = ctk.CTkLabel(self.controller_input_view, text="B")
        self.c_input_b.grid(
            row=0, column=3, padx=(5, 5), pady=(5,0), sticky="e"
        )
        
        self.c_input_image = ctk.CTkLabel(self.controller_input_view, text="")
        self.c_input_image.grid(
            row=0, column=4, padx=(5, 5), pady=(5,0), sticky="e"
        )
        
    def getMappingImageForInput(self, input):
        mapping = self.chosenLayout
        layout = mapping.get("buttons")
        button = layout.get(input, None)
        
        image = None
        
        if button is not None:
            _image = Image.open(button.get("pressed", {}))
            image = ctk.CTkImage( _image, size=(32,32 ))
            self.c_input_image.configure(image = image)
        
    def handleControllerConnect(self, type, name, controller):
        self.activeController = controller
        
        self.controller_label.configure(text = name)
        
        self.controller_frame_guuid.configure(text = self.inputHandler.getControllerGUUID(controller))
        self.controller_type.configure(text=type)
        
    def handleCloseActiveControllers(self):
        self.controller_label.configure(text = "None")
        if hasattr(self,"canvas_hint"):
            self.canvas_hint.destroy()
            
    def handleButtonInput(self, isPressed, rawName = None, mappedName = None):
        self.lastPressed = rawName
            # get input
        
        if mappedName is None:
            mappedName = "None"
            
        self.c_input_a.configure(text=rawName)
        self.c_input_b.configure(text=mappedName)
        self.getMappingImageForInput(mappedName)
            
    def setLayout(self, layout):
        self.chosenLayout = layout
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
            row=2, column=1, padx=(15, 5), pady=(5,0), sticky="ew"
        )

        ctk.CTkLabel(self, text="Type:").grid(
            row=3, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.controller_type = ctk.CTkLabel(self, text="Unknown", bg_color="Gray15")
        self.controller_type.grid(
            row=3, column=1, padx=(15, 5), pady=(5,0), sticky="ew"
        )
        
        ctk.CTkLabel(self, text="Guuid:").grid(
            row=4, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.controller_frame_guuid = ctk.CTkLabel(self, text="235879fhgubkwsj", bg_color="Gray15")
        self.controller_frame_guuid.grid(
            row=4, column=1, padx=(15, 5), pady=(5,0), sticky="ew"
        )
        
        self.c_input_label = ctk.CTkLabel(self, text="Input:")
        self.c_input_label.grid(
            row=6, column=0, padx=(10, 5), pady=(5,0), sticky="w"
        )
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        
        
        self.controller_input_view = ctk.CTkFrame(
            self,
            corner_radius=0,
            border_width=1,
            border_color="Gray25",
            bg_color="black"
        )
        self.controller_input_view.grid(row=6, column=1, columnspan=2, padx=(5,5), pady=(5,5), sticky="nesw")

        self.c_label_a = ctk.CTkLabel(
            self.controller_input_view, 
            text="Standard", 
            font = ctk.CTkFont(size=10), 
            border_color="white",
            border_width=1
        )
        self.c_label_a.grid(
            row=0, column=1, padx=(5, 5), pady=(5,0), sticky="ew"
        )

        self.c_input_a = ctk.CTkLabel(self.controller_input_view, text="A",
            border_color="white",
            border_width=1
        )
        self.c_input_a.grid(
            row=1, column=1, padx=(5, 5), pady=(0,5), sticky="new"
        )
        
        self.c_input_arrow = ctk.CTkLabel(self.controller_input_view, text=" ==> ")
        self.c_input_arrow.grid(
            row=0, column=2, padx=(5, 5), pady=(5,5), sticky="ew", rowspan=2
        )
        
        self.c_label_b = ctk.CTkLabel(self.controller_input_view, text="Mapped", font = ctk.CTkFont(size=10),
            border_color="white",
            border_width=1
        )
        self.c_label_b.grid(
            row=0, column=3, padx=(5, 5), pady=(5,0), sticky="ew"
        )

        self.c_input_b = ctk.CTkLabel(self.controller_input_view, text="B", border_color="white", border_width=1)
        self.c_input_b.grid(
            row=1, column=3, padx=(5, 5), pady=(0,5), sticky="new"
        )
        
        temp_img = ctk.CTkImage(Image.new("RGBA", color=(0,0,0,0), size=(32,32)))
        self.c_input_image = ctk.CTkLabel(self.controller_input_view, text="", image=temp_img, height=32, width=32)
        self.c_input_image.grid(
            row=0, column=4, padx=(5, 10), pady=(0,5), sticky="nsew", rowspan=2
        )
        
        # self.c_input_image = ctk.CTkImage(Image.new("RGBA" ,size=(28,28),color= (0, 0, 0, 0)), size=(28,28))
        # self.c_input_image.grid(
        #     row=1, column=4, padx=(5, 5), pady=(0,5), sticky="nsew"
        # )
        
        # self.controller_input_view.grid_columnconfigure(0, weight=1, uniform="col")
        self.controller_input_view.grid_columnconfigure(1, weight=1, uniform="col")
        # self.controller_input_view.grid_columnconfigure(2, weight=1, uniform="col")
        self.controller_input_view.grid_columnconfigure(3, weight=1, uniform="col")
        # self.controller_input_view.grid_columnconfigure(4, weight=1, uniform="col")
        
    def getMappingImageForInput(self, input):
        mapping = self.chosenLayout
        layout = mapping.get("buttons")
        button = layout.get(input, None)
        
        image = None
        
        if button is not None:
            _image = Image.open(button.get("pressed", {}))
            image = ctk.CTkImage( _image, size=(32,32 ))

        return image

    # def getMappingImageForAxisInput(self, stick_or_trigger: str, axisName = None):
    #     image = None
        
    #     print(axisName)
    #     if axisName is not None:
    #         # Sticks
    #         if stick_or_trigger == "stick":
    #             sticks = self.chosenLayout.get("sticks")
    #             for label, stickData in sticks.items():
    #                 if label in axisName:
    #                     print(label)
    #                     image = stickData.get("image", None)
    #                     # Found stick

    #         if image is not None:
    #             # Do trigger
    #             return image
            
    #         # triggers
    #         if stick_or_trigger == "trigger":
    #             triggers = self.chosenLayout.get("triggers")
    #             for label, triggerData in triggers.items():
    #                 if label in axisName:
    #                     image = triggerData.get("pressed")
                    
    #         if image is not None:
    #             return image
            
    #     return image

    #     pass
        
    def handleControllerConnect(self, type, name, controller):
        self.activeController = controller
        
        self.controller_label.configure(text = name)
        
        self.controller_frame_guuid.configure(text = self.inputHandler.getControllerGUUID(controller))
        self.controller_type.configure(text=type)
        
    def handleCloseActiveControllers(self):
        self.controller_label.configure(text = "None")
        # if hasattr(self,"canvas_hint"):
        #     self.canvas_hint.grid_forget()
            
    def handleButtonInput(self, isPressed, rawName = None, mappedName = None):
        self.lastPressed = rawName
            # get input
        
        if mappedName is None:
            mappedName = "None"
            
        self.c_input_a.configure(text=rawName)
        self.c_input_b.configure(text=mappedName)
        image = self.getMappingImageForInput(mappedName)
        self.c_input_image.configure(image = image)
        
    def handleStickInput(self, axisArr):
        deadZoneFromMap = 0.08

        axisLabel = None
        axisVal = 0.0
        
        image = None

        # Left stick
        if (abs(axisArr["leftX"]), abs(axisArr["leftY"])) > (0.0 + deadZoneFromMap, 0.0 + deadZoneFromMap):
            LStick = self.chosenLayout.get("sticks").get("left", None)
            if LStick is not None:
                axisLabel = "left (stick)"
                axisVal = (axisArr["leftX"] + axisArr["leftY"]) / 2
                image = ctk.CTkImage(Image.open(LStick["image"]), size=(32,32))

        # right stick
        if (abs(axisArr["rightX"]), abs(axisArr["rightY"])) > (0.0 + deadZoneFromMap, 0.0 + deadZoneFromMap):
            RStick = self.chosenLayout.get("sticks").get("right", None)
            if RStick is not None:
                axisLabel = "right (stick)"
                axisVal = (axisArr["rightX"] + axisArr["rightY"]) / 2
                image = ctk.CTkImage(Image.open(RStick["image"]), size=(32,32))
                
        if abs(axisArr["lefttrigger"]) or abs(axisArr["righttrigger"]) > 0.0 + deadZoneFromMap:
            triggers = self.chosenLayout.get("triggers", None)
            if "axisAsButton" in self.chosenLayout:
                trigger_btns = self.chosenLayout["axisAsButton"]
                if "lefttrigger" in trigger_btns:
                    self.handleButtonInput(True, "lefttrigger", trigger_btns["lefttrigger"])
                if "righttrigger" in trigger_btns:
                    self.handleButtonInput(True, "righttrigger", trigger_btns["righttrigger"])
            else:
                if abs(axisArr["lefttrigger"]):
                    axisLabel = "lefttrigger"
                    axisVal = axisArr["lefttrigger"]
                    
                    if triggers is not None:
                        lTrigger = triggers.get("left", None)
                        if lTrigger is None: return 
                        pressedImage = lTrigger.get("pressed")
                        image = ctk.CTkImage(Image.open(pressedImage))
                        
                if abs(axisArr["righttrigger"]):
                    axisLabel = "righttrigger"
                    axisVal = axisArr["righttrigger"]
                    
                    if triggers is not None:
                        rTrigger = triggers.get("right", None)
                        if rTrigger is None: return
                        pressedImage = rTrigger.get("pressed")
                        image = ctk.CTkImage(Image.open(pressedImage))
                
            
        if axisLabel == None:
            return
        


            
        self.c_input_a.configure(text=axisLabel)
        self.c_input_b.configure(text=f"{axisVal:.4f}") # print(f"{num:.2f}") 
        self.c_input_image.configure(image = image)
        pass
            
    def setLayout(self, layout):
        self.chosenLayout = layout
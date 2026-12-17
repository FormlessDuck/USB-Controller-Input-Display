import customtkinter as ctk
import sdl2
import ctypes
from PIL import Image, ImageTk

# self.mapDetailsPaneLastPressed = None

class MappingEditor(ctk.CTkFrame):
    def __init__(self, master, **kargs):
        super().__init__(master, **kargs)
        
        self.lastPressed = None
        self.mapDetailItems = {}
        
        self.setupUI()
        
    def setupUI(self):
        
        self.c_label_a = ctk.CTkLabel(
                    self, 
                    text="Standard", 
                    font = ctk.CTkFont(size=16), 
                    border_color="Gray45",
                    border_width=1
                )
        self.c_label_a.grid(
            row=0, column=0, padx=(5, 0), pady=(5,5), sticky="ew", columnspan=2
        )
        
        self.c_label_b = ctk.CTkLabel(self, text="Mapped", font = ctk.CTkFont(size=16),
                border_color="Gray45",
                border_width=1
            )
        self.c_label_b.grid(
            row=0, column=3, padx=(5, 5), pady=(5,0), sticky="ew", columnspan=2
        )
            
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        
    def refreshView(self, layout):
        _row_offset = 0
        for input, output in layout.get("inputMap").items():
            print(input)
            if input == "axisAsButton": continue
                
            # -------
            # input is rawName not mappedName of the button (before map conversion)
            # Output is mapped  (after map conversion)
            self.mapDetailItems[input] = []

            # [frame, inputLabel, arrow, outputLabel, image, imageLa]
                
            rowFrame = ctk.CTkFrame(
                    self,
                    border_color="Gray45",
                    border_width=1,
                    fg_color="Gray15",
                )
            rowFrame.grid(
                    row=1 + _row_offset,
                    column=0, columnspan=5,
                    pady=10, padx=(5,10),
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
                
            layoutButton = layout.get("buttons").get(output, None)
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
            
    def handleButtonInput(self, isPressed, rawName, mappedName):
        if self.lastPressed == rawName: # skip
            return
        else:
                
            if isPressed:
                # print(self.mapDetailsPaneLastPressed, self.mapDetailItems)
            # Unhighlight all (or just the last pressed)
                last_Pressed = self.mapDetailItems.get( self.lastPressed, None)    
                if self.lastPressed is not None and last_Pressed is not None:
                    # print("-----------------------------------")
                    last_Pressed[0].configure(fg_color="Gray15")
                    
                mappingRowFrame = self.mapDetailItems[rawName][0]
                mappingRowFrame.configure(fg_color="Gray35")
                # un-Highlight prev
                # highlight new
                self.lastPressed = rawName
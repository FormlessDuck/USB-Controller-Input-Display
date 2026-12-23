import customtkinter as ctk
import sdl2
import ctypes
from PIL import Image, ImageTk

# self.mapDetailsPaneLastPressed = None

class MappingEditor(ctk.CTkFrame):
    def __init__(self, master, saveInputMapChanges, editMode: bool = False, **kargs):
        super().__init__(master, **kargs)
        
        self.layout = None
        self.layoutImgs = {}
        self.lastPressed = None
        self.mapDetailItems = {}
        
        self.inputOptionsValues = []
        
        # self.viewModeOptions = ["in_out", "out_in"] # Just avisual
        # self.viewModeOptions = {
        #   "view": { options: ["in_out", "out_in"], default: "in_out },
        #   "edit": { options: ["in_out", "out_in"], default: "out_in }
        # } just potential for defaults
        self.viewStyle = "out_in" # Default

        self.editMode = editMode
        self.editStack = [] # editStack = [input, output]
        
        self.saveInputMapChanges = saveInputMapChanges # method sent from parent window
        
        self.setupUI()
        
    # ----------------------------------------------------------------
    # ----------------- UI Drawing ---------------------------------    
    # ----------------------------------------------------------------
        
    def setupUI(self):


        self.swapMap = ctk.CTkFrame(
            self, 
            bg_color="Gray15", fg_color="Gray30", 
            corner_radius=200,
            width=340, height=40,
            border_color="black", border_width=2
            )
        self.swapMap.grid(row=0,column=0, columnspan=5, sticky="ew", padx=30, pady=(15,5))
        self.swapMap.pack_propagate(False)

        # 2. Define slot X positions
        self.left_x = 30
        self.right_x = 200
        self.is_swapped = False
        self.is_animating = False

        # 3. Create your two options (works with any CTk widget or Frame)
        self.option_a = ctk.CTkLabel(self.swapMap, text="Output", width=80)
        self.option_b = ctk.CTkLabel(self.swapMap, text="Input", width=80)

        ctk.CTkButton(
            self.swapMap, 
            text="\u21c4",
            fg_color="Gray25",
            width=50, height=60,
            font=ctk.CTkFont("Segoe UI Emoji",22, weight="normal"),
            command=self.start_swap,
            corner_radius=10, border_width=2, border_color="black"
        ).pack()

        self.option_a.place(x=self.left_x, y=10)
        self.option_b.place(x=self.right_x, y=10)
            
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)

        self.mainFrame = ctk.CTkFrame(
            self,
            width=400,
            # border_color="red", border_width=2
        )
        self.mainFrame.grid_columnconfigure(0, weight=1)
        
    def refreshView(self, layout):
        
        # print(layout)
        self.layout = layout
        self.layoutImgs[layout["name"]] = {}
        
        _row_offset = 1
        
        outputList = list(self.layout["inputMap"].values()) # For the edit mapping optionMenu
        outputList = [item for item in outputList if isinstance(item, str)]
        
        layoutButtons = layout.get("buttons")
        
        self.mapDetailItems = {}
        
        for child in self.mainFrame.winfo_children():
            child.destroy()

        # Foreach mapping, create a Frame to place in ech row
        for input, output in layout.get("inputMap").items():
            # input is rawName          (before map conversion)
            # Output is mappedName      (after map conversion)
            
            self.mapDetailItems[input] = {} # Init this 'input' key
            self.mapDetailItems[input]["output_str"] = output
                
            rowFrame = ctk.CTkFrame(
                    self.mainFrame,
                    border_color="Gray45",
                    border_width=1,
                    fg_color="Gray15",
                )
            
            # The following is creation of each widget that will live in this row's frame.
            # They are stored in `self.mapDetailItems` with input as key: `self.mapDetailItems[input]` then the widget's name as 2nd key.
            # self.mapDetailItems[input]["inputDetect"], self.mapDetailItems[input]["imageLabel"], etc
            # Then they can be placed in any order desired and modified this way
            
            # List:
            #   output_str        (name of the associated output)
            #   frame             (widget container for this row)
            #   inputDetect       (button for detecting input press)
            #   inputLabel        (just a label with the input name)
            #   arrow             (the '==>')
            #   outputLabel       (just a label with the output name (output_str))
            #   outputOptionMenu  (dropdown menu for mappedbutton output)
            #   inputOptionMenu   (dropdown menu for raw input)
            #   image             (blank image or taken from inputMap if exists)
            #   imageLabel        (the CTkLabel(image = image))
            
            # ---------- frame ----------
            self.mapDetailItems[input]["frame"] = rowFrame

            # rowFrame.grid_columnconfigure(1, weight=1)
            # rowFrame.grid_columnconfigure(2, weight=0)
            # rowFrame.grid_columnconfigure(3, weight=1)

            # ---------- inputDetect ----------
            c_input_detect = ctk.CTkButton(
                rowFrame,
                text="\U000025c9",
                font=ctk.CTkFont("Segoe UI Emoji", 15),
                # font=ctk.CTkFont("Segoe UI Symbol", )
                width=30, height=30,
                fg_color="Gray20",
                border_color="Gray45", border_width=1,
                corner_radius=4
            )
            self.mapDetailItems[input]["inputDetect"] = c_input_detect
            
            # ---------- inputLabel ----------
            c_input_a = ctk.CTkLabel(rowFrame, text=input,
                border_color="Gray45",
                border_width=1,
                width=100, height= 30
            )
            self.mapDetailItems[input]["inputLabel"] = c_input_a
        
            # ---------- arrow ----------
            c_input_arrow = ctk.CTkLabel(rowFrame, text=" ==> ")
            self.mapDetailItems[input]["arrow"] = c_input_arrow
                
            # ---------- outputLabel ----------
            c_input_b = ctk.CTkLabel(rowFrame, text=output, width=100,border_color="Gray45", border_width=1)
            self.mapDetailItems[input]["outputLabel"] = c_input_b

            # ---------- outputOptionMenu ----------
            drop = ctk.CTkOptionMenu(
                rowFrame,
                values=outputList,
                width=100,
                fg_color="Gray30", button_color="Gray35",
                command=lambda val, inputKey=input: self.changeMapping(inputKey, val )
            )
            drop.set(output)
            self.mapDetailItems[input]["outputOptionMenu"] = drop
            
            # ---------- inputOptionMenu ----------
            inVals = self.getInputValues()
            inputDrop = ctk.CTkOptionMenu(
                rowFrame,
                values=inVals,
                width=100,
                fg_color="Gray30", button_color="Gray35",
                # command=lambda val, inputKey=input: self.changeMapping(inputKey, val )
            )
            inputDrop.set(input)
            self.mapDetailItems[input]["inputOptionMenu"] = inputDrop

            # ---------- image ----------
            image = None
                
            loadedImg = self.layoutImgs[self.layout["name"]].get(output, None)
            if loadedImg is None:
                # print("none img", output)
                layoutButton = layoutButtons.get(output, None)
                if layoutButton is not None:
                    image = ctk.CTkImage(Image.open(layoutButton.get("pressed")), size=(32,32))
                    
                if image is None:
                    image = ctk.CTkImage(Image.new("RGBA", color=(0,0,0,0), size=(32,32)))
                    
                self.layoutImgs[self.layout["name"]][output] = image
                loadedImg = image
                
            self.mapDetailItems[input]["image"] = loadedImg

            # ---------- imageLabel ----------
            c_input_image = ctk.CTkLabel(rowFrame, text="", image=loadedImg, height=32, width=32)
            self.mapDetailItems[input]["imageLabel"] = c_input_image
                
            # -------------------------------
                
            _row_offset = _row_offset + 2
            self.rowOffset = _row_offset

            # New - determines widget order within the frame and packs them in. DOES NOT pack the frame into the window yet. See: self.packInputFrames()
            self.packInputChildren(input)
            
        # Controls:: Edit, Undo, Cancel, Save
        self.controlsFrame = ctk.CTkFrame(
            self.mainFrame,
            # border_color="red", border_width=2
            # width=300
        )
        self.controlsFrame.grid_columnconfigure(0, weight=1)
        self.controlsFrame.grid_columnconfigure(1, weight=1)
        self.controlsFrame.grid_columnconfigure(2, weight=0)
        self.controlsFrame.grid_columnconfigure(3, weight=1)
        self.controlsFrame.grid_columnconfigure(4, weight=1)
        self.controlsFrame.grid(
            row=_row_offset, column=0, columnspan=5,
            sticky="nesw"
        )
        
        # Controls - not drawn yet
        self.undo = ctk.CTkButton(
            self.controlsFrame,
            text="Undo",
            fg_color="#d5b60c",
            state="disabled",
            command=self.undoMappingChange
        )    
        self.cancel = ctk.CTkButton(
            self.controlsFrame,
            text="Cancel",
            fg_color="red",
            command=self.cancelMappingChange
        )    
        self.save = ctk.CTkButton(
            self.controlsFrame,
            text="Save",
            fg_color="green",
            command=self.saveMappingChanges
        )    

        self.edit = ctk.CTkButton(
            self.controlsFrame,
            text="Edit Mappings",
            
            command=self.toggleEditMode
        )

        # Pack the fram into the window
        self.packInputFrames()
        self.drawEdit()
        self.mainFrame.grid(
            row=1,column=0, columnspan=5, 
            sticky="nesw")
        
        print(len(self.mainFrame.winfo_children()))
        
    def packInputChildren(self, input):
        if self.editMode:
            if self.viewStyle == "out_in":
                
                # imageLabel -> outputLabel -> arrow (RTL) -> inputDrop (new) -> inputDetect
                
                self.mapDetailItems[input]["imageLabel"].grid(row=0, column=0, padx=(5, 10), pady=5, sticky="nsew", rowspan=2)
                self.mapDetailItems[input]["outputLabel"].grid(row=0, column=1, padx=(5, 5), pady=(5,5), sticky="new") # finish - col=1
                self.mapDetailItems[input]["arrow"].configure(text=" <== ")
                self.mapDetailItems[input]["arrow"].grid(row=0, column=2, padx=(5, 5), pady=5, sticky="ew", rowspan=2)
                self.mapDetailItems[input]["inputOptionMenu"].grid(row=0, column=3, padx=5, pady=5, sticky="ew")
                self.mapDetailItems[input]["inputDetect"].grid(row=0, column=4, padx=(5, 5), pady=5, sticky="w")
                
                self.mapDetailItems[input]["frame"].grid_columnconfigure(0, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(1, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(2, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(3, weight=1)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(4, weight=0)
                
            elif self.viewStyle == "in_out":
                
                # inputLabel -> arrow (LTR) -> outputOptionMenu -> imageLabel
                
                self.mapDetailItems[input]["inputLabel"].grid(row=0, column=0, padx=(5, 5), pady=(5,5), sticky="new")
                self.mapDetailItems[input]["arrow"].configure(text=" ==> ")
                self.mapDetailItems[input]["arrow"].grid(row=0, column=1, padx=(5, 5), pady=5, sticky="ew", rowspan=2)
                self.mapDetailItems[input]["outputOptionMenu"].grid(row=0, column=2, padx=(5, 5), pady=(5,5), sticky="new")
                self.mapDetailItems[input]["imageLabel"].grid(row=0, column=3, padx=(5, 10), pady=(5,5), sticky="nsew", rowspan=2)
                
                self.mapDetailItems[input]["frame"].grid_columnconfigure(0, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(1, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(2, weight=1)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(3, weight=0)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(4, weight=1)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(5, weight=0)
                
        else:
            if self.viewStyle == "out_in":
                
                # imageLabel -> outputLabel -> arrow (RTL) -> inputLabel
                
                self.mapDetailItems[input]["imageLabel"].grid(row=0, column=0, padx=(5, 10), pady=(5,5), sticky="nsew", rowspan=2)
                self.mapDetailItems[input]["outputLabel"].grid(row=0, column=1, padx=(5, 5), pady=(5,5), sticky="new") # finish - col=1
                self.mapDetailItems[input]["arrow"].configure(text=" <== ")
                self.mapDetailItems[input]["arrow"].grid(row=0, column=2, padx=(5, 5), pady=5, sticky="ew", rowspan=2)
                self.mapDetailItems[input]["inputLabel"].grid(row=0, column=3, padx=(5, 5), pady=(5,5), sticky="new")

                self.mapDetailItems[input]["frame"].grid_columnconfigure(0, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(1, weight=1)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(2, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(3, weight=1)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(4, weight=1)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(5, weight=0)
                
            elif self.viewStyle == "in_out":
                
                # inputLabel -> arrow (LTR) -> outputLabel -> imageLabel

                self.mapDetailItems[input]["inputLabel"].grid(row=0, column=0, padx=(5, 5), pady=(5,5), sticky="new")
                self.mapDetailItems[input]["arrow"].configure(text=" ==> ")
                self.mapDetailItems[input]["arrow"].grid(row=0, column=1, padx=(5, 5), pady=5, sticky="ew", rowspan=2)
                self.mapDetailItems[input]["outputLabel"].grid(row=0, column=2, padx=(5, 5), pady=(5,5), sticky="new") # finish - col=1
                self.mapDetailItems[input]["imageLabel"].grid(row=0, column=3, padx=(5, 10), pady=(5,5), sticky="nsew", rowspan=2)
                
                self.mapDetailItems[input]["frame"].grid_columnconfigure(0, weight=1)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(1, weight=0)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(2, weight=1)
                self.mapDetailItems[input]["frame"].grid_columnconfigure(3, weight=0)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(4, weight=1)
                # self.mapDetailItems[input]["frame"].grid_columnconfigure(5, weight=0)

    def packInputFrames(self):
        row_offset = 1
        for input, widgets in self.mapDetailItems.items():
            self.mapDetailItems[input]["frame"].grid(
                    row=1 + row_offset,
                    column=0, columnspan=5,
                    pady=10, padx=(5,5),
                    sticky="nesw"
                )
            row_offset = row_offset + 1

        
    def drawEdit(self):
        if self.editMode:
            self.undo.grid(row=0, column=0, columnspan=2, padx=5, pady=(10, 5), sticky="nesw")
            self.cancel.grid(row=0, column=3, columnspan=2, padx=5, pady=(10,5), sticky="nesw")
            self.save.grid(row=1, column=0, columnspan=5, padx=5, pady=(5, 10), sticky="nesw")
            
            self.edit.grid_forget()
        else:
            self.undo.grid_forget()
            self.cancel.grid_forget()
            self.save.grid_forget()
            
            self.edit.grid(row=0, column=0, columnspan=10, padx=5, sticky="nesw")
            
       # ------ Animation ------------
    def start_swap(self):
        if self.viewStyle == "in_out":
            self.viewStyle = "out_in"
        elif self.viewStyle == "out_in":
            self.viewStyle = "in_out"
            
        if self.is_animating:
            return
        self.is_animating = True

        # Determine start and target X coordinates for both widgets
        if not self.is_swapped:
            a_start, a_end = self.left_x, self.right_x
            b_start, b_end = self.right_x, self.left_x
        else:
            a_start, a_end = self.right_x, self.left_x
            b_start, b_end = self.left_x, self.right_x
            
            

        # self.mainFrame.grid_forget()
        
        self.animate_step(0, 20, a_start, a_end, b_start, b_end)
        # after finished
        self.refreshView(self.layout)

    def animate_step(self, step, total_steps, a_start, a_end, b_start, b_end):
        if step <= total_steps:
            # Ease-out cubic curve for smooth deceleration
            t = step / total_steps
            ease = 1 - (1 - t) ** 3

            curr_a = a_start + (a_end - a_start) * ease
            curr_b = b_start + (b_end - b_start) * ease

            self.option_a.place(x=curr_a, y=10)
            self.option_b.place(x=curr_b, y=10)

            # ~16ms per frame (~60 FPS)
            self.after(16, self.animate_step, step + 1, total_steps, a_start, a_end, b_start, b_end)
        else:
            # Snap to exact final positions and unlock
            self.option_a.place(x=a_end, y=10)
            self.option_b.place(x=b_end, y=10)
            self.is_swapped = not self.is_swapped
            self.is_animating = False
            # self.refreshView(self.layout)
            
    
    def changeMapping(self, input, outputChoice, isUndo=False):
        # Compare new choice with prev - cant because i can only grab original - and i need to append action if it goes from other to original
        print(input, outputChoice, "only handles output changes for now")
        prevVal = self.mapDetailItems[input]["output_str"]

        if prevVal == outputChoice:
            if not isUndo:
                return
        
        if not isUndo:
            self.editStack.append([input, prevVal, outputChoice])
        
        # Update mapDetails (this updates globally)
        self.mapDetailItems[input]["output_str"] = outputChoice
        
        # This wont ...maybe it will
        if not isUndo:
            self.undo.configure(state="normal")

        #Update image for row
        newImage = self.layoutImgs[self.layout["name"]][outputChoice]
        self.mapDetailItems[input]["image"] = newImage
        self.mapDetailItems[input]["imageLabel"].configure(image = newImage)


        
    def undoMappingChange(self):
        # Should bind Ctrl+z
        
        
        lastEdit = self.editStack.pop() # [input, prevVal, output]
        input = lastEdit[0]
        originalVal = self.layout.get("inputMap").get(input)
        # Get the optionMenu and set it
        self.mapDetailItems[input]["outputOptionMenu"].set(lastEdit[1])
        self.changeMapping(input,lastEdit[1], True)
        
        if not len(self.editStack) > 0:
            # Do this at first draw
            self.undo.configure(state="disabled")
            return
        
    def cancelMappingChange(self):
        self.toggleEditMode()

    def saveMappingChanges(self):
        # Gather new vals from self.mappingDetailItems -> outputStr :: [ [input, finalOutput], [input, finalOutput] ] :: [ ['A', 'Z']]
        final_values = [[input, data["output_str"]] for input, data in self.mapDetailItems.items()]
        print("Editor: FINAL arr -------", final_values)
        
        # This var is passed from `NewProfileWindow` and should be overwriting that var. 
        # Therefore we will have up to date inputMap after save
        self.inputMapVar = {}
        for map in final_values:
            self.inputMapVar[map[0]] = map[1]
            
        # print(self.inputMapVar)

        self.saveInputMapChanges(self.inputMapVar)
            
        # store new inputMap in profile or overwrite existing
        
        
    def toggleEditMode(self):
        self.editMode = not self.editMode
        
        if self.editMode:
            self.editStack.clear()

        self.refreshView(self.layout)
        self.drawEdit()
        
    # -----------------------------------------------------
    # ---------------- Input Handling ---------------------    
    # -----------------------------------------------------
            
    def handleButtonInput(self, isPressed, rawName, mappedName):
        if self.lastPressed == rawName: # skip
            return
        else:
                
            if isPressed:
            # Unhighlight all (or just the last pressed)
                last_Pressed_row = self.mapDetailItems.get( self.lastPressed, None)    
                if self.lastPressed is not None and last_Pressed_row is not None:
                    last_Pressed_row["frame"].configure(fg_color="Gray15")
                    
                mappingRowFrame = self.mapDetailItems[rawName]["frame"]
                mappingRowFrame.configure(fg_color="Gray35")
                # un-Highlight prev
                # highlight new
                self.lastPressed = rawName
                
    def setInputValues(self, inputList):
        self.inputOptionsValues = inputList

    def getInputValues(self):
        if len(self.inputOptionsValues) > 0:
            return self.inputOptionsValues
        else:
            inputList = list(self.layout["inputMap"].keys())
            self.inputOptionsValues = inputList
        
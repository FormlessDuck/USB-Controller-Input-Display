import customtkinter as ctk
import sdl2
import ctypes
from PIL import Image, ImageTk

# self.mapDetailsPaneLastPressed = None

class MappingEditor(ctk.CTkFrame):
    def __init__(self, master, inputMapVar, editMode: bool = False, **kargs):
        super().__init__(master, **kargs)
        
        self.layout = None
        self.layoutImgs = {}
        self.lastPressed = None
        self.mapDetailItems = {}
        self.editMode = editMode
        
        self.editStack = [] # editStack = [input, output]
        
        self.inputMapVar = inputMapVar
        
        self.setupUI()
        
    # ----------------------------------------------------------------
    # ----------------- UI Drawing ---------------------------------    
    # ----------------------------------------------------------------
        
    def setupUI(self):
        
        self.c_label_a = ctk.CTkLabel(
                    self, 
                    text="Standard", 
                    font = ctk.CTkFont(size=16), 
                    border_color="Gray45",
                    border_width=1
                )
        self.c_label_a.grid(
            row=0, column=0, padx=(5, 0), pady=(5,0), sticky="ew", columnspan=2
        )
        
        self.c_label_b = ctk.CTkLabel(self, text="Mapped", font = ctk.CTkFont(size=16),
                border_color="Gray45",
                border_width=1
            )
        self.c_label_b.grid(
            row=0, column=2, padx=(5, 5), pady=(5,0), sticky="ew", columnspan=2
        )
            
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        
    def refreshView(self, layout):
        print(layout)
        self.layout = layout
        self.layoutImgs[layout["name"]] = {}
        _row_offset = 0
        outputList = list(self.layout["inputMap"].values()) # For the edit mapping optionMenu
        outputList = [item for item in outputList if isinstance(item, str)]
        if "axisAsButton" in outputList: outputList.remove("axisAsButton")
        # print(outputList)
        layoutButtons = layout.get("buttons")

        for input, output in layout.get("inputMap").items():
            # print(input)
            if input == "axisAsButton": continue
                
            # -------
            # input is rawName not mappedName of the button (before map conversion)
            # Output is mapped  (after map conversion)
            # Key is input_str - index 0 = output_str
            self.mapDetailItems[input] = [output]

            # { input: [output_str, frame, inputLabel, arrow, outputLabel, outputOptionMenu, image, imageLabel] }
                
            rowFrame = ctk.CTkFrame(
                    self,
                    border_color="Gray45",
                    border_width=1,
                    fg_color="Gray15",
                )
            # # rowFrame.grid(
            # #         row=1 + _row_offset,
            # #         column=0, columnspan=5,
            # #         pady=10, padx=(5,5),
            # #         sticky="nesw"
            # #     )
            # [1] Frame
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
                
            # [2] InputLabel
            self.mapDetailItems[input].append(c_input_a)
        
            c_input_arrow = ctk.CTkLabel(rowFrame, text=" ==> ")
            
            c_input_arrow.grid(
                row=1 + _row_offset, column=2, padx=(5, 5), pady=(5,5), sticky="ew", rowspan=2
            )
            # [3] Arrow
            self.mapDetailItems[input].append(c_input_arrow)
                
                
            c_input_b = ctk.CTkLabel(rowFrame, text=output, width=100,border_color="Gray45", border_width=1)
            # If not in edit mode, show just the label
            if not self.editMode:
                c_input_b.grid(
                    row=1 + _row_offset, column=3, padx=(5, 5), pady=(5,5), sticky="new"
                )
                
            # [4] OutputLabel
            self.mapDetailItems[input].append(c_input_b)

            # [5] OutputOptionsMenu
            # newOutput = outputList.copy()

            drop = ctk.CTkOptionMenu(
                rowFrame,
                values=outputList,
                command=lambda val, inputKey=input: self.changeMapping(inputKey, val )
            )
            drop.set(output)
            if self.editMode:
                # print(input)
                drop.grid(
                    row=1 + _row_offset, column=3, padx=(5, 5), pady=(5,5), sticky="new"
                )

            self.mapDetailItems[input].append(drop)

            # -- Image --
            image = None
                
            loadedImg = self.layoutImgs[self.layout["name"]].get(output, None)
            if loadedImg is None:
                print("none img", output)
                layoutButton = layoutButtons.get(output, None)
                if layoutButton is not None:
                    image = ctk.CTkImage(Image.open(layoutButton.get("pressed")), size=(32,32))
                    
                if image is None:
                    image = ctk.CTkImage(Image.new("RGBA", color=(0,0,0,0), size=(32,32)))
                    
                self.layoutImgs[self.layout["name"]][output] = image
                loadedImg = image
            print("-------------tryng to optimize-----")
        
            # [6] CTK Image
            self.mapDetailItems[input].append(loadedImg)

            c_input_image = ctk.CTkLabel(rowFrame, text="", image=loadedImg, height=32, width=32)
            c_input_image.grid(
                row=0 + _row_offset, column=4, padx=(5, 10), pady=(5,5), sticky="nsew", rowspan=2
            )
                
            # [7] Label for Image
            self.mapDetailItems[input].append(c_input_image)
                
            # -----------
            
            # rowFrame.grid(
            #         row=1 + _row_offset,
            #         column=0, columnspan=5,
            #         pady=10, padx=(5,5),
            #         sticky="nesw"
            #     )
                
            _row_offset = _row_offset + 2
            self.rowOffset = _row_offset
            
        # Controls:: Edit, Undo, Cancel, Save
        self.controlsFrame = ctk.CTkFrame(
            self,
            # width=300
            )
        self.controlsFrame.grid(
            row=_row_offset, column=0, columnspan=4,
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

        # Grid-pack
        self.packInputFrames()
        self.drawEdit()

    def packInputFrames(self):
        row_offset = 0
        for input, widgets in self.mapDetailItems.items():
            # self.mapDetailItems[input][1] is Frame
            self.mapDetailItems[input][1].grid(
                    row=1 + row_offset,
                    column=0, columnspan=5,
                    pady=10, padx=(5,5),
                    sticky="nesw"
                )
            row_offset = row_offset + 1

            # rowFrame

        
    def drawEdit(self):
        if self.editMode:
            self.undo.grid(row=0, column=0, padx=5, sticky="nesw")
            self.cancel.grid(row=0, column=1, padx=5, sticky="nesw")
            self.save.grid(row=1, column=0, columnspan=3, padx=5, pady=10, sticky="nesw")
            
            self.edit.grid_forget()
        else:
            self.undo.grid_forget()
            self.cancel.grid_forget()
            self.save.grid_forget()
            
            self.controlsFrame.grid_columnconfigure(0, weight=1)
            self.edit.grid(row=0, column=0, columnspan=10, padx=5, sticky="nesw")
            
            # self.makeEditOptions()
        # self.refreshView(self.layout)
            
    def makeEditOptions(self):
        # outputList = self.layout["buttons"].values()
        
        for input, widgets in self.mapDetailItems.items():
            # { input: [output_str, frame, inputLabel, arrow, outputLabel, outputOptionMenu, image, imageLabel] }
            
            # newOutput = outputList.copy()
            # # i need the output here, i can get it from the outputLabel, but that's dirty. Oh well
            # outputText = widgets[3].cget("text")
            
            # newOutput.remove(outputText)

            # drop = ctk.CTkOptionMenu(
            #     widgets[0],
            #     values=newOutput
            # )
            
            # widgets[3]

            pass

        pass
    
    def changeMapping(self, input, outputChoice, isUndo=False):
        # Compare new choice with prev - cant because i can only grab original - and i need to append action if it goes from other to original
        print(input, outputChoice)
        prevVal = self.mapDetailItems[input][0]

        if prevVal == outputChoice:
            if not isUndo:
                return
        
        if not isUndo:
            self.editStack.append([input, prevVal, outputChoice])
        
        # Update mapDetails (this updates globally)
        self.mapDetailItems[input][0] = outputChoice
        
        # This wont ...maybe it will
        if not isUndo:
            self.undo.configure(state="normal")

        #Update image for row
        # { input: [output_str, frame, inputLabel, arrow, outputLabel, outputOptionMenu, image, imageLabel] }
        newImage = self.layoutImgs[self.layout["name"]][outputChoice]
        self.mapDetailItems[input][6] = newImage
        self.mapDetailItems[input][7].configure(image = newImage)
        
        # highlighting may not work atm - should on some type of refresh
        print("highlighting may not work atm", "----------------------)")


        
    def undoMappingChange(self):
        # Should bind Ctrl+z
        
        
        lastEdit = self.editStack.pop() # [input, prevVal, output]
        input = lastEdit[0]
        # Revert to old - actually i can only revert to original...
        originalVal = self.layout.get("inputMap").get(input)
        # Get the optionMenu and set it
        # { input: [output_str, frame, inputLabel, arrow, outputLabel, outputOptionMenu, image, imageLabel] }
        self.mapDetailItems[input][5].set(lastEdit[1])
        self.changeMapping(input,lastEdit[1], True)
        # outputLabel should have been updated? or it will read from saved file anew
        
        if not len(self.editStack) > 0:
            # Do this at first draw
            self.undo.configure(state="disabled")
            return
        
        print(lastEdit[0],lastEdit[1],lastEdit[2])
        
    def cancelMappingChange(self):
        self.toggleEditMode()

    def saveMappingChanges(self):
        # Gather new vals from self.mappingDetailItems -> outputStr :: [ [input, finalOutput], input, finalOutput] ] :: [ ['A', 'Z']]
        final_values = [[input, data[0]] for input, data in self.mapDetailItems.items()]
        print("FINAL arr -------", final_values)
        
        # This var is passed from `NewProfileWindow` and should be overwriting that var. 
        # Therefore we will have up to date inputMap after save
        self.inputMapVar = {}
        for map in final_values:
            self.inputMapVar[map[0]] = map[1]
            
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
                # print(self.mapDetailsPaneLastPressed, self.mapDetailItems)
            # Unhighlight all (or just the last pressed)
                last_Pressed_row = self.mapDetailItems.get( self.lastPressed, None)    
                if self.lastPressed is not None and last_Pressed_row is not None:
                    # print("-----------------------------------")
                    last_Pressed_row[1].configure(fg_color="Gray15")
                    
                mappingRowFrame = self.mapDetailItems[rawName][1]
                mappingRowFrame.configure(fg_color="Gray35")
                # un-Highlight prev
                # highlight new
                self.lastPressed = rawName